import os, requests, yfinance as yf
from datetime import datetime

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
MODAL = 10_000_000
RISIKO_PER_TRADE = 0.02

TICKERS = ["ADRO","MPMX","BSSR","AMMN","BBCA","BBRI","BMRI","BBNI","TLKM","ASII","ANTM","MDKA","BRMS","BUMI","DEWA","ENRG","RAJA","TAXI","GOTO","EMTK","SCMA","ACES","MAPI","UNTR","ITMG","PTBA","INCO","NCKL","HRUM","MEDC","PGAS","EXCL","ISAT","SMGR","INTP","CPIN","JPFA","ICBP","INDF","KLBF","SIDO","AMRT","ERAA","ESSA","MBMA","ARTO","BRIS","BBTN","JSMR","BSDE","CTRA","PWON","SMRA","AADI","ADMR","CUAN","PANI","BRPT","TPIA","DSSA","INKP","TKIM","UNVR","HMSP","GGRM","MYOR","ULTJ","CMRY","AVIA","MAPA","RALS","LPPF","MNCN","BMTR","WIFI","DOID","PSAB","SMMT","TRUE","KETR","NSSS","COIN","CDIA","EMAS","PSKT","LABS","MINA","IRSX","BREN","PTRO","VKTR","NCKL","MSIN","FUTR","DCII","MLPT","ASSA","BIRD","TMAS","HAIS","ELSA","AKRA","MEGA","BNGA","NISP","PNBN","BJBR","BJTM","AGRO","BBKP","ARCI","HRTA","MDKI","OBMD","SGER","TOBA","INDY","KKGI","GEMS","BYAN","TCPI","BULL","SHIP","LEAD","SMDR","IPCM","PSSI","RAJA","RUIS","APEX","BIPI","WOWS","PKPK","ZATA","FITX","AYAM","BEEF","CLEO","GOOD","HOKI","KEJU","ROTI","STTP","TBLA","AALI","LSIP","SGRO","SSMS","TAPG","BWPT","ANJT","PALM","DSNG","MAGP","NPGF"]

def tick(p):
    if p < 200: return 1
    if p < 500: return 2
    if p < 2000: return 5
    if p < 5000: return 10
    return 25

def rp(n): return f"{int(n):,}".replace(",", ".")
def hijau(t): return f"```ansi\n\u001b[1;32m{t}\u001b[0m\n```"
def pink(t): return f"```ansi\n\u001b[1;35m{t}\u001b[0m\n```"
def merah(t): return f"```ansi\n\u001b[1;31m{t}\u001b[0m\n```"

semua = []

for kode in TICKERS:
    try:
        df = yf.Ticker(kode + ".JK").history(period="6mo", interval="1d")
        if len(df) < 40: continue
        last, prev = df.iloc[-1], df.iloc[-2]
        harga = float(last["Close"]); low = float(last["Low"])
        vol = float(last["Volume"])
        vol_avg = float(df["Volume"].iloc[-21:-1].mean())
        ma5 = float(df["Close"].iloc[-5:].mean())
        ma20 = float(df["Close"].iloc[-20:].mean())
        value = harga * vol
        chg = (harga - float(prev["Close"])) / float(prev["Close"]) * 100
        vol_x = vol / vol_avg if vol_avg else 0

        support = float(df["Low"].iloc[-20:].min())
        resistance = float(df["High"].iloc[-20:].max())
        range_pct = (resistance - support) / support * 100
        jarak_resist = (resistance - harga) / harga * 100

        # RSI 14
        delta = df["Close"].diff()
        gain = delta.clip(lower=0).rolling(14).mean().iloc[-1]
        loss = (-delta.clip(upper=0)).rolling(14).mean().iloc[-1]
        rsi = 100 - (100 / (1 + gain/loss)) if loss else 50

        # filter wajib, ini yang bikin ketat
        if value < 5_000_000_000: continue
        if harga <= ma20: continue
        if chg < -1 or chg > 4: continue
        if range_pct > 30: continue
        if jarak_resist > 10: continue
        if rsi < 40 or rsi > 72: continue

        # skor internal, nggak ditampilin
        skor = 0
        if vol_x >= 3: skor += 30
        elif vol_x >= 2: skor += 22
        elif vol_x >= 1.5: skor += 15
        elif vol_x >= 1.2: skor += 8
        if ma5 > ma20: skor += 20
        if jarak_resist <= 3: skor += 20
        elif jarak_resist <= 7: skor += 12
        if range_pct <= 15: skor += 15
        elif range_pct <= 25: skor += 8
        if 50 <= rsi <= 65: skor += 15
        elif 45 <= rsi <= 68: skor += 8

        atr = float((df["High"] - df["Low"]).iloc[-14:].mean())
        t = tick(harga)
        cicil1 = int(harga - t); cicil2 = int(harga - 3*t)
        cutloss = int(support - 2*t)
        if cutloss <= 0 or (harga-cutloss)/harga > 0.12:
            cutloss = int(harga * 0.93)
        tp1 = int(harga + 2*atr); tp2 = int(harga + 4*atr)
        risiko_pct = (harga-cutloss)/harga*100
        tp1_pct = (tp1-harga)/harga*100
        tp2_pct = (tp2-harga)/harga*100
        rr1 = (tp1-harga)/(harga-cutloss); rr2 = (tp2-harga)/(harga-cutloss)
        lot = int((MODAL*RISIKO_PER_TRADE)/(harga-cutloss)/100)
        lot = max(1, min(lot, int((MODAL*0.5)/harga/100)))
        nilai_posisi = lot*100*int(harga)
        label = "SIAP" if skor >= 70 and vol_x >= 1.5 else "PANTAU"
        semua.append(locals().copy())
    except:
        continue

hasil = sorted(semua, key=lambda x: x["skor"], reverse=True)[:5]

for s in hasil:
    desc = (
        f"**Rencana (dihitung sistem)**\n"
        f"• **{s['kode']}** {rp(s['harga'])} ▲ {s['chg']:+.2f}% · area S {rp(s['support'])} · R {rp(s['resistance'])}\n"
        f"• 📊 Volume **{s['vol_x']:.1f}x** · Value Rp{s['value']/1e9:.1f}M · RSI {s['rsi']:.0f} · Sideways {s['range_pct']:.0f}%\n"
        f"• 🟢 Entry cicil **{rp(s['cicil2'])} – {rp(s['cicil1'])}** · agresif **{rp(s['harga'])}** (yang diukur)\n"
        f"• 🔴 SL **{rp(s['cutloss'])}** · risiko {s['risiko_pct']:.2f}%\n"
        f"• 🎯 TP 1 **{rp(s['tp1'])}** (+{s['tp1_pct']:.1f}%, R:R 1:{s['rr1']:.2f})\n"
        f"• 🎯 TP 2 **{rp(s['tp2'])}** (+{s['tp2_pct']:.1f}%, R:R 1:{s['rr2']:.2f}) · horizon 10 bar\n"
        f"• 📦 Ukuran {rp(s['lot'])} lot (Rp {rp(s['nilai_posisi'])}) — dari modal & risiko di Pengaturan"
    )
    if s['risiko_pct'] > 8:
        desc += f"\n• ⚠️ RISIKO LEBAR: {s['risiko_pct']:.1f}% sekali salah — perkecil posisi atau lewati."

    embed = {
        "title": f"🔵 {s['kode']} — sinyal VS · {s['label']}",
        "color": 16711935,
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
