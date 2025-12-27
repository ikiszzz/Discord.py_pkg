import discord
import functools
from utils.Tools import *


class Dropdown(discord.ui.Select):

    def __init__(self, ctx, options):
        super().__init__(placeholder="Choose a Category for Help",
                         min_values=1,
                         max_values=1,
                         options=options)
        self.invoker = ctx.author

    async def callback(self, interaction: discord.Interaction):
        if self.invoker != interaction.user:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        selected_label = self.values[0]
        
        # If Home is selected, show the home embed
        if selected_label == "Home":
            await interaction.response.edit_message(embed=self.view.homeembed, view=self.view)
            return
        
        # Find the selected cog and build its embed
        for cog in self.view.mapping.keys():
            if "help_custom" in dir(cog):
                emoji, label, description = cog.help_custom()
                if label == selected_label:
                    embed = discord.Embed(title=f"{emoji} {label}",
                                          description=description,
                                          color=0xf1d713)
                    
                    for command in cog.get_commands():
                        params = ""
                        for param in command.clean_params:
                            params += f" <{param}>"
                        embed.add_field(name=f"{command.name}{params}",
                                        value=f"{command.help or 'No description'}\n\u200b",
                                        inline=False)
                    
                    embed.set_footer(text=f"Requested by: {self.view.ctx.author.display_name}",
                                     icon_url=self.view.ctx.author.avatar.url if self.view.ctx.author.avatar else self.view.ctx.author.default_avatar.url)
                    
                    await interaction.response.edit_message(embed=embed, view=self.view)
                    return


class Button(discord.ui.Button):

    def __init__(self, command, ctx, label, style: discord.ButtonStyle, emoji=None, args=None):
        disable = False
        if args == -1 or args == 0:
            disable = True
        super().__init__(label=label, style=style, emoji=emoji, disabled=disable)
        self.command = command
        self.invoker = ctx.author
        self.args = args

    async def callback(self, interaction: discord.Interaction):
        if self.invoker == interaction.user:
            if self.args or self.args == 0:
                func = functools.partial(self.command, self.args, interaction)
                await func()
            else:
                await self.command(interaction)
        else:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)


class HomeView(discord.ui.View):
    """Initial view with Commands and Invite buttons"""
    
    def __init__(self, ctx, mapping, homeembed, bot_invite_url=None):
        super().__init__(timeout=None)
        self.ctx = ctx
        self.mapping = mapping
        self.homeembed = homeembed
        self.bot_invite_url = bot_invite_url or f"https://discord.com/api/oauth2/authorize?client_id={ctx.bot.user.id}&permissions=8&scope=bot"
        
        # Add the invite button manually
        self.add_item(discord.ui.Button(label="Invite", style=discord.ButtonStyle.link, emoji="📩", url=self.bot_invite_url))
        
    @discord.ui.button(label="Commands", style=discord.ButtonStyle.primary, emoji="📜")
    async def commands_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        # Generate all category embeds
        embeds = self.generate_category_embeds()
        
        # Create paginated view
        view = CategoryPaginationView(
            embeds=embeds,
            ctx=self.ctx,
            homeembed=self.homeembed,
            home_view=self
        )
        
        # Send first category embed
        await interaction.response.edit_message(embed=embeds[0], view=view)
    
    def generate_category_embeds(self):
        """Generate embeds for all categories"""
        embeds = []
        
        for cog in self.mapping.keys():
            if "help_custom" in dir(cog):
                emoji, label, description = cog.help_custom()
                embed = discord.Embed(
                    title=f"{emoji} {label}",
                    description=description,
                    color=0xf1d713
                )
                
                for command in cog.get_commands():
                    params = ""
                    for param in command.clean_params:
                        params += f" <{param}>"
                    embed.add_field(
                        name=f"{command.name}{params}",
                        value=f"{command.help or 'No description'}\n\u200b",
                        inline=False
                    )
                
                embeds.append(embed)
        
        return embeds


class CategoryPaginationView(discord.ui.View):
    """View for paginating through category embeds"""
    
    def __init__(self, embeds, ctx, homeembed, home_view):
        super().__init__(timeout=180)
        self.embeds = embeds
        self.ctx = ctx
        self.homeembed = homeembed
        self.home_view = home_view
        self.current_page = 0
        self.total_pages = len(embeds)
        
        # Update footer on first embed
        self.update_embed_footer()
    
    def update_embed_footer(self):
        """Update the footer of the current embed"""
        self.embeds[self.current_page].set_footer(
            text=f"Page {self.current_page + 1}/{self.total_pages} | Requested by: {self.ctx.author.display_name}",
            icon_url=self.ctx.author.avatar.url if self.ctx.author.avatar else self.ctx.author.default_avatar.url
        )
    
    @discord.ui.button(emoji="⏮️", style=discord.ButtonStyle.secondary)
    async def first_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        self.current_page = 0
        self.update_embed_footer()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)
    
    @discord.ui.button(emoji="◀️", style=discord.ButtonStyle.secondary)
    async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        if self.current_page > 0:
            self.current_page -= 1
            self.update_embed_footer()
            await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)
        else:
            await interaction.response.defer()
    
    @discord.ui.button(emoji="🏠", style=discord.ButtonStyle.primary)
    async def home_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        # Go back to home view
        await interaction.response.edit_message(embed=self.homeembed, view=self.home_view)
    
    @discord.ui.button(emoji="▶️", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.update_embed_footer()
            await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)
        else:
            await interaction.response.defer()
    
    @discord.ui.button(emoji="⏭️", style=discord.ButtonStyle.secondary)
    async def last_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message(
                "You must run this command to interact with it.", ephemeral=True)
            return
        
        self.current_page = self.total_pages - 1
        self.update_embed_footer()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)


