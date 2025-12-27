import discord
from discord.ext import commands
import aiohttp
from utils.Tools import *
import discord
from discord.ext import commands
from discord.ui import Button, View
from typing import *
import psutil
import time
import platform
import datetime
from discord import Embed
from utils.config import OWNER_IDS

class Utility(commands.Cog):

  def __init__(self, bot, *args, **kwargs):
    self.bot = bot
    self.aiohttp = aiohttp.ClientSession()
    self._URL_REGEX = r'(?P<url><[^: >]+:\/[^ >]+>|(?:https?|steam):\/\/[^\s<]+[^<.,:;\"\'\]\s])'
    self.color = 0xf1d713
    
    # Track bot start time for uptime
    self.start_time = time.time()

  def format_uptime(self, seconds):
    """Format uptime in a more compact way"""
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    
    if days > 0:
      return f"{days}d {hours}h {minutes}m"
    elif hours > 0:
      return f"{hours}h {minutes}m"
    else:
      return f"{minutes}m"

# ============================================================================
# //////////////////⬇️YOUR COMMAND CODES STARTS FROM HERE⬇️//////////////////
# ============================================================================

  @commands.hybrid_command(
      name="prefix",
      aliases=["setprefix", "prefixset"],
      help="Allows you to change the prefix of the bot for this server"
  )
  @blacklist_check()
  @ignore_check()
  @commands.has_permissions(administrator=True)
  @commands.cooldown(1, 10, commands.BucketType.user)
  @commands.max_concurrency(1, per=commands.BucketType.default, wait=False)
  @commands.guild_only()
  async def _prefix(self, ctx: commands.Context, prefix: str = None):
      # Check if prefix is provided
      if not prefix:
          # Show current prefix
          data = await getConfig(ctx.guild.id)
          current_prefix = data["prefix"]
          embed = discord.Embed(
              title="Current Prefix",
              description=f"The current prefix for **{ctx.guild.name}** is: `{current_prefix}`\n\nTo change it, use: `{current_prefix}prefix <new_prefix>`",
              color=self.color
          )
          await ctx.reply(embed=embed)
          return
      
      # Validate prefix length
      if len(prefix) > 5:
          await ctx.reply(embed=discord.Embed(
              title="❌ Error",
              description="Prefix cannot be longer than 5 characters.",
              color=self.color
          ))
          return
      
      # Check permissions - user must be owner OR have admin permissions
      if ctx.author == ctx.guild.owner or ctx.author.guild_permissions.administrator:
          data = await getConfig(ctx.guild.id)
          data["prefix"] = str(prefix)
          await updateConfig(ctx.guild.id, data)
          
          embed1 = discord.Embed(
              title="✅ Success",
              description=f"Changed Prefix For this guild to `{prefix}`\n\nNew Prefix for **{ctx.guild.name}** is: `{prefix}`\nUse `{prefix}help` For More.",
              color=self.color
          )
          await ctx.reply(embed=embed1)
      else:
          denied = discord.Embed(
              title="🚨 Access Denied",
              description="You need Administrator permissions to change the prefix.",
              color=0xf1d713
          )
          denied.set_footer(
              text=f"“{ctx.command.qualified_name}” Command executed by {ctx.author}",
              icon_url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url
          )
          await ctx.send(embed=denied, mention_author=False)

  @commands.hybrid_command(name="invite",
                    aliases=['invite-bot', 'inv'],
                    description="Get Support & Bot invite link!")
  @blacklist_check()
  @ignore_check()
  @commands.cooldown(1, 3, commands.BucketType.user)
  async def invite(self, ctx: commands.Context):
    embed = discord.Embed(title="Pkg(py) Invite & Support!",
      description=
      f"> ➕ **[Pkg(py) - Invite app](https://discord.com/api/oauth2/authorize?client_id={self.bot.user.id})**\n> ➕ **[Pkg(py) - Support](https://discord.gg/cu9KDqRgUh)**",
      color=0xf1d713)

    embed.set_footer(text=f"Requested by {ctx.author.name}",
                     icon_url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
    
    # Generate the invite URL dynamically using your bot's client ID
    invite_url = f'https://discord.com/api/oauth2/authorize?client_id={self.bot.user.id}'

    invite = Button(
      label='Invite',
      style=discord.ButtonStyle.link,
      url=invite_url
    )
    support = Button(label='Support',
                    style=discord.ButtonStyle.link,
                    url=f'https://discord.gg/cu9KDqRgUh')
    view = View()
    view.add_item(invite)
    view.add_item(support)
    
    await ctx.send(embed=embed, view=view)

  @commands.hybrid_command(name="ping", aliases=['latency'], help="Checks the bot latency.", with_app_command=True)
  @ignore_check()
  @blacklist_check()
  @commands.cooldown(1, 2, commands.BucketType.user)
  async def ping(self, ctx):
    # Initial message
    msg = await ctx.reply("🏓 Ping...")

    # Calculate various latencies
    websocket_latency = round(self.bot.latency * 1000, 2)
    await msg.edit(content="🏓 pong...")

    # Bot uptime (use self.start_time from the cog)
    uptime_seconds = int(round(time.time() - self.start_time))
    uptime_timedelta = datetime.timedelta(seconds=uptime_seconds)
    uptime_string = f"{uptime_timedelta.days} days, {uptime_timedelta.seconds // 3600} hours, {(uptime_timedelta.seconds // 60) % 60} minutes, {uptime_timedelta.seconds % 60} seconds"
    
    # Current time
    current_time = datetime.datetime.now().strftime("%m/%d/%Y, %I:%M:%S %p")

    # Create embed
    embed = discord.Embed(
        title="🏓 Ping Information",
        color=0xf1d713,
        timestamp=discord.utils.utcnow()
    )

    # Websocket Latency
    embed.add_field(
        name="Websocket Latency",
        value=f"📶 {websocket_latency} ms",
        inline=False
    )

    # Bot Uptime
    embed.add_field(
        name="⏰ Bot Uptime",
        value=f"{uptime_string}",
        inline=False
    )

    # Footer with current time
    embed.set_footer(
        text=f"Pinged At: {current_time} - Today at {datetime.datetime.now().strftime('%H:%M')}",
        icon_url=self.bot.user.display_avatar.url
    )

    await msg.edit(content=None, embed=embed)

  @commands.hybrid_command(name="botinfo", aliases=["bi"], help="Shows the bot's information.")
  @blacklist_check()
  @ignore_check()
  @commands.cooldown(1, 7, commands.BucketType.user)
  async def botinfo(self, ctx):
    processing_message = await ctx.send("🔃 Loading bot info...")
    
    # Gather all stats
    guild_count = len(self.bot.guilds)
    user_count = sum(g.member_count for g in self.bot.guilds if g.member_count is not None)
    bot_count = sum(sum(1 for m in g.members if m.bot) for g in self.bot.guilds)
    human_count = user_count - bot_count
    
    text_channels = len([c for c in self.bot.get_all_channels() if isinstance(c, discord.TextChannel)])
    voice_channels = len([c for c in self.bot.get_all_channels() if isinstance(c, discord.VoiceChannel)])
    stage_channels = len([c for c in self.bot.get_all_channels() if isinstance(c, discord.StageChannel)])
    
    commands_count = len(set(self.bot.walk_commands()))
    slash_commands = len([cmd for cmd in self.bot.tree.get_commands()])
    
    uptime_seconds = int(round(time.time() - self.start_time))
    uptime_formatted = self.format_uptime(uptime_seconds)
    
    # Calculate last boot time in "X hr:XX min ago" format
    uptime_hours = uptime_seconds // 3600
    uptime_minutes = (uptime_seconds % 3600) // 60
    last_boot_str = f"{uptime_hours} hr:{uptime_minutes:02d} min ago"
    
    # Get owner information
    owner_id = OWNER_IDS[0] if OWNER_IDS else None
    owner = None
    if owner_id:
      try:
        owner = await self.bot.fetch_user(owner_id)
      except:
        owner = None
    
    owner_name = owner.name if owner else "Unknown"
    
    # Get system info
    memory_info = psutil.virtual_memory()
    cpu_info = psutil.cpu_freq()
    
    # Create one comprehensive embed
    embed = Embed(
      title=f"Info For {self.bot.user.name} | Base Pkg",
      color=0xf1d713
    )
    
    # Set bot avatar as thumbnail
    embed.set_thumbnail(url=self.bot.user.display_avatar.url)
    
    # Bot Stats Section
    embed.add_field(
      name="**Last Boot**",
      value=f"{last_boot_str}",
      inline=True
    )
    embed.add_field(
      name="**Developer**",
      value=f"{owner_name}",
      inline=True
    )
    embed.add_field(
      name="**Server Count**",
      value=f"{guild_count}",
      inline=True
    )
    
    embed.add_field(
      name="**Text Channels**",
      value=f"{text_channels:,}",
      inline=True
    )
    embed.add_field(
      name="**Voice Channels**",
      value=f"{voice_channels}",
      inline=True
    )
    embed.add_field(
      name="**Stage Channels**",
      value=f"{stage_channels}",
      inline=True
    )
    
    embed.add_field(
      name="**Member Count**",
      value=f"{user_count:,}",
      inline=True
    )
    embed.add_field(
      name="**Human Count**",
      value=f"{human_count:,}",
      inline=True
    )
    embed.add_field(
      name="**Bot Count**",
      value=f"{bot_count:,}",
      inline=True
    )
    
    embed.add_field(
      name="**Total Commands**",
      value=f"{commands_count}",
      inline=True
    )
    embed.add_field(
      name="**Slash Commands**",
      value=f"{slash_commands}",
      inline=True
    )
    embed.add_field(
      name="**Uptime**",
      value=f"{uptime_formatted}",
      inline=True
    )
    
    # System Info Section
    embed.add_field(
      name="**Platform**",
      value=f"{platform.system()} {platform.release()}",
      inline=True
    )
    embed.add_field(
      name="**Python Version**",
      value=f"{platform.python_version()}",
      inline=True
    )
    embed.add_field(
      name="**Discord.py**",
      value=f"{discord.__version__}",
      inline=True
    )
    
    embed.add_field(
      name="**CPU Usage**",
      value=f"{psutil.cpu_percent():.1f}%",
      inline=True
    )
    embed.add_field(
      name="**Memory Usage**",
      value=f"{memory_info.percent:.1f}%",
      inline=True
    )
    embed.add_field(
      name="**CPU Cores**",
      value=f"{psutil.cpu_count()}",
      inline=True
    )
    
    embed.add_field(
      name="**Total Memory**",
      value=f"{memory_info.total // (1024**3):.1f} GB",
      inline=True
    )
    embed.add_field(
      name="**Available Memory**",
      value=f"{memory_info.available // (1024**3):.1f} GB",
      inline=True
    )
    embed.add_field(
      name="**CPU Speed**",
      value=f"{cpu_info.current:.0f} MHz" if cpu_info else "N/A",
      inline=True
    )
    
    # Send the message without any buttons
    await ctx.reply(embed=embed, mention_author=False)
    await processing_message.delete()

  @commands.hybrid_command(name="test")
  async def test_command(self, ctx):
      """Test if bot is responding"""
      data = await getConfig(ctx.guild.id)
      current_prefix = data["prefix"]
      
      embed = discord.Embed(
          title="✅ Bot is Working!",
          description=f"Bot is responding correctly!\n\n**Current Prefix:** `{current_prefix}`\n**Guild:** {ctx.guild.name}\n**Author:** {ctx.author.mention}",
          color=0x00ff00
      )
      await ctx.reply(embed=embed)

# ============================================================================
# //////////////////⬇️ADD OTHER COMMAND CODES FROM HERE⬇️////////////////////
# ============================================================================

async def setup(bot):
  await bot.add_cog(Utility(bot))