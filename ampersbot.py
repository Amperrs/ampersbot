import os

from discord import Intents
from discord.ext.commands import Bot, DefaultHelpCommand
from logging import DEBUG, WARN, ERROR, INFO
from lib import logging as mylogging
from lib.data import EPOCH
from time import time


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "AmpersBot", level)


help_options = {"no_category": "Other"}
help_command = DefaultHelpCommand(options = help_options)
bot: Bot = Bot(   command_prefix     = "!",
                                    intents            = Intents.all(),
                                    _help_command      = help_command,
                                    case_insensitive   = True)


class AmpersBot():

    def __init__(self):
        self._token: str = os.environ["AMPERSBOT_TOKEN"]
        mylogging.setup_logging()

        log("Initializing...")


    @property
    def token(self) -> str:
        return self._token


    @bot.event
    async def on_ready():
        """
            Runs when the bot is done doing its backend magic.
        """

        # Load cogs.
        for f in os.listdir(f"{os.getcwd()}/cogs"):
            if ".." not in f:
                if f.endswith(".py"):
                    await bot.load_extension(f"cogs.{f.strip(".py")}")
        log("Loaded cogs.")


        log("Startup complete.")
        EPOCH = time()
        

    def run(self):
        bot.run(self.token)


ampersbot = AmpersBot()

ampersbot.run()