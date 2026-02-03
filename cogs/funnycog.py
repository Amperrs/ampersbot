import asyncio, datetime, json, os, pickle, random

from discord import File
from discord.ext.commands import Bot, Cog, command, Context
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging
from zoneinfo import ZoneInfo
from lib.utils import log_shiny_winner

task_schedules: dict[list[datetime.datetime]] = {}
task_schedules["cat_fact_loop"] = [datetime.time(hour = h, minute = 30, tzinfo = ZoneInfo("America/New_York")) 
                                    for h in range(0, 24, 2) if h not in [2, 4, 6]]


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "FunnyCog", level)


class FunnyCog(Cog): #funny commands, pets, etc.


    def __init__(self: Cog, bot: Bot):
        log("Initializing.")
        
        self._bot = bot
        self._last_member = None
        self.__cog_name__: str = "FunnyCog"
        self._fortunes: list[str] = json.load(open("assets/fortunes.json"))
        self._draws: dict[int] = {"max": 0, "misty": 0, "faust": 0, "pepsi": 0, "hova": 0}
        with open("assets/draws.pkl", "rb") as f:
            self._draws = pickle.load(f)
        
        log("Initialization complete.")


    def cog_unload(self):
        pass

    @command(name = "dwayne")
    async def dwayne_handler(self, ctx: Context):
        """
            Dwayne the wok.
        """
        await ctx.channel.send(file = File("assets/dwayne/china.gif"))


    @command(name = "bladee")
    async def bladee_handler(self, ctx: Context):
        """
           Love this cute fella
        """
        await ctx.channel.send("Love this cute fella", file = File("assets/bladee/bladee.gif"))

    @command(name = "crooked")
    async def crooked_handler(self, ctx: Context):
        """
           I naturally walk crooked g
        """
        await ctx.channel.send("https://www.youtube.com/watch?v=E3UYGw8Cn0w")


    @command(name = "shiny")
    async def shiny_handler(self, ctx: Context):
        """
           Shows the list of shiny pets found so far.
        """
        draws: str = f"Total Draws:\nMax: {self._draws["max"]}\n"
        draws += f"Misty: {self._draws["misty"]}\n"
        draws += f"Pepsi: {self._draws["pepsi"]}\n"
        draws += f"Faust: {self._draws["faust"]}\n"
        draws += f"Hova: {self._draws["hova"]}\n"
        try:
            with open("assets/shiny_winners.txt", "r", encoding="utf-8") as f:
                winners = f.read().strip()
            if not winners:
                await ctx.send(f"No shiny pets found yet.\n{draws}")
                return
            else:
                await ctx.send(f"**Shiny Winners so far:**\n```{winners}```\n{draws}")
        except FileNotFoundError:
            await ctx.send(f"No shiny pets found yet.\n{draws}")


    @command(name = "load")
    async def load_handler(self, ctx: Context, *, args = None):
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
                bar = '█' * i + ' ' * (bar_length - i)
                await message.edit(content=f"{loading_text}\n[{bar}] {percent}%\n❌ Failed to load {args}. Please try again.")
                return
            percent = int((i / bar_length) * 100)
            bar = '█' * i + ' ' * (bar_length - i)
            await message.edit(content=f"{loading_text}\n[{bar}] {percent}%")
            await ctx.bot.loop.create_task(asyncio.sleep(0.15 + random.uniform(0, 0.1)))
        await message.edit(content=f"{loading_text}\n[{'█' * bar_length}] 100%\nDone.")


    @command(name = "elaine")
    async def elaine_handler(self, ctx: Context):
        """
            Genshin or jakin'.
        """
        if random.randint(1,5) == 3:
            await ctx.channel.send(file=File("assets/elaine/jaking-it.gif"))
        else:
            await ctx.channel.send(file=File("assets/elaine/genshin.jpeg"))


    @command(name = "fortune")
    async def fortune_handler(self, ctx: Context):
        """
            Gives a random fortune.
        """
        choice: int = random.randint(0,len(self._fortunes)-1)
        await ctx.reply(self._fortunes[choice])

    @command(name = "andrew")
    async def andrew_handler(self, ctx: Context):
        """
            Start your day right!
        """
        img: str = f"assets/andrew/cat_{datetime.datetime.now().strftime("%A").lower()}.png"
        await ctx.channel.send(file = File(img))


    async def draw_picture(self, name, ctx: Context, args):

        # Only allow command to be ran in certain channels.
        allowed_channels: list[int] = [1414756020219281507, # shiny-hunting
                                       1011440019141038190, # amperstesting
                                       1413701358338703500] # ampersbot-dev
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
            if random.randint(1,1365) == 420:
                selection = File(f"/opt/storage/shiny/shiny_{name}.png")
                log_shiny_winner(ctx, name)
            else:
                selection = File(f"assets/{name}/{available_images[random.randint(0, len(available_images) - 1)]}")

            # Send image.
            await ctx.channel.send(file = selection)

        elif args.lower() == "all":
            # Send all pictures
            selection: list[File] = [File(f"assets/{name}/{f}") for f in available_images]
            for i in range(0, len(selection), 10):
                await ctx.channel.send(files=selection[i:i+10])


    @command(name = "max")
    async def max_handler(self, ctx: Context, *, args = None):
        """
            The bestest boy.
        """
        await self.draw_picture("max", ctx, args)

    @command(name = "misty")
    async def misty_handler(self, ctx: Context, *, args = None):
        """
            The bestest girl.
        """
        await self.draw_picture("misty", ctx, args)

    @command(name = "faust")
    async def faust_handler(self, ctx: Context, *, args = None):
        """
            The bestest boy.
        """
        await self.draw_picture("faust", ctx, args)

    @command(name = "pepsi")
    async def pepsi_handler(self, ctx: Context, *, args = None):
        """
            The bestest girl.
        """
        await self.draw_picture("pepsi", ctx, args)

    @command(name = "hova")
    async def hova_handler(self, ctx: Context, *, args = None):
        """
            Perfection.
        """
        await self.draw_picture("hova", ctx, args)

    @Cog.listener()
    async def on_message(self, message):
        """
            Call Dogan a bitch 0.0025% of the time he sends a message.
        """
        TARGET_USER_ID = 201156278557474817  # <-- DOGAN
        if message.author.id == TARGET_USER_ID and not message.author.bot:
            if random.random() < 0.0025:
                await message.channel.send(f"Hey {message.author.mention}, you a bitch")

    @Cog.listener()
    async def on_message(self, message):
        """
            Elaine lame asf ngl.
        """
        TARGET_USER_ID = 465249724237086730  # <-- elaine
        if message.author.id == TARGET_USER_ID and not message.author.bot:
            if random.random() < 0.01:
                await message.channel.reply(f"Irrelevant user detected")



async def setup(bot: Bot):
    await bot.add_cog(FunnyCog(bot))



