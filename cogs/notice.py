import discord
from discord import app_commands
from discord.ext import commands
from bs4 import BeautifulSoup
import urllib.request
from datetime import datetime

class Notice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="공지사항", description="최근 공지사항을 가져옵니다.")
    async def 공지사항(self, interaction: discord.Interaction):
        with urllib.request.urlopen("https://mabinogi.nexon.com/page/news/notice_list.asp") as response:
            html = response.read()
            soup = BeautifulSoup(html, 'html.parser')
            notice_div = soup.find('div',{'id':"div_contents"})
            notice_main = notice_div.find('ul',{'class':'notice'})

            notice_li = notice_main.find_all('li')
        
            embed = discord.Embed(timestamp=datetime.now(), color=0xFFD700)

            for notice in notice_li[:10]:
                try:
                    # 1. 공지 타입 추출 및 아이콘 매칭
                    type_tag = notice.find('div', {'class': 'type'})
                    notice_type = type_tag.get_text(strip=True) if type_tag else "일반"

                    # 2. 제목 및 링크 추출 (이미지 태그 제외 처리)
                    dt_tag = notice.find('dt')
                    a_tag = dt_tag.find('a') if dt_tag else None
                    
                    if not a_tag:
                        continue

                    # 'New' 아이콘 등을 제외한 순수 제목만 가져오기
                    title = a_tag.find(string=True, recursive=False).strip()
                    link = "https://mabinogi.nexon.com/page/news/" + a_tag['href']

                    # 3. 날짜 추출
                    date_tag = notice.find('span', {'class': 'date'})
                    date = date_tag.get_text(strip=True) if date_tag else "날짜 불명"

                    # 4. 임베드 필드 추가
                    embed.add_field(
                        name=f"{notice_type}",
                        value=f"[{title}]({link})\n > {date} 에 작성",
                        inline=True
                    )
                except Exception as e:
                    print(f"크롤링 중 개별 항목 오류: {e}")
                    continue

            embed.set_author(name="마비노기 최신 소식")
            embed.set_footer(text="Data based on NEXON Mabinogi")
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Notice(bot))