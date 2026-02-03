import os

from discord import Embed, Status, TextChannel
from discord.ext.commands import Bot, Cog, command, Context, has_permissions
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging

def log(message: str, level: int = DEBUG):
    mylogging.log(message, "AdminCog", level)


@has_permissions(administrator = True)
class AdminCog(Cog):

    def __init__(self: Cog, bot: Bot):
        log("Initializing.")

        self._bot: Bot = bot
        self._last_member = None
        self.__cog_name__: str = "AdminCog"

        log("Initialization complete.")


    @command(name = "announce")
    async def announce_handler(self, ctx: Context, *args):
        """
            Used to have the bot post a message in a specified text channel. Takes a channel ID.
        """

        if not args:
            await ctx.reply("Please enter the channel ID you would like to announce to then add your message. *Ex. !announce 1234567890 Hello everybody!*")

        elif not ctx.guild.get_channel(int(args[0])):
            await ctx.reply(f"The text channel \"{args[0]}\" does not exist.")

        else:
            target_channel: TextChannel = ctx.guild.get_channel(int(args[0]))
            message: str = " ".join(args).split(" ", 1)[1]
            await target_channel.send(message)


    @command(name = "megaphone")
    async def megaphone_handler(self, ctx: Context, *args):
        """
            Used to have the bot post a message in every text channel.
        """
        message: str = " ".join(args)
        for text_channel in ctx.guild.text_channels:
            await text_channel.send(message)


    @command(name = "statuses")
    async def statuses_handler(self, ctx: Context):
        """
            Displays a chart showing the number of members with each availability status.
        """

        # Get member statuses
        online_members = offline_members = total_members = dnd_members = idle_members = invisible_members = 0

        for mem in ctx.guild.members:
            await ctx.reply(mem.status)
            match mem.status:
                case Status.online:
                    online_members += 1
                case Status.offline:
                    offline_members += 1
                case Status.do_not_disturb:
                    dnd_members += 1
                case Status.idle:
                    idle_members += 1
                case Status.invisible:
                    invisible_members += 1

        title = "**__Member Statuses__**"

        embed = Embed(title = title, description = '')
        embed.add_field(name = "__Online__", value = f"\n{online_members}", inline = True)
        embed.add_field(name = "__Offline__", value = f"\n{offline_members}", inline = True)
        embed.add_field(name = "__DnD__", value = f"\n{dnd_members}", inline = True)
        embed.add_field(name = "__Idle__", value = f"\n{idle_members}", inline = True)
        embed.add_field(name = "__Invisible__", value = f"\n{invisible_members}", inline = True)
        await ctx.reply(embed = embed)


    @command(name = "summon")
    async def summon_handler(self, ctx: Context):
        """
            Moves all users in voice channels to the author's voice channel.
        """
        for vc in ctx.guild.voice_channels:
            for mem in vc.members:
                await mem.move_to(ctx.author.voice.channel)


async def setup(bot: Bot):
    await bot.add_cog(AdminCog(bot))