from discord.ext.commands import Context
from functools import wraps

def is_ampers(ctx: Context) -> bool:
    """
        Ensures only Ampers can use :).
    """
    return ctx.author.id == 96700286621474816
    

def is_developer(ctx: Context):
    if ctx.author.guild_permissions.administrator: return True
    if "developer" in [r.name.lower() for r in ctx.author.roles]:
        return True
    return False


def can_control_player(ctx: Context) -> bool:
    """
    Ensures the member of a command has rights to control the audio player.
    This ensures the member is in a voice channel and if the bot is in a voice
    channel, ensures the member is in the same channel. Administrators always have rights.
    """
    if ctx.author.guild_permissions.administrator: return True
    if ctx.author.voice:
        if not ctx.guild.voice_client: return True
        if ctx.author.voice.channel == ctx.guild.voice_client.channel:
            return True
    return False