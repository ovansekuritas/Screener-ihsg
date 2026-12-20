import os, requests, yfinance as yf
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
TICKERS = ["ADRO","BBCA","BBRI","BMRI","BBNI","TLKM","ASII","UNVR","ICBP","INDF","KLBF","AMRT","CPIN","BRIS","ARTO","GOTO","BUKA","ANTM","INCO","MDKA","PTBA","ITMG","HRUM","MEDC","PGAS","EXCL","ISAT","SMGR","INTP","JSMR","WIKA","PTPP","ADHI","BSDE","CTRA","PWON","SMRA","AKRA","ESSA","DEWA","BUMI","BRMS","RAJA","CUAN","PANI","BREN","AMMN","MBMA","NCKL","TPIA","BRPT"]

def kirim(p):
    requests.post(WEBHOOK, json={"content": p})

hasil = []
for kode in TICKERS:
    try:
        df = yf.Ticker(kode + ".JK").history(period="3mo")
        if len(df) < 30:
            continue
        h, k = df.iloc[-1], df.iloc[-2]
        close, vol = float(h["Close"]), float(h["Volume"])
        avg = df["Volume"].iloc[-21:-1].mean()
        ma5 = df["Close"].iloc[-5:].mean()
        ma20 = df["Close"].iloc[-20:].mean()
        val = close * vol
        rasio = vol / avg if avg else 0
        chg = (close - k["Close"]) / k["Close"] * 100

        # range sideways 20 hari SEBELUM hari ini
        low20 = float(df["Low"].iloc[-21:-1].min())
        high20 = float(df["High"].iloc[-21:-1].max())
        lebar_range = (high20 - low20) / low20 * 100
        posisi = (close - low20) / (high20 - low20) * 100 if high20 > low20 else 0

        # akum versi simpel: 5 hari terakhir volume naik pas harga naik/tahan
        akum_hari = 0
        for i in range(-5, 0):
            d = df.iloc[i]
            if d["Volume"] > avg * 0.8 and d["Close"] >= d["Open"]:
                akum_hari += 1

        # RACIKAN SIAP TERBANG - KETAT
        if (
            1.5 <= rasio <= 3.5 and      # volume naik pelan, bukan meledak
            -2 <= chg <= 5 and           # belum terbang
            close > ma5 > ma20 and       # tren naik pelan
            val > 5e9 and                # likuid
            lebar_range <= 25 and        # sideways sempit
            posisi >= 75 and             # nempel resist atas
            akum_hari >= 3               # ada akum
        ):
            hasil.append((posisi, kode, close, chg, rasio, akum_hari, low20, high20))
    except:
        pass

hasil.sort(reverse=True)

if not hasil:
    kirim("👀 **SIAP TERBANG**\nBelum ada yang lolos racikan ketat hari ini min, sabar jangan FOMO.")

for posisi, kode, close, chg, rasio, akum_hari, low20, high20 in hasil[:5]:
    harga = round(close)
    cicil2 = round(harga * 0.972)
    cicil3 = round(harga * 0.949)
    sl = round(low20 * 0.995)
    tp1 = round(high20 * 1.08)
    tp2 = round(high20 * 1.16)
    pesan = f"""👀 SIAP TERBANG - {kode} {harga} ({chg:+.1f}%)
Vol {rasio:.1f}x | Akum {akum_hari} Hari
Sideways {round(low20)}-{round(high20)} | Nempel Resist
Cicil: {harga} / {cicil2} / {cicil3}
SL: {sl}
TP1: {tp1} | TP2: {tp2}"""
    kirim(f"```\n{pesan}\n```")
