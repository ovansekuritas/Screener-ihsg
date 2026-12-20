import os, requests, yfinance as yf
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
TICKERS = ["ADRO","BBCA","BBRI","BMRI","BBNI","TLKM","ASII","UNVR","ICBP","INDF","KLBF","AMRT","CPIN","BRIS","ARTO","GOTO","BUKA","ANTM","INCO","MDKA","PTBA","ITMG","HRUM","MEDC","PGAS","EXCL","ISAT","SMGR","INTP","JSMR","WIKA","PTPP","ADHI","BSDE","CTRA","PWON","SMRA","AKRA","ESSA","DEWA","BUMI","BRMS","RAJA","CUAN","PANI","BREN","AMMN","MBMA","NCKL","TPIA","BRPT","JPFA","MYOR","SIDO","HMSP","GGRM","UNTR","AALI","LSIP","TAPG","DSNG","INKP","TKIM","FREN","TBIG","TOWR","MTEL","ACES","MAPI","ERAA","RALS","LPPF","HEAL","MIKA","SILO","BBTN","BJBR","BJTM","NISP","PNBN","BNGA","MEGA","AGRO","BBKP","ENRG","DOID","GEMS","BSSR","INDY","ABMM","HRUM","MBAP","KKGI","TOBA","RATU","PGJO","DAAZ","AADI","ADMR","PTRO","PSAB","SMMT","IFSH","SGER","WIFI","DATA","IOTF","UVCR","KETR","NSSS","GRIA","TRUE","LABS","MSKY","SCMA","EMTK","MNCN","BMTR","VIVA","FILM","KPIG","KIJA","DMAS","BEST","DILD","APLN","LPKR","ASRI","DUTI","JRPT","MTLA","GPRA","RODA","OMRE","ELSA","RUIS","APEX","BIPI","PKPK","SICO","TINS","ZINC","CITA","DKFT","SMBR","WSBP","WTON","NRCA","SSIA","TOTL","ACST","JKON","WEGE","PPRO","ADCP","CSRA","ANJT","SGRO","PALM","BWPT","GZCO","JAWA","MAGP","STAA","LSIP","SIMP","UNSP"]

semua = []
for kode in dict.fromkeys(TICKERS):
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
        low20 = float(df["Low"].iloc[-21:-1].min())
        high20 = float(df["High"].iloc[-21:-1].max())
        lebar_range = (high20 - low20) / low20 * 100
        posisi = (close - low20) / (high20 - low20) * 100 if high20 > low20 else 0
        akum_hari = sum(1 for i in range(-5,0) if df.iloc[i]["Volume"] > avg*0.8 and df.iloc[i]["Close"] >= df.iloc[i]["Open"])

        # syarat dasar aja, biar nggak sampah banget
        if val < 3e9 or chg > 8 or chg < -5 or close < ma20:
            continue

        # SKOR 0-100
        skor = 0
        if 1.2 <= rasio <= 4: skor += 25
        elif rasio > 1: skor += 10
        if -2 <= chg <= 5: skor += 20
        if close > ma5 > ma20: skor += 20
        elif close > ma20: skor += 10
        if posisi >= 75: skor += 20
        elif posisi >= 65: skor += 12
        if lebar_range <= 25: skor += 10
        elif lebar_range <= 35: skor += 5
        skor += akum_hari  # max 5

        semua.append((skor, kode, close, chg, rasio, akum_hari, low20, high20))
    except:
        pass

semua.sort(reverse=True)
top = semua[:5]  # ambil 5 teratas, minimal pasti ada 3

for skor, kode, close, chg, rasio, akum_hari, low20, high20 in top:
    harga = round(close)
    cicil2 = round(harga * 0.972)
    cicil3 = round(harga * 0.949)
    sl = round(low20 * 0.995)
    tp1 = round(high20 * 1.08)
    tp2 = round(high20 * 1.16)
    label = "👀 SIAP TERBANG" if skor >= 75 else "👀 PANTAU"
    warna = 5763719 if skor >= 75 else 16776960
    requests.post(WEBHOOK, json={"embeds": [{
        "title": f"{label} - {kode} {harga} ({chg:+.1f}%)",
        "description": (
            f"Skor **{skor}/100** | Vol **{rasio:.1f}x** | Akum **{akum_hari} Hari**\n"
            f"Sideways **{round(low20)}-{round(high20)}** | Nempel Resist\n\n"
            f"🎯 **Cicil:** {harga} / {cicil2} / {cicil3}\n"
            f"🛑 **SL:** {sl}\n"
            f"✅ **TP1:** {tp1} | **TP2:** {tp2}"
        ),
        "color": warna
    }]})
