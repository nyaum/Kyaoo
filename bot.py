# https://discord.com/oauth2/authorize?client_id=1083608234977394748&permissions=8&integration_type=0&scope=bot

import discord
from discord import app_commands
from discord.ext import tasks
from discord.ui import Button, View
from discord import ButtonStyle
from datetime import datetime
from yarl import URL
from bs4 import BeautifulSoup
import urllib.request
import urllib.parse
import aiohttp  # 넥슨 API 호출용 (비동기 HTTP 클라이언트)
import sqlite3  # 아이템 DB 관리용 (내장 데이터베이스)
import asyncio  # 비동기 처리를 돕는 라이브러리
import logging
import os
import re
import random
from dotenv import load_dotenv

load_dotenv()

class aclient(discord.Client):
    def __init__(self):
         super().__init__(intents = discord.Intents.all())
         self.synced = False
    async def on_ready(self):
         await self.wait_until_ready()
         if not self.synced: 
             await tree.sync() 
             self.synced = True
             change_status.start()
             print(f"Logged in as {self.user}")

#region 파티 생성 / 참여 / 탈퇴 코드블럭
# 아르카나 선택 뷰
class Select_Arcana(discord.ui.View):
    def __init__(self, message_id):
        super().__init__()
        self.message_id = message_id

    @discord.ui.select(
        placeholder="함께할 아르카나를 선택하세요",
        min_values=1,
        max_values=1,
        options=[
            discord.SelectOption(value="SG", label="세이크리드 가드", emoji="<:SacredGuard:1500757648771911750>"),
            discord.SelectOption(value="SB", label="세인트 바드", emoji="<:SaintBard:1500757450347905075>"),
            discord.SelectOption(value="EK", label="엘레멘탈 나이트", emoji="<:ElementalKnight:1500757343988879360>"),
            discord.SelectOption(value="DM", label="다크 메이지", emoji="<:DarkMage:1500757515703554058>"),
            discord.SelectOption(value="AS", label="알케믹 스팅어", emoji="<:AlchemicStinger:1500757627230224495>"),
            discord.SelectOption(value="BL", label="블래스트 랜서", emoji="<:BlastLancer:1500757979652427937>"),
            discord.SelectOption(value="FA", label="포비든 알케미스트", emoji="<:ForbiddenAlchemist:1500758960855322725>"),
            discord.SelectOption(value="VG", label="베리어블 거너", emoji="<:VariableGunner:1500758226331893872>"),
            discord.SelectOption(value="MP", label="멜로딕 퍼피티어", emoji="<:MelodicPuppeteer:1500759070364270613>"),
            discord.SelectOption(value="FF", label="퓨리 파이터", emoji="<:FuryFighter:1500759109916688454>")
        ]
    )
    async def select_response(self, interaction: discord.Interaction, select: discord.ui.Select):
        msgId = self.message_id
        userId = interaction.user.id
        selected_arcana = select.values[0]

        channel = interaction.channel
        message = await channel.fetch_message(msgId)
        embed = message.embeds[0]

        arcana_map = {
            "SG": "<:SacredGuard:1500757648771911750> 세이크리드 가드",
            "SB": "<:SaintBard:1500757450347905075> 세인트 바드",
            "EK": "<:ElementalKnight:1500757343988879360> 엘레멘탈 나이트",
            "DM": "<:DarkMage:1500757515703554058> 다크 메이지",
            "AS": "<:AlchemicStinger:1500757627230224495> 알케믹 스팅어",
            "BL": "<:BlastLancer:1500757979652427937> 블래스트 랜서",
            "FA": "<:ForbiddenAlchemist:1500758960855322725> 포비든 알케미스트",
            "VG": "<:VariableGunner:1500758226331893872> 베리어블 거너",
            "MP": "<:MelodicPuppeteer:1500759070364270613> 멜로딕 퍼피티어",
            "FF": "<:FuryFighter:1500759109916688454> 퓨리 파이터"
        }

        for i, field in enumerate(embed.fields):
            if field.name == arcana_map[selected_arcana]:
                current_value = field.value.replace(">>>", "").strip()
                if current_value == chr(173):
                    new_value = f">>> <@{userId}>"
                else:
                    new_value = f"{field.value}\n<@{userId}>"
                embed.set_field_at(i, name=field.name, value=new_value, inline=True)
                break

        await message.edit(embed=embed)
        # 성공 후 드랍다운 제거
        await interaction.response.edit_message(
            content=f"따뜻한 모닥불에 자리를 잡았습니다!", 
            view=None,
            delete_after=5
        )

