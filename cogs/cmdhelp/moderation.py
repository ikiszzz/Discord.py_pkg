import discord
from discord.ext import commands


class _moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    """Moderation commands"""
  
    def help_custom(self):
           emoji = '🛠️'
           label = "Moderation Commands"
           description = "Show you Commands of Moderation"
           return emoji, label, description

    @commands.group()
    async def __Moderation__(self, ctx: commands.Context):
        """> kick\n> mute\n> warn"""