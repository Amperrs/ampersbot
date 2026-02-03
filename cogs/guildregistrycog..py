from discord import Guild
from discord.ext.commands import Bot, Cog, command, Context, is_owner
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "GuildRegistryCog", level)


@is_owner()
class GuildRegistryCog(Cog):

    def __init__(self, bot):
        self.__cog_name__ = "GuildRegistryCog"
        self._bot = bot




    @Cog.listener()
    async def on_guild_join(self, guild: Guild):
        await guild.create_text_channel(name = "ampersbot-info",
                                            reason = "This channel will be used to communicate important AmpersBot information to administrators.")




    @command(name = "register")
    async def register_handler(self, ctx: Context):
        await self.on_guild_join(ctx.guild)


async def setup(bot: Bot):
    await bot.add_cog(GuildRegistryCog(bot))