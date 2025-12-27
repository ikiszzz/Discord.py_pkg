import os
import asyncio
import traceback

import aiohttp
import discord
from discord.ext import commands

from core.cmdhelp import cmdhelp
from utils.Tools import *
from utils.config import *


os.environ["JISHAKU_NO_DM_TRACEBACK"] = "False"
os.environ["JISHAKU_HIDE"] = "True"
os.environ["JISHAKU_NO_UNDERSCORE"] = "True"
os.environ["JISHAKU_FORCE_PAGINATOR"] = "True"

from dotenv import load_dotenv
load_dotenv()

TOKEN = os.getenv("TOKEN")
COMMAND_LOG_WEBHOOK = os.getenv("COMMAND_LOG_WEBHOOK")

client = cmdhelp()
tree = client.tree

@client.event
async def on_ready():
    await client.wait_until_ready()
    print("Python Package Activated!")
    print(f"Activated as: {client.user}")
    print(f"Protecting: {len(client.guilds)} guilds")
    print(f"Serving: {len(client.users)} users")
        
    try:
        all_commands = list(client.commands)
        slash_commands = len(client.tree.get_commands())
        print(f"Loaded Total {len(all_commands)} Prefix Commands and {slash_commands} Slash Commands")
        print("⚠️ Auto-sync disabled to avoid rate limits. Slash commands are cached by Discord.")
        print("""
           \033[94m                                                                                     
▄█████ ██  ██ ██ ██     ▄████▄   ████▄  ██████ ██  ██ ██████ ██     ▄████▄ █████▄ ██▄  ▄██ ██████ ███  ██ ██████ 
██     ██████ ██ ██     ██  ██   ██  ██ ██▄▄   ██▄▄██ ██▄▄   ██     ██  ██ ██▄▄█▀ ██ ▀▀ ██ ██▄▄   ██ ▀▄██   ██   
▀█████ ██  ██ ██ ██████ ▀████▀   ████▀  ██▄▄▄▄  ▀██▀  ██▄▄▄▄ ██████ ▀████▀ ██     ██    ██ ██▄▄▄▄ ██   ██   ██
           """)
    except Exception as e:
        print(e)

@client.event
async def on_command_completion(context: commands.Context) -> None:
    if context.author.id == 1067408442337263666:
        return

    full_command_name = context.command.qualified_name
    split = full_command_name.split("\n")
    executed_command = str(split[0])
    webhook_url = COMMAND_LOG_WEBHOOK
    if not webhook_url:
        return # Skip logging if webhook URL is not set
    
    async with aiohttp.ClientSession() as session:
        webhook = discord.Webhook.from_url(webhook_url, session=session)

        if context.guild is not None:
            try:
                embed = discord.Embed(color=0xf1d713)
                avatar_url = context.author.avatar.url if context.author.avatar else context.author.default_avatar.url
                embed.set_author(
                    name=f"Executed {executed_command} Command By : {context.author}",
                    icon_url=avatar_url
                )
                embed.set_thumbnail(url=avatar_url)
                embed.add_field(name=" Command Name :",
                                value=f"{executed_command}",
                                inline=False)
                embed.add_field(
                    name=" Command Executed By :",
                    value=f"{context.author} | ID: [{context.author.id}](https://discord.com/users/{context.author.id})",
                    inline=False)
                embed.add_field(
                    name=" Command Executed In :",
                    value=f"{context.guild.name} | ID: [{context.guild.id}](https://discord.com/guilds/{context.guild.id})",
                    inline=False)
                embed.add_field(
                    name=" Command Executed In Channel :",
                    value=f"{context.channel.name} | ID: [{context.channel.id}](https://discord.com/channels/{context.guild.id}/{context.channel.id})",
                    inline=False)

                embed.timestamp = discord.utils.utcnow()
                embed.set_footer(text="IKIS X CHILO DEVELOPMENT™ ❤️",
                                 icon_url=client.user.display_avatar.url)
                await webhook.send(embed=embed)
            except Exception as e:
                print(f'Command failed: {e}')
                traceback.print_exc()
        else:
            try:
                embed1 = discord.Embed(color=0xf1d713)
                avatar_url = context.author.avatar.url if context.author.avatar else context.author.default_avatar.url
                embed1.set_author(
                    name=f"Executed {executed_command} Command By : {context.author}",
                    icon_url=avatar_url
                )
                embed1.set_thumbnail(url=avatar_url)
                embed1.add_field(name=" Command Name :",
                                 value=f"{executed_command}",
                                 inline=False)
                embed1.add_field(
                    name=" Command Executed By :",
                    value=f"{context.author} | ID: [{context.author.id}](https://discord.com/users/{context.author.id})",
                    inline=False)
                embed1.set_footer(text=f"Powered by IKIS X CHILO DEVELOPMENT™",
                                  icon_url=client.user.display_avatar.url)
                await webhook.send(embed=embed1)
            except Exception as e:
                print(f'Command failed: {e}')
                traceback.print_exc()

async def main():
    async with client:
        os.system("clear")
        await client.load_extension("jishaku")
        await client.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
