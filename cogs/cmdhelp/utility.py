import discord
from discord.ext import commands


class _utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    """General commands"""

    def help_custom(self):
              emoji = '⚙️'
              label = "Utility Commands"
              description = "Show you Commands of Utility"
              return emoji, label, description

    @commands.group()
    async def __Utility__(self, ctx: commands.Context):
        """> prefix\n> np\n> invite\n> ping\n> botinfo\n> test"""