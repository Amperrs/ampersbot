import discord
from discord.ext import commands
import random

class Ship(commands.Cog):
    def init(self, bot):
        self.bot = bot

    @commands.command(name="ship", help="Check compatibility between two members!")
    async def ship(self, ctx, member1: discord.Member, member2: discord.Member = None):
        if member2 is None:
            member2 = ctx.author

        name1 = member1.display_name
        name2 = member2.display_name
        ship_name = name1[:len(name1)//2] + name2[len(name2)//2:]

        random.seed(member1.id + member2.id)
        score = random.randint(0, 100)
        random.seed()

        filled = score // 10
        bar = ":green_square:" * filled + ":white_large_square:" * (10 - filled)

        if score == 100:
            verdict = "True Soulmates! :ring:"
        elif score > 75:
            verdict = "Heavy chemistry! :fire:"
        elif score > 50:
            verdict = "Decent match! :thumbsup:"
        elif score > 25:
            verdict = "Bit rocky... :grimacing:"
        else:
            verdict = "Absolute disaster! :skull:"

        embed = discord.Embed(title=":ship: Ship Compatibility", color=discord.Color.from_rgb(255, 105, 180))
        embed.description = f"{name1} x {name2}\n\nShip Name: {ship_name}\nCompatibility: {score}%\n{bar}\n\nVerdict: {verdict}"

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Ship(bot))