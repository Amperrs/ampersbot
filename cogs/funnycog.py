import asyncio
import datetime
import json
import os
import pickle
import random
from logging import DEBUG
from zoneinfo import ZoneInfo

import discord
from discord import File
from discord.ext import commands
from discord.ext.commands import Bot, Cog, Context, command

from lib import logging as mylogging
from lib.utils import log_shiny_winner

task_schedules: dict[list[datetime.datetime]] = {}
task_schedules["cat_fact_loop"] = [
    datetime.time(hour=h, minute=30, tzinfo=ZoneInfo("America/New_York"))
    for h in range(0, 24, 2)
    if h not in [2, 4, 6]
]


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "FunnyCog", level)


class FunnyCog(Cog):
    def __init__(self: Cog, bot: Bot):
        log("Initializing.")

        self._bot = bot
        self._last_member = None
        self.__cog_name__: str = "FunnyCog"
        self._fortunes: list[str] = json.load(open("assets/fortunes.json"))
        self._draws: dict[int] = {
            "max": 0,
            "misty": 0,
            "faust": 0,
            "pepsi": 0,
            "hova": 0,
        }
        with open("assets/draws.pkl", "rb") as f:
            self._draws = pickle.load(f)

        log("Initialization complete.")

    def cog_unload(self):
        pass

    @command(name="dwayne")
    async def dwayne_handler(self, ctx: Context):
        """
        Dwayne the wok.
        """
        await ctx.channel.send(file=File("assets/dwayne/china.gif"))

    @command(name="bladee")
    async def bladee_handler(self, ctx: Context):
        """
        Love this cute fella
        """
        await ctx.channel.send(
            "Love this cute fella", file=File("assets/bladee/bladee.gif")
        )

    @command(name="crooked")
    async def crooked_handler(self, ctx: Context):
        """
        I naturally walk crooked g
        """
        await ctx.channel.send("https://www.youtube.com/watch?v=E3UYGw8Cn0w")

    @command(name="shiny")
    async def shiny_handler(self, ctx: Context):
        """
        Shows the list of shiny pets found so far.
        """
        draws: str = (
            f"Total Draws:\nMax: {self._draws['max']}\n"
            f"Misty: {self._draws['misty']}\n"
            f"Pepsi: {self._draws['pepsi']}\n"
            f"Faust: {self._draws['faust']}\n"
            f"Hova: {self._draws['hova']}\n"
        )
        try:
            with open("assets/shiny_winners.txt", "r", encoding="utf-8") as f:
                winners = f.read().strip()
            if not winners:
                await ctx.send(f"No shiny pets found yet.\n{draws}")
            else:
                await ctx.send(f"**Shiny Winners so far:**\n```{winners}```\n{draws}")
        except FileNotFoundError:
            await ctx.send(f"No shiny pets found yet.\n{draws}")

    @command(name="load")
    async def load_handler(self, ctx: Context, *, args=None):
        """
        Fakes a loading bar for any argument.
        Usage: !load something
        """
        if not args:
            await ctx.send("Please provide something to load.")
            return
        loading_text = f"Loading {args}..."
        bar_length = 16
        message = await ctx.send(f"{loading_text}\n[{' ' * bar_length}] 0%")
        for i in range(1, bar_length + 1):
            # 1% chance to fail each iteration
            if random.random() < 0.01:
                percent = int((i / bar_length) * 100)
                bar = "█" * i + " " * (bar_length - i)
                await message.edit(
                    content=(
                        f"{loading_text}\n[{bar}] {percent}%\n"
                        f"❌ Failed to load {args}. Please try again."
                    )
                )
                return
            percent = int((i / bar_length) * 100)
            bar = "█" * i + " " * (bar_length - i)
            await message.edit(content=f"{loading_text}\n[{bar}] {percent}%")
            await ctx.bot.loop.create_task(
                asyncio.sleep(0.15 + random.uniform(0, 0.1))
            )
        await message.edit(
            content=f"{loading_text}\n[{'█' * bar_length}] 100%\nDone."
        )

    @command(name="elaine")
    async def elaine_handler(self, ctx: Context):
        """
        Genshin or jakin'.
        """
        if random.randint(1, 5) == 3:
            await ctx.channel.send(file=File("assets/elaine/jaking-it.gif"))
        else:
            await ctx.channel.send(file=File("assets/elaine/genshin.jpeg"))

    @command(name="fortune")
    async def fortune_handler(self, ctx: Context):
        """
        Gives a random fortune.
        """
        choice: int = random.randint(0, len(self._fortunes) - 1)
        await ctx.reply(self._fortunes[choice])

    @command(name="andrew")
    async def andrew_handler(self, ctx: Context):
        """
        Start your day right!
        """
        day_name = datetime.datetime.now().strftime("%A").lower()
        img: str = f"assets/andrew/cat_{day_name}.png"
        await ctx.channel.send(file=File(img))

    async def draw_picture(self, name, ctx: Context, args):
        # Only allow command to be ran in certain channels.
        allowed_channels: list[int] = [
            1414756020219281507,  # shiny-hunting
            1011440019141038190,  # amperstesting
            1413701358338703500,  # ampersbot-dev
        ]
        if ctx.channel.id not in allowed_channels:
            await ctx.message.delete()
            return

        # Track draw
        self._draws[name] += 1
        with open("assets/draws.pkl", "wb") as f:
            pickle.dump(self._draws, f)
        available_images: list[str] = os.listdir(f"assets/{name}")

        if not args:
            selection: File

            # Check for shiny.
            if random.randint(1, 1365) == 420:
                selection = File(f"/opt/storage/shiny/shiny_{name}.png")
                log_shiny_winner(ctx, name)
            else:
                selection = File(
                    f"assets/{name}/{available_images[random.randint(0, len(available_images) - 1)]}"
                )

            # Send image.
            await ctx.channel.send(file=selection)

        elif args.lower() == "all":
            # Send all pictures
            selection: list[File] = [
                File(f"assets/{name}/{f}") for f in available_images
            ]
            for i in range(0, len(selection), 10):
                await ctx.channel.send(files=selection[i : i + 10])

    @command(name="max")
    async def max_handler(self, ctx: Context, *, args=None):
        """
        The bestest boy.
        """
        await self.draw_picture("max", ctx, args)

    @command(name="misty")
    async def misty_handler(self, ctx: Context, *, args=None):
        """
        The bestest girl.
        """
        await self.draw_picture("misty", ctx, args)

    @command(name="faust")
    async def faust_handler(self, ctx: Context, *, args=None):
        """
        The bestest boy.
        """
        await self.draw_picture("faust", ctx, args)

    @command(name="pepsi")
    async def pepsi_handler(self, ctx: Context, *, args=None):
        """
        The bestest girl.
        """
        await self.draw_picture("pepsi", ctx, args)

    @command(name="hova")
    async def hova_handler(self, ctx: Context, *, args=None):
        """
        Perfection.
        """
        await self.draw_picture("hova", ctx, args)

    @Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return

        # Call Dogan a bitch 0.0025% of the time he sends a message.
        if message.author.id == 201156278557474817:
            if random.random() < 0.0025:
                await message.channel.send(
                    f"Hey {message.author.mention}, you a bitch"
                )

        # Elaine lame asf ngl.
        if message.author.id == 465249724237086730:
            if random.random() < 0.01:
                await message.reply("Irrelevant user detected")


