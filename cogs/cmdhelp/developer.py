import discord
from discord.ext import commands

class _developer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    """Developer commands"""

    def help_custom(self):
              emoji = '👑'
              label = "Developer Commands"
              description = "Operated by this bot's developer only"
              return emoji, label, description

    @commands.group()
    async def __Developer__(self, ctx: commands.Context):
        """> svlist\n> pyreload\n> sync\n> syncslash"""