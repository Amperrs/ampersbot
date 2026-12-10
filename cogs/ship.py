import random
import discord
from discord import app_commands
from discord.ext import commands


class Ship(commands.Cog):

  def __init__(self, bot):
    self.bot = bot

  @app_commands.command(
      name="ship", description="Check compatibility between two members!"
  )
  @app_commands.describe(
      member1="The first person",
      member2="The second person (defaults to you)",
  )
  async def ship(
      self,
      interaction: discord.Interaction,
      member1: discord.Member,
      member2: discord.Member = None,
  ):
    if member2 is None:
      member2 = interaction.user

    # Create a blended ship name
    name1 = member1.display_name
    name2 = member2.display_name
    ship_name = name1[: len(name1) // 2] + name2[len(name2) // 2 :]

    # Deterministic score based on user IDs so it stays consistent
    random.seed(member1.id + member2.id)
    score = random.randint(0, 100)
    random.seed()  # Reset seed

    # Build progress bar
    filled = score // 10
    bar = "🟩" * filled + "⬜" * (10 - filled)

    # Determine verdict
    if score == 100:
      verdict = "True Soulmates! 💍"
    elif score > 75:
      verdict = "Heavy chemistry! 🔥"
    elif score > 50:
      verdict = "Decent match! 👍"
    elif score > 25:
      verdict = "Bit rocky... 😬"
    else:
      verdict = "Absolute disaster! 💀"

    embed = discord.Embed(
        title="🚢 Ship Compatibility", color=discord.Color.from_rgb(255, 105, 180)
    )
    embed.description = (
        f"**{name1}** x **{name2}**\n\n**Ship Name:**"
        f" {ship_name}\n**Compatibility:** {score}%\n{bar}\n\n*Verdict:* {verdict}"
    )

    await interaction.response.send_message(embed=embed)


async def setup(bot):
  await bot.add_cog(Ship(bot))
