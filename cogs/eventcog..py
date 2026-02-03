from discord.ext.commands import Bot, Cog
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging

def log(message: str, level: int = DEBUG):
    mylogging.log(message, "EventCog", level)

class EventCog(Cog):

    def __init__(self: Cog, bot: Bot):
        log("Initializing.")
        import time
        self._start_time: float = time.time()
        self._bot: Bot = bot
        self._last_member = None
        self.pfp_updater.start()
        self.__cog_name__ = "EventCog"
        log("Initialization complete.")


    
async def setup(bot: Bot):
    await bot.add_cog(EventCog(bot))