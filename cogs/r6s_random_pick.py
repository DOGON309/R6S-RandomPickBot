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

async def RandomPick(bot: commands.Bot, interaction: discord.Interaction, t: str):
    if t == "attack":
        character = random.choice(attack_operators)

        embed = discord.Embed(
            title=character['name'],
            color=0x9f7272,
            description='R6S Attack Random Character Result'
        )

        embed.set_author(
            name=interaction.user,
            icon_url=interaction.user.display_avatar.url
        )

        embed.set_image(url=character['thumbnail'])

        embed.set_thumbnail(url=character['icon'])

        await interaction.response.send_message(embed=embed)

    else:
        character = random.choice(defence_operators)

        embed = discord.Embed(
            title=character['name'],
            color=0x9f7272,
            description='R6S Defence Random Character Result'
        )

        embed.set_author(
            name=interaction.user,
            icon_url=interaction.user.display_avatar.url
        )

        embed.set_image(url=character['thumbnail'])

        embed.set_thumbnail(url=character['icon'])

        if interaction.response.is_done():
            await interaction.followup.send(embed=embed)
        else:
            await interaction.response.send_message(embed=embed)

class R6SRandomPickView(discord.ui.View):
    def __init__(self, bot: commands.Bot, *, timeout=None):
        super().__init__(timeout=timeout)
        self.bot = bot

    @discord.ui.button(label="攻撃再ピック", style=discord.ButtonStyle.primary, custom_id=f"attack_repick")
    async def attack_repick(self, interaction: discord.Interaction, button: discord.ui.Button):
        await RandomPick(self.bot, interaction, "attack")
        await interaction.edit_original_response(view=R6SRandomPickView(self.bot))

    @discord.ui.button(label="防衛再ピック", style=discord.ButtonStyle.primary, custom_id=f"defence_repick")
    async def defence_repick(self, interaction: discord.Interaction, button: discord.ui.Button):
        await RandomPick(self.bot, interaction, "defence")
        await interaction.edit_original_response(view=R6SRandomPickView(self.bot))
        
class R6SRandomPickCog(commands.Cog, name='R6SRandomPick'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='r', description='キャラ　ランダムピック')
    @app_commands.choices(t = [
        app_commands.Choice(name="攻撃", value="attack"),
        app_commands.Choice(name="防衛", value="defence")
    ])
    async def character_random_pick(self, interaction: discord.Interaction, t: str):
        await RandomPick(self.bot, interaction, t)
        await interaction.edit_original_response(view=R6SRandomPickView(self.bot))

async def setup(bot: commands.Bot):
    await bot.add_cog(R6SRandomPickCog(bot))