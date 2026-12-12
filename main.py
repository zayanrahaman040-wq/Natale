import discord
from discord.ext import commands
import json, os
from datetime import datetime
import pytz

TOKEN = os.getenv("TOKEN")
SHOP_CHANNEL_ID = 1581142440742625461

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

ITALIA = pytz.timezone("Europe/Rome")

IMG_TOP = "https://images.unsplash.com/photo-1512389142860-9c449e58a543?w=800"
IMG_MARE = "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800"
IMG_SHOP = "https://images.unsplash.com/photo-1544277519-3a6fa21a3e2f?w=800"

PREMI_SHOP = {
    1: ("1000 Pacchetti", "🚗 Macchina Preferita"),
    2: ("2000 Pacchetti", "🎟️ Ticket Giveaway Natale"),
    3: ("3000 Pacchetti", "🏠 Casa di Natale"),
    4: ("4000 Pacchetti", "💰 500k Soldi RP"),
    5: ("5000 Pacchetti", "🎅 Ruolo Babbo Natale"),
    6: ("6000 Pacchetti", "🏎️ Auto Sportiva Esclusiva"),
    7: ("7000 Pacchetti", "👑 VIP 30 Giorni"),
    8: ("8000 Pacchetti", "🔫 Arma Esclusiva Natale"),
    9: ("9000 Pacchetti", "🎨 Skin Natalizia"),
    10: ("10000 Pacchetti", "🎁 Mystery Box Grande"),
    11: ("11000 Pacchetti", "🚁 Elicottero Natale"),
    12: ("12000 Pacchetti", "💎 Diamanti RP"),
    13: ("13000 Pacchetti", "🏰 Villa di Natale"),
    14: ("14000 Pacchetti", "🎮 Pass Battaglia"),
    15: ("15000 Pacchetti", "🦸 Super Potere RP"),
    16: ("16000 Pacchetti", "🚤 Barca di Natale"),
    17: ("17000 Pacchetti", "📱 Telefono D'oro"),
    18: ("18000 Pacchetti", "🎰 10 Ticket Giveaway"),
    19: ("19000 Pacchetti", "👔 Outfit Boss"),
    20: ("20000 Pacchetti", "🏆 Titolo Leggenda"),
    21: ("21000 Pacchetti", "🐉 Pet Drago Natale"),
    22: ("22000 Pacchetti", "🌟 Ruolo Stella Natale"),
    23: ("23000 Pacchetti", "🚀 Boost x3"),
    24: ("24000 Pacchetti", "🎅 TUTTO il Pacchetto Natale"),
    25: ("25000 Pacchetti", "👑 BOSS FINALE - TUTTO + 1M RP"),
}

def load_db():
    try:
        with open("db.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_db(d):
    with open("db.json", "w") as f:
        json.dump(d, f)

def get_oggi():
    return datetime.now(ITALIA)

# ===== CALENDARIO =====
class CalendarioSelect(discord.ui.Select):
    def __init__(self):
        opts = [discord.SelectOption(label=f"Giorno {i}", description=f"Apri {i}/12 - 1000 Pacchetti", emoji="🎁") for i in range(1, 26)]
        super().__init__(placeholder="🎄 Scegli la casella...", options=opts, min_values=1, max_values=1, custom_id="cal_select")

    async def callback(self, interaction):
        try:
            await interaction.response.defer(ephemeral=True)
            giorno = int(self.values[0])
            uid = str(interaction.user.id)
            db = load_db()
            oggi = get_oggi()

            if oggi.month != 12:
                return await interaction.followup.send("❌ Il calendario si apre solo a Dicembre!", ephemeral=True)
            if giorno > oggi.day:
                return await interaction.followup.send(f"❌ Oggi è il {oggi.day}/12! La casella {giorno} si apre il {giorno}/12 alle 00:00!", ephemeral=True)

            u = db.get(uid, {"pacchetti": 0, "aperti": [], "ultimo_giorno": "", "comprati": []})
            if giorno in u["aperti"]:
                return await interaction.followup.send(f"❌ Hai già aperto la casella {giorno}!", ephemeral=True)

            u["pacchetti"] += 1000
            u["aperti"].append(giorno)
            u["ultimo_giorno"] = oggi.strftime("%Y-%m-%d")
            db[uid] = u
            save_db(db)

            e = discord.Embed(title=f"🎁 CASELLA {giorno} CLAIMATA!", description=f"**Hai vinto +1000 Pacchetti di Natale!**\n\nOra hai: **{u['pacchetti']} 📦 Pacchetti**\n\n✅ Ora puoi andare nello **SHOP NATALE** e comprare!", color=0xFF0000)
            e.set_image(url=IMG_MARE)
            await interaction.followup.send(embed=e, ephemeral=True)
        except Exception as ex:
            print(f"ERRORE CALENDARIO: {ex}")
            try:
                await interaction.followup.send(f"❌ Errore: {ex}", ephemeral=True)
            except:
                pass

class CalendarioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CalendarioSelect())

