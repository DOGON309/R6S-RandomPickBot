import os
import discord
from discord.ext import commands

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

cogs_dir = 'cogs'

class R6SRandomPickBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.voice_states = True
        intents.messages = True
        intents.message_content = True
        super().__init__(
            command_prefix='/',
            intents=intents,
            status=discord.Status.online,
            activity=discord.Activity(
                type=discord.ActivityType.streaming,
                name='R6Sランダムピック'
            )
        )

    async def setup_hook(self):
        print('setup hook start', flush=True)

        for filename in os.listdir(cogs_dir):
            if filename.endswith('.py'):
                try:
                    await self.load_extension(f'{cogs_dir}.{filename[:-3]}')
                    print(f'loaded {filename}', flush=True)
                except Exception as e:
                    print(f'FAILED to load {filename}: {e!r}', flush=True)

        synced = await self.tree.sync()

        print(f'グローバルに {len(synced)} 件のコマンドは同期しました', flush=True)

    async def on_read(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})', flush=True)

bot = R6SRandomPickBot()

if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)