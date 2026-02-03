import lib.data, os, pickle
from discord import Embed, Status, TextChannel, Member, Message, Guild
from discord.ext.commands import Bot, Cog, command, Context, has_permissions, is_owner
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "RankingCog", level)

class RankingCog(Cog):

    def __init__(self: Cog, bot: Bot):
        log("Initializing.")

        self._bot: Bot = bot
        self._last_member = None
        self.__cog_name__: str = "RankingCog"
        self.update_member_list()

        log("Initialization complete.")

    def update_member_list(self):
        for guild in self._bot.guilds:
            for member in guild.members:
                id = str(member.id)
                if id not in lib.data.MEMBER_EXPERIENCE:
                    self.add_user(id)
                    print(f"{member.display_name} added to member rankings.")

    def load_data(self):
        with open("assets/rankings.pkl", "rb") as f:
            return pickle.load(f)
        
    def add_user(self, id: str):
        if id not in lib.data.MEMBER_EXPERIENCE:
            lib.data.MEMBER_EXPERIENCE[id] = 0
            lib.data.save_data()
    
    def add_experience(self, id: str, amount: int):
        lib.data.MEMBER_EXPERIENCE[id] += amount
        lib.data.save_data()

    def get_experience(self, id: str):
        return lib.data.MEMBER_EXPERIENCE[id]
    
    def get_rank(self, id: int):
        rank = 1
        exp = self.get_experience(id)
        for m in lib.data.MEMBER_EXPERIENCE:
            if lib.data.MEMBER_EXPERIENCE[m] > exp: rank += 1
        return rank

    @command(name = "rank")
    async def rank_handler(self, ctx: Context, member: Member = None):
        """
            Shows your rank or someone else's.
        """

        # Get target user's ID.
        if not member: member = ctx.author
        id: str = str(member.id)

        # Add user if they don't exist
        if id not in lib.data.MEMBER_EXPERIENCE:
            lib.data.MEMBER_EXPERIENCE[id] = 0
            lib.data.save_data()

        # Reply with the rank.
        title = f"__{member.display_name} is Rank {self.get_rank(id)}__"
        desc = f"Experience: {self.get_experience(id)}"
        embed = Embed(title = title, description = desc, color = 0x00ff00)
        embed.set_image(url = member.display_avatar.url)
        await ctx.reply(content = f"{title}", embed = embed)


    @command(name = "ranks")
    async def ranks_handler(self, ctx: Context, member: Member = None):
        """
            Shows the top 10 ranks.
        """

        top10 = sorted(lib.data.MEMBER_EXPERIENCE.items(), key = lambda x: x[1], reverse=True)[:5]
        g: Guild = ctx.guild
        embed = Embed(title = f"__**{g.name} Ranks**__", description = "__*Top 5 in Experience:*__")
        place: int = 1
        for m in top10:
            embed.add_field(name = f"{place}: __{self._bot.get_user(int(m[0])).display_name}__", value = f"- {m[1]}", inline=False)
            place += 1
        embed.set_image(url = self._bot.get_user(int(top10[0][0])).display_avatar.url)
        await ctx.reply(embed = embed)


    @command(name = "set")
    @is_owner()
    async def set_handler(self, ctx: Context, member: Member = None, amount: int = -1):
        lib.data.MEMBER_EXPERIENCE[str(member.id)] = amount
        lib.data.save_data()


    @command(name = "save")
    async def save_handler(self, ctx: Context, member: Member = None):
        """
            Save
        """
        lib.data.save_data()


async def setup(bot: Bot):
    await bot.add_cog(RankingCog(bot))