class DropdownOnlyView(discord.ui.View):
    """View with only dropdown for ephemeral category selection"""
    
    def __init__(self, mapping, ctx, homeembed):
        super().__init__(timeout=180)
        self.mapping = mapping
        self.ctx = ctx
        self.homeembed = homeembed
        
        # Generate options for dropdown
        self.options = self.gen_options()
        self.add_item(Dropdown(ctx=self.ctx, options=self.options))
    
    def gen_options(self):
        options = []
        options.append(
            discord.SelectOption(label="Home",
                                 emoji='🏠', 
                                 description="Back to home page"))
        
        for cog in self.mapping.keys():
            if "help_custom" in dir(cog):
                emoji, label, description = cog.help_custom()
                options.append(discord.SelectOption(label=label, emoji=emoji, description=description))
        
        return options


class View(discord.ui.View):

    def __init__(self, mapping: dict, ctx: discord.ext.commands.context.Context, homeembed: discord.embeds.Embed, ui: int):
        super().__init__(timeout=None)
        self.mapping, self.ctx, self.home = mapping, ctx, homeembed
        self.index, self.buttons = 0, None

        self.options, self.embeds, self.total_pages = self.gen_embeds()

        if ui == 0:
            self.add_item(Dropdown(ctx=self.ctx, options=self.options))
        elif ui == 1:
            self.buttons = self.add_buttons()
        else:
            self.buttons = self.add_buttons()
            self.add_item(Dropdown(ctx=self.ctx, options=self.options))

    def add_buttons(self):
        self.homeB = Button(label="", style=discord.ButtonStyle.secondary, emoji="⏮️", command=self.set_page, args=0, ctx=self.ctx)
        self.backB = Button(label="", style=discord.ButtonStyle.secondary, emoji="◀️", command=self.to_page, args=-1, ctx=self.ctx)
        self.quitB = Button(label="", style=discord.ButtonStyle.danger, emoji="🗑️", command=self.quit, ctx=self.ctx)
        self.nextB = Button(label="", style=discord.ButtonStyle.secondary, emoji="▶️", command=self.to_page, args=1, ctx=self.ctx)
        self.lastB = Button(label="", style=discord.ButtonStyle.secondary, emoji="⏭️", command=self.set_last_page, ctx=self.ctx)

        buttons = [self.homeB, self.backB, self.quitB, self.nextB, self.lastB]
        for button in buttons:
            self.add_item(button)
        return buttons

    def find_index_from_select(self, value):
        i = 0
        for cog in self.get_cogs():
            if "help_custom" in dir(cog):
                _, label, _ = cog.help_custom()
                if label == value:
                    return i + 1
                i += 1

    def get_cogs(self):
        return list(self.mapping.keys())

    def gen_embeds(self):
        options, embeds = [], []
        total_pages = 0

        options.append(
            discord.SelectOption(label="Home",
                                 emoji='🏠', description=""))
        embeds.append(self.home)
        total_pages += 1

        for cog in self.get_cogs():
            if "help_custom" in dir(cog):
                emoji, label, description = cog.help_custom()
                options.append(discord.SelectOption(label=label, emoji=emoji, description=description))
                embed = discord.Embed(title=f"{emoji} {label}",
                                      color=0xf1d713)

                for command in cog.get_commands():
                    params = ""
                    for param in command.clean_params:
                        params += f" <{param}>"
                    embed.add_field(name=f"{command.name}{params}",
                                    value=f"{command.help}\n\u200b",
                                    inline=False)

                embeds.append(embed)
                total_pages += 1

        self.home.set_footer(text=f"• Help page 1/{total_pages} | Requested by: {self.ctx.author.display_name}",
                             icon_url=f"{self.ctx.bot.user.avatar.url}")

        return options, embeds, total_pages

    async def quit(self, interaction: discord.Interaction):
        await interaction.response.defer()
        await interaction.delete_original_response()

    async def to_page(self, page: int, interaction: discord.Interaction):
        if not self.index + page < 0 or not self.index + page > len(self.options):
            await self.set_index(page)
            embed = self.embeds[self.index]
            embed.set_footer(text=f"• Help page {self.index + 1}/{self.total_pages} | Requested by: {self.ctx.author.display_name}",
                             icon_url=f"{self.ctx.bot.user.avatar.url}")
            await interaction.response.edit_message(embed=embed, view=self)

    async def set_page(self, page: int, interaction: discord.Interaction):
        self.index = page
        await self.to_page(0, interaction)

    async def set_index(self, page):
        self.index += page
        if self.buttons:
            for button in self.buttons[0:-1]:
                button.disabled = False
            if self.index == 0:
                self.backB.disabled = True
            elif self.index == len(self.options) - 1:
                self.nextB.disabled = True

    async def set_last_page(self, interaction: discord.Interaction):
        await self.set_page(len(self.options) - 1, interaction)