class EightBall(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tiers = {
            "mild": [
                "Bro, be serious right now, {name}. 🙄",
                "Yeah right, in your dreams. 💀",
                "Ask me again when you're actually making sense, {mention}. 😐",
                "Honestly? You already know the answer is no. 😬",
                "Signs point to... why are you even asking? 🤦",
                "Sure, if everything goes completely backwards. 🙃",
                "Outlook isn't great, {name}.",
                "Maybe, don't hold your breath.",
            ],
            "unhinged": [
                "Are you fucking out of your mind, {name}? 💀",
                "Man, take your clown ass somewhere else before I lose my temper. 🤡",
                "Yeah right, in your delusional ass dreams, {mention}. 😂",
                "I wouldn't bet a dime of your broke ass luck on that. 💸",
                "Only if pigs fly and your ass starts making sense, {name}. 🐷",
                "What kind of stupid-ass question is that? 🎱",
                "Yeah, sure, whatever helps you sleep at night, {name}.",
                "Nah, chief, that ain't it.",
            ],
            "nuclear": [
                "Hell fucking no, dumbass {mention}. 💀",
                "That is easily the dumbest shit I've seen all week, {name}. 🤦",
                "Ask me again when you have at least two fucking brain cells to rub together, {mention}. 🧠",
                "Bullshit. Pure, unadulterated, grade-A bullshit. 🚫",
                "Signs point to you being cooked as hell, {name}. 🔥",
                "Why the fuck are you asking an 8-ball when you clearly need help, {mention}? 😬",
                "Not a chance in hell, {name}—even the universe laughed at that shit. 🎱",
                "Get the fuck outta here with that nonsense, {mention}. 💀",
                "Fuck yeah, obviously, {name}.",
                "Hell no, not in a million years.",
            ],
        }
        self.am_i_responses = {
            "mild": [
                "Bro, why are you asking an 8-ball who you are, {name}? 🙄",
                "Only you can answer that one, {mention}.",
            ],
            "unhinged": [
                "Why the hell are you asking me, {name}? Go figure your own shit out. 🤡",
                "Ask yourself that in the mirror, {mention}.",
            ],
            "nuclear": [
                "How the fuck would a plastic ball know, {name}? Figure your life out. 💀",
                "Bro, touch some grass and answer your own damn question, {mention}.",
            ],
        }

    def _parse_tier_and_question(self, raw_input: str):
        parts = raw_input.strip().split(maxsplit=1)
        if parts:
            candidate = parts[0].lower()
            if candidate in self.tiers:
                question = parts[1].strip() if len(parts) > 1 else ""
                return candidate, question

        chosen_tier = random.choice(list(self.tiers.keys()))
        return chosen_tier, raw_input.strip()

    @commands.command(
        name="8ball",
        aliases=["eightball"],
        help="Ask the Magic 8-Ball a yes/no question!",
    )
    async def eightball(self, ctx, *, prompt: str = None):
        if not prompt or not prompt.strip():
            await ctx.send(
                "🎱 Ask an actual question first. Examples:\n"
                "`!8ball Am I cooked?`\n"
                "`!8ball nuclear Am I getting rich?`"
            )
            return

        tier, question = self._parse_tier_and_question(prompt)
        if not question:
            await ctx.send(
                f"🎱 You picked `{tier}`, now type an actual question after it."
            )
            return

        if question.lower().startswith("am i "):
            pool = self.am_i_responses[tier]
        else:
            pool = self.tiers[tier]

        template = random.choice(pool)
        answer = template.format(
            mention=ctx.author.mention,
            name=ctx.author.display_name,
        )

        tier_colors = {
            "mild": discord.Color.from_rgb(88, 101, 242),
            "unhinged": discord.Color.from_rgb(245, 158, 11),
            "nuclear": discord.Color.from_rgb(220, 38, 38),
        }

        embed = discord.Embed(
            title="🎱 Magic 8-Ball",
            color=tier_colors[tier],
        )
        embed.add_field(name="Question", value=question, inline=False)
        embed.add_field(name="Answer", value=f"**{answer}**", inline=False)
        embed.set_footer(
            text=f"Asked by {ctx.author.display_name} • Tier: {tier.upper()}"
        )

        await ctx.send(embed=embed)


async def setup(bot: Bot):
    await bot.add_cog(FunnyCog(bot))
    await bot.add_cog(EightBall(bot))

