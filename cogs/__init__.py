from __future__ import annotations
from core import cmdhelp
from colorama import Fore, Style

#----------Commands---------#
from .commands.help import Help
from .commands.utility import Utility
from .commands.developer import Developer
from .commands.np import NoPrefix
from .commands.timeout import Mute
from .commands.kick import Kick
from .commands.warn import Warn

#____________ Events _____________
from .events.Errors import Errors
from .events.on_guild import Guild
from .events.auto import Autorole
from .events.mention import Mention
from .events.react import React

########-------CMD_HELP-------########
from .cmdhelp.developer import _developer
from .cmdhelp.utility import _utility
from .cmdhelp.moderation import _moderation

async def setup(bot: cmdhelp):
  cogs_to_load = [
        Help, Utility, Developer,
        Guild, Errors, Autorole,
        Mention, React, NoPrefix, Mute, Kick, Warn,
    ]

########-------CMD_COGS-------########
  await bot.add_cog(Developer(bot))
  await bot.add_cog(Help(bot))
  await bot.add_cog(Utility(bot))
  await bot.add_cog(NoPrefix(bot))
  await bot.add_cog(_utility(bot))
  await bot.add_cog(_moderation(bot))
  await bot.add_cog(_developer(bot))
  await bot.add_cog(Guild(bot))
  await bot.add_cog(Errors(bot))
  await bot.add_cog(Autorole(bot))
  await bot.add_cog(Mention(bot))
  await bot.add_cog(React(bot))
  await bot.add_cog(Mute(bot))
  await bot.add_cog(Kick(bot))
  await bot.add_cog(Warn(bot))

  for cog in cogs_to_load:
    print(Fore.YELLOW + Style.BRIGHT + f"Loaded cog: {cog.__name__}")
  print(Fore.CYAN + Style.BRIGHT + "All Pkg(py) Cogs loaded successfully.")