# ===== SHOP =====
class ShopSelect(discord.ui.Select):
    def __init__(self):
        opts = []
        for i in range(1, 26):
            costo_str, premio = PREMI_SHOP[i]
            opts.append(discord.SelectOption(label=f"Casella {i} - {costo_str}", description=f"Premio: {premio}", emoji="🎁"))
        super().__init__(placeholder="🛒 Scegli cosa comprare...", options=opts, min_values=1, max_values=1, custom_id="shop_select")

    async def callback(self, interaction):
        try:
            await interaction.response.defer(ephemeral=True)
            scelta = int(self.values[0].split(" ")[1])
            costo_num = scelta * 1000
            costo_str, premio = PREMI_SHOP[scelta]
            uid = str(interaction.user.id)
            db = load_db()
            u = db.get(uid, {"pacchetti": 0, "aperti": [], "ultimo_giorno": "", "comprati": []})

            if scelta in u.get("comprati", []):
                return await interaction.followup.send("❌ Hai già comprato questa casella!", ephemeral=True)
            if u["pacchetti"] < costo_num:
                return await interaction.followup.send(f"❌ Ti servono {costo_num} Pacchetti!\nTu ne hai: {u['pacchetti']} 📦\n\nApri il Calendario per prendere 1000!", ephemeral=True)

            u["pacchetti"] -= costo_num
            u["comprati"].append(scelta)
            db[uid] = u
            save_db(db)

            e = discord.Embed(title=f"✅ COMPRATO! Casella {scelta}", description=f"**Hai comprato:** {premio}\n**Costo:** {costo_num} Pacchetti\n**Ti restano:** {u['pacchetti']} 📦\n\n🎉 **Il premio è tuo!**", color=0x00FF00)
            e.set_image(url=IMG_SHOP)
            await interaction.followup.send(embed=e, ephemeral=True)
        except Exception as ex:
            print(f"ERRORE SHOP: {ex}")
            try:
                await interaction.followup.send(f"❌ Errore: {ex}", ephemeral=True)
            except:
                pass

class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ShopSelect())

# ===== PANNELLO =====
class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎄 CALENDARIO DI NATALE", style=discord.ButtonStyle.red, custom_id="cal_pers")
    async def cal_btn(self, interaction, button):
        try:
            await interaction.response.defer(ephemeral=True)
            oggi = get_oggi()
            e = discord.Embed(title="🎄 CALENDARIO - EMILIA RP", description=f"**Oggi è il {oggi.day}/12!**\nPuoi aprire tutte le caselle fino a oggi!\nOgni casella = **1000 Pacchetti**", color=0xFF0000)
            e.set_image(url=IMG_MARE)
            await interaction.followup.send(embed=e, view=CalendarioView(), ephemeral=True)
        except Exception as ex:
            print(f"ERRORE PANNELLO CAL: {ex}")

    @discord.ui.button(label="🎁 SHOP NATALE", style=discord.ButtonStyle.green, custom_id="shop_pers")
    async def shop_btn(self, interaction, button):
        try:
            await interaction.response.defer(ephemeral=True)
            uid = str(interaction.user.id)
            db = load_db()
            u = db.get(uid, {"pacchetti": 0})
            e = discord.Embed(title="🎁 SHOP NATALE - EMILIA RP", description=f"**Hai: {u['pacchetti']} 📦 Pacchetti**\n\nOgni casella ha un premio diverso!", color=0x00FF00)
            e.set_image(url=IMG_SHOP)
            await interaction.followup.send(embed=e, view=ShopView(), ephemeral=True)
        except Exception as ex:
            print(f"ERRORE PANNELLO SHOP: {ex}")

@bot.event
async def on_ready():
    bot.add_view(PannelloView())
    bot.add_view(CalendarioView())
    bot.add_view(ShopView())
    print(f"Online {bot.user}")
    await bot.tree.sync()

@bot.tree.command(name="pannello_natale", description="Manda il pannello di Natale")
async def pannello(interaction: discord.Interaction):
    e = discord.Embed(title="🎄 NATALIZZIO - EMILIA RP 🎄", description="**Benvenuto!**\n\n🎁 Calendario: 1 al giorno = 1000 Pacchetti\n🛒 Shop: Compra automatico con i pacchetti!", color=0xFF0000)
    e.set_image(url=IMG_TOP)
    e.set_thumbnail(url=IMG_MARE)
    e.set_footer(text="EMILIA RP • NATALIZZIO")
    await interaction.response.send_message(embed=e, view=PannelloView())
    try:
        ch = bot.get_channel(SHOP_CHANNEL_ID)
        if ch:
            se = discord.Embed(title="🎁 SHOP NATALE - EMILIA RP", description="Compra! 25 Caselle, 25 Premi Diversi!", color=0x00FF00)
            se.set_image(url=IMG_SHOP)
            await ch.send(embed=se, view=ShopView())
    except Exception as ex:
        print(ex)

bot.run(TOKEN)
