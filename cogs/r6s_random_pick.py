import json
import random
import discord
from pathlib import Path
from discord import app_commands
from discord.ext import commands

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def load_operators(filename):
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

attack_operators = load_operators('attackers.json')
defence_operators = load_operators('defenders.json')

class R6SRandomPickCog(commands.Cog, name='R6SRandomPick'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='r', description='キャラ　ランダムピック')
    @app_commands.choices(t = [
        app_commands.Choice(name="attacker", value="attack"),
        app_commands.Choice(name="defender", value="defence")
    ])
    async def character_random_pick(self, interaction: discord.Interaction, t: str):
        if t == "attack":
            character = random.choice(attack_operators)

            embed = discord.Embed(
                title='R6S Attack Random Character Result',
                color=0x9f7272,
                description=character['name']
            )

            embed.set_author(
                name=self.bot.user,
                icon_url=self.bot.user.display_avatar.url
            )

            embed.set_image(url=character['thumbnail'])

            embed.set_thumbnail(url=character['icon'])

            await interaction.response.send_message(embed=embed)

        else:
            character = random.choice(defence_operators)

            embed = discord.Embed(
                title='R6S Defence Random Character',
                color=0x9f7272,
                description='R6S Defence Random Character Result'
            )

            embed.set_author(
                name=self.bot.user,
                icon_url=self.bot.user.display_avatar.url
            )

            embed.set_image(url=character['thumbnail'])

            embed.set_thumbnail(url=character['icon'])

            await interaction.response.send_message(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(R6SRandomPickCog(bot))