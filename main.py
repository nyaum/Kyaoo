import discord
from discord.ext import commands, tasks
import os
from dotenv import load_dotenv

load_dotenv()

class MabiBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        # 명령어를 직접 처리하기보다 app_commands(슬래시 명령어) 위주로 설계
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # cogs 폴더 내의 모든 파일을 로드
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py'):
                await self.load_extension(f'cogs.{filename[:-3]}')
                print(f"✅ Loaded Cog: {filename}")
        
        # 슬래시 명령어 동기화
        await self.tree.sync()

    async def on_ready(self):
        print(f"🚀 {self.user} 로그인 완료!")
        if not self.change_status.is_running():
            self.change_status.start()

    @tasks.loop(minutes=1.0)
    async def change_status(self):
        await self.change_presence(activity=discord.Game(name=f"{len(self.guilds)}개의 서버와 함께하고 있어요"))

bot = MabiBot()
bot.run(os.getenv("DISCORD_TOKEN"))