import discord
from discord import app_commands
from discord.ext import commands
import aiohttp
import sqlite3
import os
from yarl import URL
from datetime import datetime

class Auction(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect("mabi_data.db")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)")
        conn.commit()
        conn.close()
    
    def save_items_to_db(self, new_items):
        conn = sqlite3.connect("mabi_data.db")
        cursor = conn.cursor()
        added_count = 0
        for name in new_items:
            # 중복된 이름은 UNIQUE 제약 조건에 의해 무시됩니다.
            cursor.execute("INSERT OR IGNORE INTO items (name) VALUES (?)", (name,))
            if cursor.rowcount > 0:
                added_count += 1
        conn.commit()
        conn.close()
        return added_count

    @app_commands.command(name="경매장", description="아이템 시세를 조회합니다.")
    async def price_check(self, interaction: discord.Interaction, 아이템: str):
        api_key = os.getenv("MABINOGI_API_KEY")
        headers = {"x-nxopen-api-key": api_key}
        
        # URL 인코딩 안전 처리를 위한 yarl 사용
        base_list_url = "https://open.api.nexon.com/mabinogi/v1/auction/list"
        base_hist_url = "https://open.api.nexon.com/mabinogi/v1/auction/history"
        
        list_url = URL(base_list_url).with_query(item_name=아이템)
        hist_url = URL(base_hist_url).with_query(item_name=아이템)

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(list_url, headers=headers) as r1, \
                        session.get(hist_url, headers=headers) as r2:
                    list_data = await r1.json()
                    hist_data = await r2.json()

            embed = discord.Embed(
                title=f"🔍 {아이템} 시세 정보", 
                color=0x66CCFF, 
                timestamp=datetime.now()
            )

            # 1. 데이터 추출 단계 수정
            # list_data가 리스트면 그대로 쓰고, 딕셔너리면 'auction' 키에서 가져옴
            if isinstance(list_data, list):
                auction_list = list_data
            elif isinstance(list_data, dict):
                auction_list = list_data.get('auction_item', [])
            else:
                auction_list = []

            # 2. 화면 출력 단계
            if auction_list:
                # 안전하게 가기 위해 get()을 사용하여 정렬
                sorted_items = sorted(auction_list, key=lambda x: x.get('auction_price_per_unit', 0))[:5]
                
                price_desc = ""
                for i, item in enumerate(sorted_items):
                    # 키값을 직접 참조([ ])하는 대신 .get( )을 쓰면 에러 방지에 좋습니다.
                    price = item.get('auction_price_per_unit', 0)
                    count = item.get('item_count', 0)
                    
                    p = format(price, ",")
                    price_desc += f"{i+1}. **{p}** Gold (수량: {count})\n"
                
                embed.add_field(name="💰 현재 최저가 매물", value=price_desc, inline=False)
            else:
                embed.add_field(name="💰 현재 최저가 매물", value="⚠️ 현재 경매장에 등록된 매물이 없습니다.", inline=False)

            # 2. 최근 거래 기록 (평균가 및 최근가)
            history_list = hist_data.get('auction_history', [])
            if history_list:
                avg = sum(h['auction_price_per_unit'] for h in history_list) // len(history_list)
                recent = history_list[0]['auction_price_per_unit']
                embed.add_field(
                    name="📈 최근 거래 동향 (24h)", 
                    value=f"평균가: **{format(avg, ',')}** Gold\n최근가: **{format(recent, ',')}** Gold", 
                    inline=False
                )
            else:
                embed.add_field(name="📈 최근 거래 동향 (24h)", value="최근 24시간 내 거래 내역이 없습니다.", inline=False)
            
            # 3. 필수 출처 표기 (Footer)
            # 넥슨 API 로고 등을 icon_url에 넣으면 더 공식 봇 같은 느낌을 줍니다.
            embed.set_footer(
                text="Data based on NEXON Open API"
            )

            await interaction.response.send_message(embed=embed)

        except Exception as e:
            print(f"Error: {e}")
            await interaction.response.send_message("❌ 시세 정보를 불러오는 중 오류가 발생했습니다.",ephemeral=True, delete_after=5)

    @price_check.autocomplete('아이템')
    async def item_autocomplete(self, interaction: discord.Interaction, current: str):
        conn = sqlite3.connect("mabi_data.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM items WHERE name LIKE ? LIMIT 25", (f"%{current}%",))
        results = cursor.fetchall()
        conn.close()
        return [app_commands.Choice(name=row[0], value=row[0]) for row in results]

    @app_commands.command(name="아이템업데이트", description="아이템 리스트를 갱신합니다.")
    async def update_items(self, interaction: discord.Interaction):
        # 1. API 키 로드 확인
        api_key = os.getenv("MABINOGI_API_KEY")
        if not api_key:
            await interaction.response.send_message("❌ 서버 설정에 API 키가 없습니다. .env 파일을 확인하세요.")
            return

        # 2. 헤더 구성 (None 값이 절대 들어가지 않도록 str로 감쌈)
        headers = {
            "x-nxopen-api-key": str(api_key)
        }
        
        url = "https://open.api.nexon.com/mabinogi/v1/auction/history"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        
                        # 데이터 구조가 예상과 다를 경우를 대비한 방어 코드
                        history_list = data.get('auction_history', [])
                        if not history_list:
                            await interaction.response.send_message("ℹ️ 최근 거래 내역이 비어있습니다.")
                            return

                        names = {h['item_name'] for h in history_list if h.get('item_name')}
                        added = self.save_items_to_db(names)
                        
                        await interaction.response.send_message(f"✅ 업데이트 완료! 새로운 아이템 {added}개가 추가되었습니다.",ephemeral=True, delete_after=5)
                    
                    elif resp.status == 401:
                        await interaction.response.send_message("❌ API 키가 유효하지 않습니다. (401 Unauthorized)",ephemeral=True, delete_after=5)
                    else:
                        error_text = await resp.text()
                        print(f"API Error: {resp.status} - {error_text}")
                        await interaction.response.send_message(f"❌ API 오류가 발생했습니다. (상태 코드: {resp.status})",ephemeral=True, delete_after=5)

        except Exception as e:
            print(f"Unexpected Error: {e}")
            await interaction.response.send_message(f"❌ 명령어 실행 중 예기치 못한 오류가 발생했습니다.",ephemeral=True, delete_after=5)


async def setup(bot):
    await bot.add_cog(Auction(bot))