import discord
from discord.ext import commands
import re

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild or message.author.bot: return
        
        # Emoji enlargement logic (DEEB 기반)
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

async def setup(bot):
    await bot.add_cog(Utility(bot))