client = aclient()
tree = app_commands.CommandTree(client)

@tasks.loop(minutes=1.0)
async def change_status():
    await client.change_presence(activity=discord.Game(name=f"{len(client.guilds)}개의 서버와 함께하고 있어요"))

@tree.command(name='파티', description="마비노기 파티 모집 공고를 생성합니다.") 
async def 파티생성(interaction: discord.Interaction, 어디:str, 언제:str, 할말:str):
    img_num = random.choice(list(range(1, 109)) + list(range(200, 203)))
    formatted_num = f"{img_num:03d}"
    
    if img_num >= 100 or img_num >= 200:
        img_url = f"https://ssl.nexon.com/s2/game/mabinogi/mabiweb/wallpaper/illust_{img_num}_1920x1080.jpg"
    elif img_num >= 86:
        img_url = f"https://ssl.nexon.com/s2/game/mabinogi/mabiweb/wallpaper/illust_{formatted_num}_1920x1080.jpg"
    elif img_num >= 72:
        img_url = f"https://ssl.nexon.com/s2/game/mabinogi/c3/pds/wallpaper2/illust_{formatted_num}_1920x1080.jpg"
    else:
        img_url = f"https://ssl.nexon.com/s2/game/mabinogi/c3/pds/wallpaper/illust_{formatted_num}_1920x1200.jpg"

    embed = discord.Embed(timestamp=datetime.now(), color=0xFFD700)
    embed.add_field(name=":round_pushpin:  어디 가요", value=f"> {어디}", inline=True)
    embed.add_field(name=":clock2:  언제 가요", value=f"> {언제}", inline=True)
    embed.add_field(name=chr(173), value="", inline=False)
    embed.add_field(name=":speech_balloon:  할말 있대요", value=f"> _{할말}_", inline=False)
    embed.add_field(name=chr(173), value="", inline=False)

    arcana_list = [
        "<:SacredGuard:1500757648771911750> 세이크리드 가드", "<:SaintBard:1500757450347905075> 세인트 바드",
        "<:ElementalKnight:1500757343988879360> 엘레멘탈 나이트", "<:DarkMage:1500757515703554058> 다크 메이지",
        "<:AlchemicStinger:1500757627230224495> 알케믹 스팅어", "<:BlastLancer:1500757979652427937> 블래스트 랜서",
        "<:ForbiddenAlchemist:1500758960855322725> 포비든 알케미스트", "<:VariableGunner:1500758226331893872> 베리어블 거너",
        "<:MelodicPuppeteer:1500759070364270613> 멜로딕 퍼피티어", "<:FuryFighter:1500759109916688454> 퓨리 파이터"
    ]
    for name in arcana_list:
        embed.add_field(name=name, value=f">>> {chr(173)}", inline=True)

    embed.set_image(url=img_url)

    # 버튼 생성
    view = View(timeout=None)
    join_btn = Button(label="캠프파이어 합류", emoji="🔥", style=ButtonStyle.green)
    leave_btn = Button(label="자리에서 일어나기", emoji="👣", style=ButtonStyle.secondary)

    async def join_callback(interaction: discord.Interaction):
        user_mention = f"<@{interaction.user.id}>"
        # 중복 체크
        if any(user_mention in f.value for f in interaction.message.embeds[0].fields):
            return await interaction.response.send_message("이미 모닥불에 앉아 있습니다!", ephemeral=True, delete_after=5)
        await interaction.response.send_message(view=Select_Arcana(interaction.message.id), ephemeral=True)

    async def leave_callback(interaction: discord.Interaction):
        user_mention = f"<@{interaction.user.id}>"
        message = interaction.message
        embed = message.embeds[0]
        found = False
        for i, field in enumerate(embed.fields):
            if user_mention in field.value:
                new_value = field.value.replace(f"\n{user_mention}", "").replace(user_mention, "")
                if not new_value.replace(">>>", "").strip() or new_value.replace(">>>", "").strip() == chr(173):
                    new_value = f">>> {chr(173)}"
                embed.set_field_at(i, name=field.name, value=new_value, inline=True)
                found = True
                break
        if found:
            await message.edit(embed=embed)
            await interaction.response.send_message("먼지를 털고 자리에서 일어났습니다.", ephemeral=True, delete_after=5)
        else:
            await interaction.response.send_message("아직 참여 중이 아닙니다.", ephemeral=True, delete_after=5)

    join_btn.callback = join_callback
    leave_btn.callback = leave_callback
    view.add_item(join_btn)
    view.add_item(leave_btn)

    await interaction.response.send_message(embed=embed, view=view)
