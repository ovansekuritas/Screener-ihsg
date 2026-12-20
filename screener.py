import os, requests, yfinance as yf
from datetime import datetime

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
MODAL = 10_000_000
RISIKO_PER_TRADE = 0.02

TICKERS = ["ADRO","MPMX","BSSR","BBCA","BBRI","BMRI","TLKM","ASII","ANTM","MDKA","BRMS","BUMI","DEWA","ENRG","RAJA","TAXI","GOTO","BUKA","EMTK","SCMA","ACES","MAPI","UNTR","ITMG","PTBA","INCO","NCKL","HRUM","MEDC","PGAS","EXCL","ISAT","SMGR","INTP","CPIN","JPFA","ICBP","INDF","KLBF","SIDO","AMRT","ERAA","ESSA","MBMA","ARTO","BRIS","BBNI","BBTN","JSMR","WIKA","PTPP","ADHI","BSDE","CTRA","PWON","SMRA"]

def tick(p):
    if p < 200: return 1
    if p < 500: return 2
    if p < 2000: return 5
    if p < 5000: return 10
    return 25

def rp(n):
    return f"{int(n):,}".replace(",", ".")

# warna tebel Discord
def hijau(teks): return f"```ansi\n\u001b[1;32m{teks}\u001b[0m\n```"
def pink(teks):  return f"```ansi\n\u001b[1;35m{teks}\u001b[0m\n```"
def merah(teks): return f"```ansi\n\u001b[1;31m{teks}\u001b[0m\n```"

hasil = []

for kode in TICKERS:
    try:
        df = yf.Ticker(kode + ".JK").history(period="3mo", interval="1d")
        if len(df) < 25: continue

        last, prev = df.iloc[-1], df.iloc[-2]
        harga = float(last["Close"]); low = float(last["Low"])
        vol = float(last["Volume"])
        vol_avg = float(df["Volume"].iloc[-21:-1].mean())
        ma5 = float(df["Close"].iloc[-5:].mean())
        value = harga * vol
        chg = (harga - float(prev["Close"])) / float(prev["Close"]) * 100
        vol_x = vol / vol_avg if vol_avg else 0

        if vol_x < 3: continue
        if value < 5_000_000_000: continue
        if harga <= ma5: continue
        if chg < -2 or chg > 5: continue

        atr = float((df["High"] - df["Low"]).iloc[-14:].mean())
        t = tick(harga)
        support = int(df["Low"].iloc[-20:].min())
        resistance = int(df["High"].iloc[-20:].max())

        cicil1 = int(harga - t)          # cicil pertama
        cicil2 = int(harga - (3 * t))    # cicil kedua lebih bawah
        cutloss = int(low - (2 * t))
        if cutloss <= 0 or cutloss >= harga: cutloss = int(harga * 0.93)

        tp1 = int(harga + (2 * atr))     # TP1 = 2x ATR
        tp2 = int(harga + (4 * atr))     # TP2 = 4x ATR

        risiko_pct = (harga - cutloss) / harga * 100
        tp1_pct = (tp1 - harga) / harga * 100
        tp2_pct = (tp2 - harga) / harga * 100
        rr1 = (tp1 - harga) / (harga - cutloss)
        rr2 = (tp2 - harga) / (harga - cutloss)

        lot = int((MODAL * RISIKO_PER_TRADE) / (harga - cutloss) / 100)
        max_lot = int((MODAL * 0.5) / harga / 100)
        lot = max(1, min(lot, max_lot))
        nilai_posisi = lot * 100 * int(harga)

        hasil.append(locals().copy())
    except:
        continue

hasil = sorted(hasil, key=lambda x: x["vol_x"], reverse=True)[:5]

if not hasil:
    requests.post(WEBHOOK, json={"content": "🔵 **Sinyal VS**\nBelum ada yang lolos volume 3x + value 5M hari ini min."})
else:
    for s in hasil:
        desc = (
            f"**Rencana (dihitung sistem)**\n"
            f"• **{s['kode']}** {rp(s['harga'])} ▲ {s['chg']:+.2f}% · area S {rp(s['support'])} · R {rp(s['resistance'])}\n"
            f"• 🟢 Entry cicil **{rp(s['cicil2'])} – {rp(s['cicil1'])}** · agresif **{rp(s['harga'])}** (yang diukur)\n"
            f"• 🔴 SL **{rp(s['cutloss'])}** = low {rp(s['low'])} – 2 tick · risiko {s['risiko_pct']:.2f}%\n"
            f"• 🎯 TP 1 **{rp(s['tp1'])}** (+{s['tp1_pct']:.1f}%, R:R 1:{s['rr1']:.2f})\n"
            f"• 🎯 TP 2 **{rp(s['tp2'])}** (+{s['tp2_pct']:.1f}%, R:R 1:{s['rr2']:.2f}) · horizon 10 bar\n"
            f"• 📦 Ukuran {rp(s['lot'])} lot (Rp {rp(s['nilai_posisi'])}) — dari modal & risiko di Pengaturan"
        )
        if s['risiko_pct'] > 8:
            desc += f"\n• ⚠️ RISIKO LEBAR: {s['risiko_pct']:.1f}% sekali salah — perkecil posisi atau lewati."

        embed = {
            "title": f"🔵 {s['kode']} — sinyal VS",
            "color": 16711935,  # garis samping pink
            "fields": [
                {"name": "🟢 Entry Cicil", "value": hijau(f"Rp {rp(s['cicil2'])} - Rp {rp(s['cicil1'])}"), "inline": False},
                {"name": "Entry Agresif", "value": hijau(f"Rp {rp(s['harga'])}"), "inline": False},
                {"name": "🔴 SL / Cutloss", "value": merah(f"Rp {rp(s['cutloss'])}"), "inline": False},
                {"name": "🎯 TP 1", "value": pink(f"Rp {rp(s['tp1'])}  (+{s['tp1_pct']:.1f}%)"), "inline": False},
                {"name": "🎯 TP 2", "value": pink(f"Rp {rp(s['tp2'])}  (+{s['tp2_pct']:.1f}%)"), "inline": False},
            ],
            "description": desc,
            "footer": {"text": f"Sinyal VS · {datetime.now().strftime('%Y-%m-%d')} · entry & SL dihitung sistem, bukan dikarang AI"}
        }
        requests.post(WEBHOOK, json={"embeds": [embed]})

print("Selesai, ketemu:", len(hasil))
