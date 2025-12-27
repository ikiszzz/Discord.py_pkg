from __future__ import annotations
from discord.ext import commands
import discord
import typing
from typing import List
import aiosqlite
from utils.config import OWNER_IDS
from utils import getConfig
from .Context import Context
from discord.ext import commands
from colorama import Fore, Style, init

init(autoreset=True)

extensions: List[str] = [
    "cogs"
]

class cmdhelp(commands.AutoShardedBot):

    def __init__(self, *arg, **kwargs):
        intents = discord.Intents.all()
        intents.presences = True
        intents.members = True
        super().__init__(command_prefix=self.get_prefix,
                         case_insensitive=True,
                         intents=intents,
                         status=discord.Status.online,
                         strip_after_prefix=True,
                         owner_ids=OWNER_IDS,
                         allowed_mentions=discord.AllowedMentions(
                             everyone=False, replied_user=False, roles=False),
                         sync_commands_debug=True,
                         sync_commands=True,
                         shard_count=2)

    async def setup_hook(self):
        # Initialize all databases
        await self.setup_databases()
        
        # Load extensions
        await self.load_extensions() 

    async def setup_databases(self):
        """Initialize all required databases"""
        # Setup prefix database
        async with aiosqlite.connect('db/prefix.db') as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS prefixes (
                    guild_id INTEGER PRIMARY KEY,
                    prefix TEXT NOT NULL
                )
            ''')
            await db.commit()
        
        # Setup np database
        async with aiosqlite.connect('db/np.db') as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS np (
                    id INTEGER PRIMARY KEY,
                    expiry_time TEXT NULL
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS autonp (
                    guild_id INTEGER PRIMARY KEY
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS staff (
                    id INTEGER PRIMARY KEY
                )
            ''')
            await db.commit()
        
        # Setup ignore database
        async with aiosqlite.connect('db/ignore.db') as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS ignored_channels (
                    guild_id INTEGER,
                    channel_id INTEGER,
                    PRIMARY KEY (guild_id, channel_id)
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS ignored_users (
                    guild_id INTEGER,
                    user_id INTEGER,
                    PRIMARY KEY (guild_id, user_id)
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS ignored_commands (
                    guild_id INTEGER,
                    command_name TEXT,
                    PRIMARY KEY (guild_id, command_name)
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS bypassed_users (
                    guild_id INTEGER,
                    user_id INTEGER,
                    PRIMARY KEY (guild_id, user_id)
                )
            ''')
            await db.commit()
        
        # Setup block database
        async with aiosqlite.connect('db/block.db') as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS user_blacklist (
                    user_id TEXT PRIMARY KEY
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS guild_blacklist (
                    guild_id TEXT PRIMARY KEY
                )
            ''')
            await db.commit()
        
        # Setup topcheck database
        async with aiosqlite.connect('db/topcheck.db') as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS topcheck (
                    guild_id INTEGER PRIMARY KEY,
                    enabled INTEGER DEFAULT 0
                )
            ''')
            await db.commit()
        
        print(Fore.GREEN + Style.BRIGHT + "All databases loaded successfully!")

    async def load_extensions(self):
        """Load all extensions from the extensions list"""
        for extension in extensions:
            try:
                await self.load_extension(extension) 
                print(Fore.CYAN + Style.BRIGHT + f"Loaded extension: {extension}")
            except Exception as e:
                print(
                    f"{Fore.RED}{Style.BRIGHT}Failed to load extension {extension}. {e}"
                )
        print(Fore.YELLOW + Style.BRIGHT + "-" * 20)

    async def on_connect(self):
        await self.change_presence(status=discord.Status.idle,
                                   activity=discord.Activity(
                                       type=discord.ActivityType.listening,
                                       name='p!help'))

    async def on_ready(self):
        """Called when bot is ready"""
        print(Fore.GREEN + Style.BRIGHT + f"Im ready! Activated as {self.user}")
        print(Fore.YELLOW + f"Im in {len(self.guilds)} guilds")

    async def on_message(self, message):
        """Process messages and commands"""
        # Ignore bot messages
        if message.author.bot:
            return
        
        # Debug print (you can remove this after testing)
        if message.content.startswith('p!') or message.content.startswith('!'):
            try:
                data = await getConfig(message.guild.id) if message.guild else {"prefix": "p!"}
                print(f"[DEBUG] Message: '{message.content}' | Expected Prefix: {data['prefix']} | Guild: {message.guild.name if message.guild else 'DM'}")
            except Exception as e:
                print(f"[DEBUG] Error: {e}")
        
        # Process commands
        await self.process_commands(message)

    async def on_command(self, ctx):
        """Called when a command is successfully invoked"""
        print(f"[COMMAND] {ctx.command.name} used by {ctx.author} in {ctx.guild.name if ctx.guild else 'DMs'}")

    async def on_command_error(self, ctx, error):
        """Handle command errors"""
        if isinstance(error, commands.CommandNotFound):
            pass  # Ignore command not found errors
        elif isinstance(error, commands.CheckFailure):
            pass  # Checks failed (blacklist, ignore, etc)
        else:
            print(f"[ERROR] Command error in {ctx.command}: {type(error).__name__}: {error}")

    async def send_raw(self, channel_id: int, content: str,
                       **kwargs) -> typing.Optional[discord.Message]:
        await self.http.send_message(channel_id, content, **kwargs)

    async def invoke_help_command(self, ctx: Context) -> None:
        """Invoke the help command or default help command if help extensions is not loaded."""
        return await ctx.send_help(ctx.command)

    async def fetch_message_by_channel(
            self, channel: discord.TextChannel,
            messageID: int) -> typing.Optional[discord.Message]:
        async for msg in channel.history(
                limit=1,
                before=discord.Object(messageID + 1),
                after=discord.Object(messageID - 1),
        ):
            return msg

    async def get_prefix(self, message: discord.Message):
        if message.guild:
            guild_id = message.guild.id
            # Get the guild prefix first
            data = await getConfig(guild_id)
            prefix = data["prefix"]
            
            # Check if user has no-prefix privilege
            async with aiosqlite.connect('db/np.db') as db:
                async with db.execute("SELECT id FROM np WHERE id = ?", (message.author.id,)) as cursor:
                    row = await cursor.fetchone()
                    
                    if row:
                        # NP user - can use commands with OR without prefix
                        return commands.when_mentioned_or(prefix, '')(self, message)
                    else:
                        # Non-NP user - must use prefix
                        return commands.when_mentioned_or(prefix)(self, message)
        else:
            # DM handling
            async with aiosqlite.connect('db/np.db') as db:
                async with db.execute("SELECT id FROM np WHERE id = ?", (message.author.id,)) as cursor:
                    row = await cursor.fetchone()
                    
                    if row:
                        # NP user (DMs) - can use commands with OR without prefix
                        return commands.when_mentioned_or('p!', '')(self, message)
                    else:
                        # Non-NP user (DMs) - must use prefix
                        return commands.when_mentioned_or('p!')(self, message)


    async def on_message_edit(self, before, after):
        ctx: Context = await self.get_context(after, cls=Context)
        if before.content != after.content:
            if after.guild is None or after.author.bot:
                return
            if ctx.command is None:
                return
            if type(ctx.channel) == "public_thread":
                return
            await self.invoke(ctx)
        else:
            return




def setup_bot():
    intents = discord.Intents.all()
    bot = cmdhelp(intents=intents)
    return bot