#endregion 

#region 경매장 코드블럭

# 1. DB 초기화 (봇 실행 시 호출)
def init_item_db():
    conn = sqlite3.connect("mabi_data.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_item_db() # 봇 시작 전 DB 준비

# 2. 아이템 저장 함수
def save_items_to_db(new_items):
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

@tree.command(name="아이템업데이트", description="최근 경매장 내역으로 아이템 리스트를 갱신합니다.")
async def update_items(interaction: discord.Interaction):
    # await interaction.response.defer(ephemeral=True)
    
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
                    added = save_items_to_db(names)
                    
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

@tree.command(name="경매장", description="아이템의 최저가와 최근 거래가를 조회합니다.")
async def price_check(interaction: discord.Interaction, 아이템: str):
    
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
async def item_autocomplete(interaction: discord.Interaction, current: str):
    if not current:
        return []
    
    conn = sqlite3.connect("mabi_data.db")
    cursor = conn.cursor()
    # 입력된 텍스트가 포함된 아이템 25개 검색
    cursor.execute("SELECT name FROM items WHERE name LIKE ? LIMIT 25", (f"%{current}%",))
    results = cursor.fetchall()
    conn.close()
    
    return [app_commands.Choice(name=row[0], value=row[0]) for row in results]

#endregion

#region 공지사항 및 이벤트 가져오기

@tree.command(name="공지사항", description="최근 게시된 공지사항을 가져옵니다.")
async def 공지사항(interaction:discord.Interaction):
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

#endregion

# (on_message 이모지 확대 로직은 그대로 유지)
# Emoji enlargement logic inspired by/based on DEEB (MIT License)
# Source: https://github.com/KOZ39/DEEB
# Copyright (c) 2024 KOZ39
@client.event
async def on_message(message: discord.Message):
    if not message.guild or message.author.bot: return
    SINGLE_EMOJI_REGEX = re.compile(r"^ (?!<.*<) < (a)? : (.+?) : ([0-9]{15,21}) > $", re.VERBOSE)
    if (m := SINGLE_EMOJI_REGEX.match(message.content)):
        embed = discord.Embed(color = message.author.color if message.author.color != discord.Colour.default() else discord.Colour.greyple())
        embed.set_author(name=message.author.display_name, icon_url=message.author.display_avatar)
        emoji_id, extension = m.group(3), ".gif" if m.group(1) else ".png"
        embed.set_image(url=f"https://cdn.discordapp.com/emojis/{emoji_id}{extension}")
        try:
            await message.delete()
            await message.channel.send(embed=embed, reference=message.reference, mention_author=False)
        except: pass

client.run(os.getenv("DISCORD_TOKEN"))