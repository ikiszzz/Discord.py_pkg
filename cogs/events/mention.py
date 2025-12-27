from utils import getConfig  
import discord
from discord.ext import commands
from utils.Tools import get_ignore_data
import aiosqlite

class Mention(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.color = 0xf1d713
        self.bot_name = "Pkg(py)"

    async def is_blacklisted(self, message):
        async with aiosqlite.connect("db/block.db") as db:
            cursor = await db.execute("SELECT 1 FROM guild_blacklist WHERE guild_id = ?", (message.guild.id,))
            if await cursor.fetchone():
                return True
                
            cursor = await db.execute("SELECT 1 FROM user_blacklist WHERE user_id = ?", (message.author.id,))
            if await cursor.fetchone():
                return True

        return False

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return

        if await self.is_blacklisted(message):
            return

        ignore_data = await get_ignore_data(message.guild.id)
        if str(message.author.id) in ignore_data["user"] or str(message.channel.id) in ignore_data["channel"]:
            return

        if message.reference and message.reference.resolved:
            if isinstance(message.reference.resolved, discord.Message):
                if message.reference.resolved.author.id == self.bot.user.id:
                    return

        guild_id = message.guild.id
        data = await getConfig(guild_id) 
        prefix = data["prefix"]

        if self.bot.user in message.mentions:
            if len(message.content.strip().split()) == 1:
                embed = discord.Embed(
                    title=f"{message.guild.name}",
                    color=self.color,
                    description=f"Hello {message.author.mention},\nIm a Python based all-in-one package for building Discord bots, designed to help users create bots without needing to code the foundational components of a bot project. I have Hybrid command handler by which you can make your commands in both slash & prefix easily. All cog & core files are well arranged. Im using Aiosqlite for database system. By using my package, making all in one bot is away more easy now.\n\nDevelopment version: `v1.0.1`\nPkg Prefix `{prefix}`\n\nType `{prefix}help` for more info."
                )
                embed.set_thumbnail(url=self.bot.user.avatar.url)
                embed.set_footer(text="Powered by IKIS X CHILO DEVELOPMENT™", icon_url=self.bot.user.avatar.url)

                buttons = [
                    discord.ui.Button(label="Invite", style=discord.ButtonStyle.link, url= f"https://discord.com/oauth2/authorize?client_id={self.bot.user.id}"),
                    discord.ui.Button(label="Support", style=discord.ButtonStyle.link, url="https://discord.gg/cu9KDqRgUh"),
                ]

                view = discord.ui.View()
                for button in buttons:
                    view.add_item(button)

                await message.channel.send(embed=embed, view=view)
