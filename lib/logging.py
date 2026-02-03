import logging
from datetime import datetime

_LOGGER: logging.Logger = logging.getLogger("AmpersBot")

@staticmethod
def setup_logging(): logging.basicConfig(   filename    = 'logs/ampersbot.log',
                                            encoding    = 'utf-8',
                                            level       = logging.DEBUG,
                                            datefmt= '%H:%M:%S.%f %Z')
            
@staticmethod
def log(message: str, signature: str = "N/A", level: int = logging.DEBUG) -> None:
    """
        Logs and prints a message with timestamp.
    """
    now: datetime = datetime.now().astimezone()
    timestamp: str = now.strftime('%H:%M:%S.%f')[:-3] + f" {now.tzname()}"
    message: str = f"{timestamp}:{signature}:{message}"

    print(message)
    _LOGGER.log(    level   = level,
                    msg     = message)