
import datetime
import pytz  # pip install pytz
import json
import os
from discord.ext import commands, tasks

class BirthdayCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.__cog_name__ = "BirthdayCog"
        self.load_birthdays()
        self.check_birthdays.start()
    

    def cog_unload(self):
        self.check_birthdays.cancel()

    @tasks.loop(time=datetime.time(hour=0, minute=0, tzinfo=pytz.timezone('US/Eastern')))
    async def check_birthdays(self):
        today = datetime.datetime.now(pytz.timezone('US/Eastern')).strftime("%Y-%m-%d")
        for user_id, birthday in self.birthdays.items():
            if birthday[5:] == today[5:]:  # Compare MM-DD
                channel = self.bot.get_channel(950180720511443005)
                if channel:
                    await channel.send(f"Happy birthday <@{user_id}>! 🎉")
    

    @check_birthdays.before_loop
    async def before_check_birthdays(self):
        await self.bot.wait_until_ready()


    def save_birthdays(self):
        with open("birthdays.json", "w") as f:
            json.dump(self.birthdays, f)


    def load_birthdays(self):
        if os.path.exists("birthdays.json"):
            with open("birthdays.json", "r") as f:
                self.birthdays = json.load(f)
        else:
            self.birthdays = {}

    def set_birthday(self, user_id: int, birthday: str):
        self.birthdays[str(user_id)] = birthday  # Store as string for JSON compatibility
        self.save_birthdays()

    @commands.command(name="setbirthday")
    @commands.has_role("Developer")
    async def set_birthday_command(self, ctx, *, birthday: str):
        """Set your birthday. Usage: !setbirthday YYYY-MM-DD"""
        self.set_birthday(ctx.author.id, birthday)
        await ctx.send(f"Birthday set for {ctx.author.mention}: {birthday}")