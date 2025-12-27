<p align="center">
  <img src="https://github.com/ikiszzz/CHILO-DEVELOPMENT/blob/main/img/Discordpy.png?raw=true"/>
</p>
<div align="center">

# Discord py Pkg
### A base package to code discord bots in python



<p align="center">
  
  [![Discord.py](https://img.shields.io/badge/Discord.py-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://github.com/Rapptz/discord.py)
  [![AIOSQLite](https://img.shields.io/badge/AIOSQLite-003B57.svg?style=for-the-badge&logo=SQLite&logoColor=white)](https://github.com/omnilib/aiosqlite)
</p>

<p align="center">
  
  [![License](https://img.shields.io/badge/license-CHILO_DEVELOPMENT-blue.svg)](LICENSE)
  [![Version](https://img.shields.io/badge/version-1.0.1-yellow.svg)]()
  [![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)]()
</p>

<p align="center">
  
  <img src="https://img.shields.io/github/stars/ikiszzz/Discord.py_pkg?style=for-the-badge" alt="Stars"/>
  <img src="https://img.shields.io/github/forks/ikiszzz/Discord.py_pkg?style=for-the-badge" alt="Forks"/>
  <img src="https://img.shields.io/github/issues/ikiszzz/Discord.py_pkg?style=for-the-badge" alt="Issues"/>
</p>

<p align="center">

</div>

## About

</p>

**Discord.py_pkg** a Python based all-in-one package for building Discord bots, designed to help users create bots without needing to code the foundational components of a bot project. It has Hybrid command handler by which users can make their commands in both slash & prefix easily. All cog & core files are well arranged. Aiosqlite being used for database system. By using this package, making all in one bot is away more easy now.

## 🛠️ Tools Used

- **[Discord.py](https://discordpy-reborn.readthedocs.io/en/latest/index.html)** - Discord API library
- **[AIOSQLITE](https://aiosqlite.omnilib.dev/en/stable/index.html)** - For database

## ❓ How to Set Up:

### Prerequisites
- Python 3.11 or higher
- A Discord Bot Token ([Get one here](https://discord.com/developers/applications))
---
### Installation

1. ### Clone the repository:
   ```bash
   git clone https://github.com/ikiszzz/Discord.py_pkg.git
   cd Discord.py_pkg
   ```

2. ### Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. ### Configure environment variables:
   
   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your configuration:
   ```env
   TOKEN=YOUR_BOT_TOKEN_HERE
   COMMAND_LOG_WEBHOOK=CHANNEL_WEBHOOK_URL
   CLIENT_ID=YOUR_BOT_UID_HERE
   SUPPORT_SERVER=YOUR_SERVER_LINK
   ```
> **⚠️ Security Warning:** Never commit your `.env` file to version control! Always keep your tokens and API keys private.

---
4. ### Additional changes:
   
 - Change the Owner ID(s) In `untils/config.py`
 -  Guild Joins: Add the channel ID here `(in cogs/events/on_guild.py)`. line  25
 -  Guild Leaves: Add the channel ID here `(in cogs/events/on_guild.py)`. line 106
 -  You can change the default prefix in `ultis/tools.py` line  82
  -  You need to sync slash commands manually by using the `{prefix}syncslash` command
  ---
5. ### Start the bot:
   
   ```bash
   python pkg.py
   ```

## 🚨 Important Notes

- **Under Development:** This project is actively being developed. Expect potential bugs and breaking changes.
- **Report Issues:** Found a bug? Please report it on the [GitHub Issues](https://github.com/ikiszzz/Discord.py_pkg/issues) page.
- **Public Hosting:** Hosting a public instance without permission is prohibited.
- **Credits:** Do not remove or modify the project credits.

## ⚖️ License
This source code is protected under a custom License by the Development team.
 > - Personal use only ✅
 > - Redistribution, modification, forks Forbidden ❌
 > - Violations = license revoked + DMCA takedown ⚠️

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss the changes you would like to make.

## 👥 Credits

**Discord.py_pkg** is maintained by [CHILO DEVELOPMENT](https://github.com/ikiszzz) and created by **IKIS**.

---

<p align="center">
  Made with 🧠 by <a href="https://github.com/ikiszzz">IKIS</a>
</p>

<p align="center">
  <a href="https://discord.gg/cu9KDqRgUh">Support Server</a> •
  <a href="https://github.com/ikiszzz/Discord.py_pkg/issues">Report Bug</a> •
  <a href="https://github.com/ikiszzz/Discord.py_pkg/issues">Request Feature</a>
</p>
