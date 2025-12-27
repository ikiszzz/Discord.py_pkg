import discord
from discord.ext import commands
from discord import app_commands, Interaction
from difflib import get_close_matches
from core.cmdhelp import cmdhelp
from core.Cog import Cog
from utils.Tools import getConfig
from utils import help as vhelp
from utils import Paginator, FieldPagePaginator
from utils.Tools import *

color = 0xf1d713
client = cmdhelp()

class HelpCommand(commands.HelpCommand):

  async def send_ignore_message(self, ctx, ignore_type: str):

    if ignore_type == "channel":
      await ctx.reply(f"This channel is ignored.", mention_author=False)
    elif ignore_type == "command":
      await ctx.reply(f"{ctx.author.mention} This Command, Channel, or You have been ignored here.", delete_after=6)
    elif ignore_type == "user":
      await ctx.reply(f"You are ignored.", mention_author=False)

  async def on_help_command_error(self, ctx, error):
    errors = [
      commands.CommandOnCooldown, commands.CommandNotFound,
      discord.HTTPException, commands.CommandInvokeError
    ]
    if not type(error) in errors:
      await self.context.reply(f"Unknown Error Occurred\n{error.original}",
                               mention_author=False)
    else:
      if type(error) == commands.CommandOnCooldown:
        return

    return await super().on_help_command_error(ctx, error)

  async def command_not_found(self, string: str) -> None:
    ctx = self.context
    check_ignore = await ignore_check().predicate(ctx)
    check_blacklist = await blacklist_check().predicate(ctx)

    if not check_blacklist:
        return

    if not check_ignore:
        await self.send_ignore_message(ctx, "command")
        return

    cmds = (str(cmd) for cmd in self.context.bot.walk_commands())
    matches = get_close_matches(string, cmds)

    embed = discord.Embed(
        title="",
        description=f"Command not found with the name `{string}`.",
        color=discord.Color.red()
    )
    
    embed.set_author(name="Command Not Found", icon_url=self.context.bot.user.avatar.url)
    embed.set_footer(text=f"Requested By {ctx.author}",
                       icon_url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
    if matches:
        match_list = "\n".join([f"{index}. `{match}`" for index, match in enumerate(matches, start=1)])
        embed.add_field(name="Did you mean:", value=match_list, inline=True)

    await ctx.reply(embed=embed)

  async def send_bot_help(self, mapping):
    ctx = self.context
    check_ignore = await ignore_check().predicate(ctx)
    check_blacklist = await blacklist_check().predicate(ctx)

    if not check_blacklist:
      return

    if not check_ignore:
      await self.send_ignore_message(ctx, "command")
      return

    data = await getConfig(self.context.guild.id)
    prefix = data["prefix"]
    filtered = await self.filter_commands(self.context.bot.walk_commands(), sort=True)

    embed = discord.Embed(
        description=(
          f"**Prefix:** `{prefix}`\n"
          f"**Commands:** `{len(set(self.context.bot.walk_commands()))}`\n"),
        color=0xf1d713)

    embed.add_field(
        name="__**⬇️Your Command list here⬇️**__",
        value=(
            "\n- Command 1\n- Command 2\n- Command 3\n- Command 4\n- Command 5\netc..."
        ),
        inline=True
    )

    embed.set_footer(
      text=f"Requested By {self.context.author}",
    )
    
    # Use HomeView instead of the full View - only show Commands and Invite buttons initially
    bot_invite_url = f"https://discord.com/api/oauth2/authorize?client_id={self.context.bot.user.id}&permissions=8&scope=bot"
    view = vhelp.HomeView(ctx=self.context, mapping=mapping, homeembed=embed, bot_invite_url=bot_invite_url)
    await ctx.reply(embed=embed, view=view)

  async def send_command_help(self, command):
    ctx = self.context
    check_ignore = await ignore_check().predicate(ctx)
    check_blacklist = await blacklist_check().predicate(ctx)

    if not check_blacklist:
      return

    if not check_ignore:
      await self.send_ignore_message(ctx, "command")
      return

    chilo = f">>> {command.help}" if command.help else '>>> No Help Provided...'
    embed = discord.Embed(
        description=f"""```xml
<[] = optional | <> = required\nDon't type these while using Commands>```\n{chilo}""",
        color=color)
    alias = ' | '.join(command.aliases)

    embed.add_field(name="**Aliases**",
                      value=f"{alias}" if command.aliases else "No Aliases",
                      inline=False)
    embed.add_field(name="**Usage**",
                      value=f"`{self.context.prefix}{command.signature}`\n")
    embed.set_author(name=f"{command.qualified_name.title()} Command",
                       icon_url=self.context.bot.user.display_avatar.url)
    await self.context.reply(embed=embed, mention_author=False)

  def get_command_signature(self, command: commands.Command) -> str:
    parent = command.full_parent_name
    if len(command.aliases) > 0:
      aliases = ' | '.join(command.aliases)
      fmt = f'[{command.name} | {aliases}]'
      if parent:
        fmt = f'{parent}'
      alias = f'[{command.name} | {aliases}]'
    else:
      alias = command.name if not parent else f'{parent} {command.name}'
    return f'{alias} {command.signature}'

  def common_command_formatting(self, embed_like, command):
    embed_like.title = self.get_command_signature(command)
    if command.description:
      embed_like.description = f'{command.description}\n\n{command.help}'
    else:
      embed_like.description = command.help or 'No help found...'

  async def send_group_help(self, group):
    ctx = self.context
    check_ignore = await ignore_check().predicate(ctx)
    check_blacklist = await blacklist_check().predicate(ctx)

    if not check_blacklist:
      return

    if not check_ignore:
      await self.send_ignore_message(ctx, "command")
      return

    entries = [
        (
            f" `{self.context.prefix}{cmd.qualified_name}`\n",
            f"{cmd.short_doc if cmd.short_doc else ''}\n\u200b"
        )
        for cmd in group.commands
      ]

    count = len(group.commands)

    paginator = Paginator(source=FieldPagePaginator(
      entries=entries,
      title=f"{group.qualified_name.title()} [{count}]",
      description="< > Duty | [ ] Optional\n",
      color=color,
      per_page=4),
                          ctx=self.context)
    await paginator.paginate()

  async def send_cog_help(self, cog):
    ctx = self.context
    check_ignore = await ignore_check().predicate(ctx)
    check_blacklist = await blacklist_check().predicate(ctx)

    if not check_blacklist:
      return

    if not check_ignore:
      await self.send_ignore_message(ctx, "command")
      return

    entries = [(
      f" `{self.context.prefix}{cmd.qualified_name}`",
      f"{cmd.short_doc if cmd.short_doc else ''}"
      f"\n\u200b",
    ) for cmd in cog.get_commands()]
    paginator = Paginator(source=FieldPagePaginator(
      entries=entries,
      title=f"{cog.qualified_name.title()} ({len(cog.get_commands())})",
      description="< > Duty | [ ] Optional\n\n",
      color=color,
      per_page=4),
                          ctx=self.context)
    await paginator.paginate()


class Help(Cog, name="help"):

  def __init__(self, client: cmdhelp):
    self.bot = client  # Simply set self.bot here
    self._original_help_command = client.help_command
    attributes = {
      'name': "help",
      'aliases': ['h'],
      'cooldown': commands.CooldownMapping.from_cooldown(1, 5, commands.BucketType.user),
      'help': 'Shows help about bot, a command, or a category'
    }
    client.help_command = HelpCommand(command_attrs=attributes)
    client.help_command.cog = self

  async def cog_unload(self):
    self.help_command = self._original_help_command

  @app_commands.command(name="help", description="Shows help about the bot and its commands")
  async def help_slash(self, interaction: Interaction):
    """Slash command version of help"""
    try:
      # Get bot data
      data = await getConfig(interaction.guild.id)
      prefix = data["prefix"]
      
      # Create the main embed
      embed = discord.Embed(
          description=(
            f"**Prefix:** `{prefix}`\n"
            f"**Commands:** `{len(set(self.bot.walk_commands()))}`\n"),
          color=0xf1d713)

      embed.add_field(
          name="__**⬇️Your Command list here⬇️**__",
          value=(
              "\n- Command 1\n- Command 2\n- Command 3\n- Command 4\n- Command 5\netc..."
          ),
          inline=True
      )

      embed.set_footer(text=f"Requested By {interaction.user}")
      
      # Create mapping for the view
      mapping = {}
      for cog in self.bot.cogs.values():
        if cog.get_commands():
          mapping[cog] = cog.get_commands()
      
      # Create context-like object for the view
      class FakeContext:
        def __init__(self, interaction):
          self.author = interaction.user
          self.bot = interaction.client
          self.guild = interaction.guild
          self.channel = interaction.channel
      
      fake_ctx = FakeContext(interaction)
      
      bot_invite_url = f"https://discord.com/api/oauth2/authorize?client_id={self.bot.user.id}&permissions=8&scope=bot"
      view = vhelp.HomeView(ctx=fake_ctx, mapping=mapping, homeembed=embed, bot_invite_url=bot_invite_url)
      
      await interaction.response.send_message(embed=embed, view=view)
      
    except Exception as e:
      print(f"Error in help slash command: {e}")
      import traceback
      traceback.print_exc()
      
      error_embed = discord.Embed(
        title="❌ Error",
        description="An error occurred while loading the help menu.",
        color=discord.Color.red()
      )
      
      if interaction.response.is_done():
        await interaction.followup.send(embed=error_embed, ephemeral=True)
      else:
        await interaction.response.send_message(embed=error_embed, ephemeral=True)

async def setup(bot):
  await bot.add_cog(Help(bot))
  