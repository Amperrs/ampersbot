import asyncio, random

from discord import Embed, Member
from discord.ext.commands import Bot, Cog, Context, command
from lib import logging as mylogging, data
from logging import DEBUG, ERROR, INFO, WARN

def log(message: str, level: int = DEBUG):
    mylogging.log(message, "BattleCog", level)


class BattleCog(Cog):

    def __init__(self: Cog, bot: Bot):
        log("Initializing.")
        self._bot: Bot = bot
        self._last_member = None
        self.__cog_name__ = "BattleCog"

        log("Initialization complete.")


    @command(name = "battle")
    async def battle_handler(self, ctx: Context, opp: Member):
        """
            Battle another member of the server.
        """

        if opp.status == "offline":
            await ctx.reply("You can only battle someone who is currently online.")
            return

        if opp.id == ctx.author.id:
            await ctx.reply("You cannot battle yourself!")
            return
        
        # Author is P1
        # opp    is P2

        killfeed: list[str] = ["","",""]
        hp: list[int] = [100, 100]
        players: tuple[Member] = (ctx.author, opp)

        title: str = f"__Chat Battle__\n{ctx.author.display_name} vs. {opp.display_name}"
        desc = f"{killfeed[0]}\n{killfeed[1]}\n{killfeed[2]}\n|"
        embed = Embed(title = title, description = desc, color = 0x00ff00)
        embed.add_field(name = ctx.author.display_name, value = hp[0])
        embed.add_field(name = opp.display_name, value = hp[1])
        msg = await ctx.reply(embed = embed)

        turn: int = random.randint(0,1)
        while hp[0] > 0 and hp[1] > 0:
            # Swap turns
            turn = 1 - turn

            # Calculate damage
            dmg: int = random.randint(0, 12)
            crit: bool = random.randint(0, 5) == 3
            if crit: dmg *= 2

            killfeed.pop(0)
            killfeed.append(f"__{players[turn].display_name}__ hit __{players[1 - turn].display_name}__ for *{dmg}*")

            hp[1 - turn] -= dmg
            if hp[1 - turn] < 0: hp[1 - turn] = 0
            desc = f"|\n{killfeed[0]}\n{killfeed[1]}\n{killfeed[2]}\n|"
            embed = Embed(title = title, description = desc, color = 0x00ff00)
            embed.add_field(name = players[0].display_name, value = f"{hp[0]}/100")
            embed.add_field(name = players[1].display_name, value = f"{hp[1]}/100")


            await msg.edit(embed = embed)
            await asyncio.sleep(1.5)

        winner: Member = players[hp[0] < hp[1]]
        data.MEMBER_EXPERIENCE[str(winner.id)] += 2 + (hp[0] if hp[0] > 0 else hp[1])
        data.save_data()
        embed.add_field(name = "Results", value = f"{winner.display_name} wins!", inline = False)
        await msg.edit(embed = embed)
        


    
async def setup(bot: Bot):
    await bot.add_cog(BattleCog(bot))