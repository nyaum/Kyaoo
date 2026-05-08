import discord
from discord import app_commands, ButtonStyle
from discord.ext import commands
from discord.ui import Button, View
from datetime import datetime
import random

# 아르카나 선택 뷰 (기존 코드 유지)
class Select_Arcana(discord.ui.View):
    def __init__(self, message_id):
        # timeout=None으로 설정하면 타임아웃이 발생하지 않음
        super().__init__(timeout=None) 
        self.message_id = message_id

    # --- 타임아웃 발생 시 실행되는 코드 ---
    async def on_timeout(self, interaction:discord.Interaction):
        try:
            # 타임아웃 시 드랍다운을 지우고 메시지를 수정함
            # edit_original_response는 인터랙션이 일어난 원래 메시지를 수정합니다.
            await self.interaction.response.edit_message(
                content="⌛ 시간이 초과되어 선택창이 닫혔습니다. 다시 시도해 주세요.",
                view=None # 드랍다운 제거
            )
        except Exception as e:
            # 이미 메시지가 지워졌거나 수정할 수 없는 상태일 때 예외 처리
            print(f"타임아웃 메시지 수정 실패: {e}")

    @discord.ui.select(
        placeholder="함께할 아르카나를 선택하세요",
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

class Party(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="파티", description="마비노기 파티 모집 공고를 생성합니다.")
    @app_commands.describe(
        어디="어디로 가나요?",
        언제="언제 출발하나요?",
        할말="하고 싶은 말을 입력하세요.",
        전체멘션="모든 사람(@everyone)에게 알림을 보낼까요?"
    )
    @app_commands.choices(전체멘션=[
        app_commands.Choice(name="네", value="yes"),
        app_commands.Choice(name="아니요", value="no")
    ])
    async def 파티생성(self, interaction: discord.Interaction, 어디:str, 언제:str, 할말:str, 전체멘션: str = "no"):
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
        
        # 멘션 여부에 따른 텍스트 설정  
        content = "@everyone" if 전체멘션 == "yes" else None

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

        await interaction.response.send_message(content=content, embed=embed, view=view)

async def setup(bot):
    await bot.add_cog(Party(bot))