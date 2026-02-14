import os

from lib.data import EPOCH
import subprocess
from lib.decorators import *
from lib.ytdlsource import YTDLSource
from datetime import datetime
from discord import File, HTTPException, Member, Message
from discord.ext import commands
from discord.ext.commands import Bot, Cog, command, Context, is_owner
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging, data
from time import time


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "UtilityCog", level)


class UtilityCog(Cog):

    def __init__(self: Cog, bot: Bot):
        log("Initializing.")
        self._bot: Bot = bot
        self._last_member = None
        self.__cog_name__: str = "UtilityCog"
        log("Initialization complete.")

    @command(name = "git")
    @commands.has_role("Developer")
    async def git_handler(self, ctx: Context, *, args = None):
        """
            Use git
            - pull
        """
        #import subprocess
        if not args:
            await ctx.reply("Please specify a git command, e.g. `pull`.")
            return
        match args.lower():
            case "pull":
                try:
                    result = subprocess.run(["git", "pull"], cwd="/srv/ampersbot", capture_output=True, text=True, timeout=30)
                    output = result.stdout + result.stderr
                    await ctx.reply(f"Git pull output:\n```\n{output[:1800]}```")
                except Exception as e:
                    await ctx.reply(f"Error running git pull: {e}")

    @command(name = "update")
    @commands.has_role("Developer")
    async def update_handler(self, ctx: Context):
        """
        Pulls the latest code from git and reloads all extensions.
        """
        # Run git pull
        try:
            result = subprocess.run(["git", "pull"], cwd="/srv/ampersbot", capture_output=True, text=True, timeout=30)
            output = result.stdout + result.stderr
            await ctx.reply(f"Git pull output:\n```\n{output[:1800]}```")
        except Exception as e:
            await ctx.reply(f"Error running git pull: {e}")
            return

        # Reload all cogs
        cogs: list[str] = {c.lower() for c in self._bot.cogs}
        for cog in cogs:
            try:
                await self._bot.reload_extension(f"cogs.{cog}")
            except Exception as e:
                log(f"Could not reload \"{cog}\": {e}")
        await ctx.reply("Finished reloading extensions.")


    @command(name="snapshot")
    @commands.has_role("Developer")
    async def snapshot_handler(self, ctx: Context, lines: int = 20):
        """
        Shows the last N lines of the bot's command line output/log using the terminal.
        Usage: !snapshot [lines]
        """
        log_file = "logs/ampersbot.log"
        try:
            # Linux tail command to get last N lines
            cmd = ["tail", "-n", f"{lines}", log_file]
            result = subprocess.run(cmd, capture_output=True, text=True)
            output = result.stdout.strip()
            if not output:
                await ctx.send("Log file is empty.")
                return
            if len(output) > 1900:
                output = output[-1900:]
            await ctx.send(f"**Last {lines} log lines:**\n```{output}```")
        except Exception as e:
            await ctx.send(f"Error reading log file: {e}")


    @command(name = "ping")
    async def ping_handler(self, ctx: Context):
        """
            pong! Simple test to ensure the bot is responsive.
        """
        await ctx.reply("pong!")

    @command(name = "gittest")
    @commands.has_role("Developer")
    async def gittest_handler(self, ctx: Context):
        result = subprocess.run(["ssh","-T","git@github.com"], capture_output=True, text=True)
        output = f"Output: {result.stdout.strip()}"
        await ctx.reply(output)



    @command(name = "dl")
    async def dl_handler(self, ctx: Context, *, args: str):
        """
        Downloads a specified audio file.
        """

        try:
            # Suppress URL embed from author's message
            await ctx.message.edit(suppress = True)


            # Create a filename without extension.
            dir: str = f"/opt/ampersbot/temp"
            filename: str = f"dl_{(time() * 1000):.8f}"
            
            # Download the file.
            msg: Message = await ctx.reply("Attempting to download...")
            await YTDLSource.from_url(url = args, loop = None, stream = False, filename = f"{dir}/{filename}")
            await msg.edit(content = "Downloaded! Attempting to upload...")

            # Get the generated file name as files can download with different extensions.
            for f in os.listdir("/opt/ampersbot/temp"):
                if f.startswith(f"{filename}."):
                    filename = f

            # Upload the file.
            await msg.edit(attachments = [File(f"{dir}/{filename}")], content = "Here you are :)")

            # Delete downloaded file.
            os.system(f"rm {dir}/{filename}")

        except HTTPException as e:
            if "413" in e.args[0]:
                await msg.edit(content = "(discord.HTTPException) The file you are trying to download is too large.")
            else:
                await msg.edit(content = f"(discord.HTTPException) An unknown error occurred. Details: {e.args}")

        except FileNotFoundError:
            await msg.edit(content = f"(FileNotFoundError) Yell at Ampers about this. {filename}")

        except Exception as e:
            await msg.edit(content = f"IDK what happened, but it happened: {e.args}")



    @command(name = "delmsg")
    @is_owner()
    async def delmsg_handler(self, ctx: Context, user: Member, msgs: int):
        """
        Deletes a specified number of messages made by a specified user.

        Usage: !delmsg <user mention> <number of messages>
        Example: !delmsg @Ampers 20
        """

        import asyncio
        messages = ctx.channel.history(limit=None)
        read_messages: int = 0
        max_messages: int = 100
        deleted_messages: int = 0
        async for message in messages:
            read_messages += 1

            if user.id == message.author.id:
                await asyncio.sleep(1)
                await message.delete()
                deleted_messages += 1

            if read_messages >= max_messages or deleted_messages >= msgs: return





    @command(name = "reload")
    @commands.has_role("Developer")
    async def reload_handler(self, ctx: Context, target_cog: str = None):
        """
            Reloads all extensions or a specified extension.
        """

        # Ensure that, if specified, the target cog exists.
        cogs: list[str] = {c.lower() for c in self._bot.cogs}
        if target_cog:
            if target_cog in cogs:
                cogs = {target_cog}
            else:
                await ctx.reply(f"{target_cog} not found.")
                return

        # Try reloading the cog[s].
        for cog in cogs:
            try:
                await self._bot.reload_extension(f"cogs.{cog}")
            except:
                log(f"Could not reload \"{cog}\". Perhaps it was not loaded in AmpersBot.__init__?")

        await ctx.reply("Finished reloading extensions.")



    @Cog.listener("on_message")
    async def on_message(self, message: Message):

        ctx: Context = await self._bot.get_context(message)

        if not message.author.bot:
            if not message.content.startswith("!") and not message.content.startswith("/"):
                data.MEMBER_EXPERIENCE[str(message.author.id)] += 4
                data.save_data()

            if message.author.guild_permissions.administrator: pass
            
            match message.author.id:
                case 96700286621474816: # Ampers
                    pass
                case 123930303893864449: # Tradjick
                    if "peace" in message.content:
                        await message.reply("Peace!")

            if message.content.startswith("/"):
                message.content = f"!{message.content[1:]}"
                await self._bot.invoke(await self._bot.get_context(message))


async def setup(bot: Bot):
    await bot.add_cog(UtilityCog(bot))