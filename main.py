import discord
from discord.ext import commands
from discord import app_commands
import json, os
from datetime import datetime

TOKEN = os.getenv("TOKEN")
SHOP_CHANNEL_ID = 1581142440742625461

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- DATABASE ---
def load_db():
    try:
        with open("db.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_db(data):
    with open("db.json", "w") as f:
        json.dump(data, f)

# IMMAGINI - CAMBIALE CON LE TUE
IMG_TOP = "https://i.imgur.com/8Qf5Z2v.jpeg"
IMG_MARE = "https://i.imgur.com/3tY8z8w.jpeg"
IMG_SHOP = "https://i.imgur.com/9kL2pXv.jpeg"

# ================= CALENDARIO =================
class CalendarioSelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=f"Giorno {i}", description=f"Apri la casella {i} - 1000 Pacchetti", emoji="🎁") for i in range(1, 26)]
        super().__init__(placeholder="🎄 Scegli la casella da aprire...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        giorno = int(self.values[0])
        user_id = str(interaction.user.id)
        db = load_db()
        oggi = datetime.now()

        if oggi.month != 12:
            return await interaction.response.send_message("❌ Il calendario si apre solo a Dicembre!", ephemeral=True)
        if giorno > oggi.day:
            return await interaction.response.send_message(f"❌ Non puoi aprire il {giorno}! Oggi è il {oggi.day} Dicembre! Aspetta!", ephemeral=True)

        user_data = db.get(user_id, {"pacchetti": 0, "aperti": [], "ultimo_giorno": ""})
        oggi_str = oggi.strftime("%Y-%m-%d")

        if user_data.get("ultimo_giorno") == oggi_str:
            return await interaction.response.send_message("❌ Hai già aperto la tua casella di oggi! Torna domani! 🎄", ephemeral=True)
        if giorno in user_data.get("aperti", []):
            return await interaction.response.send_message("❌ Hai già aperto questa casella!", ephemeral=True)

        user_data["pacchetti"] = user_data.get("pacchetti", 0) + 1000
        user_data["aperti"].append(giorno)
        user_data["ultimo_giorno"] = oggi_str
        db[user_id] = user_data
        save_db(db)

        embed = discord.Embed(
            title=f"🎁 CASELLA {giorno} APERTA!",
            description=f"**Hai vinto 1000 Pacchetti di Natale!**\n\nOra hai: **{user_data['pacchetti']} 📦 Pacchetti**",
            color=0xFF0000
        )
        embed.set_image(url=IMG_MARE)
        embed.set_footer(text="EMILIA RP • NATALIZZIO")
        await interaction.response.send_message(embed=embed, ephemeral=True)

class CalendarioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CalendarioSelect())

# ================= SHOP 25 CASELLE =================
class ShopSelect(discord.ui.Select):
    def __init__(self):
        options = []
        for i in range(1, 26):
            pacchetti = i * 1000
            options.append(
                discord.SelectOption(
                    label=f"Casella {i} - {pacchetti} Pacchetti",
                    description=f"Compra Casella {i} - {pacchetti} Pacchetti di Natale",
                    emoji="🎁"
                )
            )
        super().__init__(placeholder="🛒 Scegli la Casella da comprare... 1-25", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        scelta = self.values[0]
        await interaction.response.send_message(
            f"Hai scelto: **{scelta}** 🎄\n\n"
            f"Apri un ticket per riscattarla! 🎫\n"
            f"Lo staff ti darà i tuoi pacchetti!",
            ephemeral=True
        )

class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ShopSelect())

# ================= PANNELLO =================
class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎄 CALENDARIO DI NATALE", style=discord.ButtonStyle.red, custom_id="cal")
    async def cal_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🎄 CALENDARIO DI NATALE - EMILIA RP",
            description="**Scegli 1 casella al giorno!**\nOgni casella = **1000 Pacchetti di Natale 📦**\n\nPuoi aprire solo la casella di oggi, non quelle future!",
            color=0xFF0000
        )
        embed.set_image(url=IMG_MARE)
        await interaction.response.send_message(embed=embed, view=CalendarioView(), ephemeral=True)

    @discord.ui.button(label="🎁 SHOP NATALE", style=discord.ButtonStyle.green, custom_id="shop")
    async def shop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🎁 SHOP NATALE - EMILIA RP",
            description="**Usa i tuoi Pacchetti!**\n\n📦 Casella 1 = 1000 Pacchetti\n📦 Casella 2 = 2000 Pacchetti\n📦 Casella 3 = 3000 Pacchetti\n...\n📦 Casella 25 = 25000 Pacchetti",
            color=0x00FF00
        )
        embed.set_image(url=IMG_SHOP)
        await interaction.response.send_message(embed=embed, view=ShopView(), ephemeral=True)

@bot.event
async def on_ready():
    print(f"Online {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizzati {len(synced)} comandi")
    except Exception as e:
        print(e)

@bot.tree.command(name="pannello_natale", description="Manda il pannello di Natale")
async def pannello(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎄 NATALIZZIO - EMILIA RP 🎄",
        description="**Benvenuto nel Natale di Emilia RP!**\n\n🎁 **Calendario:** 1 casella al giorno = 1000 Pacchetti\n🛒 **Shop:** 25 Caselle da comprare!\n\n**🐟 Il pesce ti guarda... Apri la tua casella!**",
        color=0xFF0000
    )
    embed.set_image(url=IMG_TOP)
    embed.set_thumbnail(url=IMG_MARE)
    embed.set_footer(text="EMILIA RP • NATALE 2026 • NATALIZZIO")

    await interaction.response.send_message(embed=embed, view=PannelloView())

    # Manda SHOP nel canale che hai detto
    try:
        shop_channel = bot.get_channel(SHOP_CHANNEL_ID)
        if shop_channel:
            shop_embed = discord.Embed(
                title="🎁 SHOP NATALE - EMILIA RP",
                description="**Compra con i Pacchetti di Natale!**\n\nScegli dal menu qui sotto! 25 Caselle!",
                color=0x00FF00
            )
            shop_embed.set_image(url=IMG_SHOP)
            await shop_channel.send(embed=shop_embed, view=ShopView())
    except Exception as e:
        print(e)

bot.run(TOKEN)
