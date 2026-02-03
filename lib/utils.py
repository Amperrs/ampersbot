import datetime
from discord.ext.commands import Bot, Cog, command, Context

def log_shiny_winner(ctx: Context, pet_name: str):
    """
    Logs the shiny winner to shiny_winners.txt with pet name, username, and date.
    """
    with open("assets/shiny_winners.txt", "a", encoding="utf-8") as f:
        f.write(
            f"{ctx.author.display_name} got shiny {pet_name} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        )