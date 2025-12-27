from __future__ import annotations
from discord.ext import commands
from discord import *
import json
import asyncio
from utils import Paginator, DescriptionEmbedPaginator
from utils.Tools import *
from utils.config import OWNER_IDS
from core import Context
from utils.config import OWNER_IDS

def load_owner_ids():
    return OWNER_IDS

async def is_staff(user, staff_ids):
    return user.id in staff_ids

async def is_owner_or_staff(ctx):
    return await is_staff(ctx.author, ctx.cog.staff) or ctx.author.id in OWNER_IDS

class Developer(commands.Cog):

    def __init__(self, client):
        self.client = client
        self.staff = set()
        self.np_cache = []
        self.stop_tour = False
        self.bot_owner_ids = [1067408442337263666,]

# ============================================================================
# //////////////////⬇️YOUR COMMAND CODES STARTS FROM HERE⬇️//////////////////
# ============================================================================

    @commands.command(name="svlist")
    @commands.is_owner()
    async def _slist(self, ctx):
        servers = sorted(self.client.guilds, key=lambda g: g.member_count, reverse=True)
        entries = [
            f"`#{i}` | [{g.name}](https://discord.com/guilds/{g.id}) - {g.member_count}"
            for i, g in enumerate(servers, start=1)
        ]
        paginator = Paginator(source=DescriptionEmbedPaginator(
            entries=entries,
            description="",
            title=f"Guild List of Pkg(py) [{len(self.client.guilds)}]",
            color=0xf1d713,
            per_page=10),
            ctx=ctx)
        await paginator.paginate()

    @commands.command(name="pyreload", help="Restarts the client.")
    @commands.is_owner()
    async def _restart(self, ctx: Context):
        await ctx.reply("Restarting Pkg(py)...")
        restart_program()

    @commands.command(name="sync", help="Syncs all database.")
    @commands.is_owner()
    async def _sync(self, ctx):
        await ctx.reply("Syncing...", mention_author=False)
        with open('events.json', 'r') as f:
            data = json.load(f)
        for guild in self.client.guilds:
            if str(guild.id) not in data['guild']:
                data['guilds'][str(guild.id)] = 'on'
                with open('events.json', 'w') as f:
                    json.dump(data, f, indent=4)
            else:
                pass
        with open('config.json', 'r') as f:
            data = json.load(f)
        for op in data["guilds"]:
            g = self.client.get_guild(int(op))
            if not g:
                data["guilds"].pop(str(op))
                with open('config.json', 'w') as f:
                    json.dump(data, f, indent=4)

    @commands.command(name="syncslash", help="Syncs slash commands")
    @commands.is_owner()
    async def _syncslash(self, ctx):
        msg = await ctx.reply("⏳ Syncing slash commands... (may take up to 6 minutes if rate limited)", mention_author=False)
        try:
            synced = await asyncio.wait_for(self.client.tree.sync(), timeout=400.0)  # 400 seconds = ~6.5 minutes
            await msg.edit(content=f"✅ Successfully synced {len(synced)} slash commands!")
        except asyncio.TimeoutError:
            await msg.edit(content="❌ Sync timed out! You're likely rate limited. Check console and wait before trying again.")
        except Exception as e:
            await msg.edit(content=f"❌ Error during sync: {e}")

# ============================================================================
# //////////////////⬇️ADD OTHER COMMAND CODES FROM HERE⬇️////////////////////
# ============================================================================