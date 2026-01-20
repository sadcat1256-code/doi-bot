import os
import discord
from discord.ext import commands
from discord.ui import View, Button
import random

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

YETKILI_ROL = "sec++"

# ---------------- READY ----------------
@bot.event
async def on_ready():
    print("DOI Bot Aktif")

def yetkili(member):
    return discord.utils.get(member.roles, name=YETKILI_ROL) is not None

# ---------------- KOMUTLAR ----------------
@bot.command()
async def komutlar(ctx):
    embed = discord.Embed(
        title="📜 Department of Investigations | Komutlar",
        description=(
            "📂 **!case <konu>** → Soruşturma açar\n"
            "🧭 **!panel** → DOI Kontrol Paneli\n"
            "🔒 **!private @kişi** → Özel kanal\n"
            "📂 **!rapor @kişi** → Kişiye özel rapor"
        ),
        color=discord.Color.dark_blue()
    )
    embed.set_footer(text="Department of Investigations")
    await ctx.send(embed=embed)

# ---------------- CASE ----------------
@bot.command()
async def case(ctx, *, konu):
    if not yetkili(ctx.author):
        return

    case_id = random.randint(1000, 9999)

    embed = discord.Embed(
        title="📁 Yeni Soruşturma",
        color=discord.Color.dark_blue()
    )
    embed.add_field(name="Case ID", value=case_id)
    embed.add_field(name="Agent", value=ctx.author.mention)
    embed.add_field(name="Konu", value=konu)

    await ctx.send(embed=embed)

# ---------------- RAPOR KAPATMA BUTONU ----------------
class RaporKapat(View):
    @discord.ui.button(label="🟥 Raporu Kapat", style=discord.ButtonStyle.danger)
    async def kapat(self, interaction: discord.Interaction, button: Button):
        if not yetkili(interaction.user):
            return await interaction.response.send_message("❌ Yetkin yok.", ephemeral=True)
        await interaction.channel.delete()

# ---------------- RAPOR ----------------
@bot.command()
async def rapor(ctx, member: discord.Member):
    if not yetkili(ctx.author):
        return

    guild = ctx.guild
    sec_role = discord.utils.get(guild.roles, name=YETKILI_ROL)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        sec_role: discord.PermissionOverwrite(view_channel=True),
        member: discord.PermissionOverwrite(view_channel=True)
    }

    kanal = await guild.create_text_channel(
        f"rapor-{member.name}",
        overwrites=overwrites
    )

    embed = discord.Embed(
        title="📂 DOI RAPOR",
        description=f"Hedef: {member.mention}",
        color=discord.Color.dark_red()
    )

    await kanal.send(embed=embed, view=RaporKapat())
    await ctx.send(f"✅ Rapor açıldı: {kanal.mention}")

# ---------------- PRIVATE ----------------
@bot.command()
async def private(ctx, member: discord.Member):
    if not yetkili(ctx.author):
        return

    guild = ctx.guild
    sec_role = discord.utils.get(guild.roles, name=YETKILI_ROL)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        sec_role: discord.PermissionOverwrite(view_channel=True),
        ctx.author: discord.PermissionOverwrite(view_channel=True),
        member: discord.PermissionOverwrite(view_channel=True)
    }

    kanal = await guild.create_text_channel(
        f"private-{member.name}",
        overwrites=overwrites
    )

    await kanal.send("🔒 **PRIVATE KANAL**")
    await ctx.send(f"✅ Private kanal açıldı: {kanal.mention}")

# ---------------- PANEL ----------------
class Panel(View):
    @discord.ui.button(label="📂 Rapor Aç", style=discord.ButtonStyle.primary)
    async def rapor(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(
            "📌 `!rapor @kişi` kullan", ephemeral=True
        )

    @discord.ui.button(label="🔒 Private", style=discord.ButtonStyle.secondary)
    async def private(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(
            "📌 `!private @kişi` kullan", ephemeral=True
        )

@bot.command()
async def panel(ctx):
    if not yetkili(ctx.author):
        return

    embed = discord.Embed(
        title="🕵️ DOI KONTROL PANELİ",
        description="Aşağıdaki butonları kullan",
        color=discord.Color.dark_blue()
    )

    await ctx.send(embed=embed, view=Panel())

bot.run(os.getenv("TOKEN"))

