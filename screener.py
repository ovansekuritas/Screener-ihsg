import os, requests, yfinance as yf
WEBHOOK=os.environ["DISCORD_WEBHOOK"]
TICKERS=["ADRO","BBCA","BBRI","BMRI","BBNI","TLKM","ASII","UNVR","ICBP","INDF","KLBF","ANTM","MDKA","INCO","PGAS","PTBA","ITMG","HRUM","BRMS","GOTO","AMMN","BREN","CUAN","PANI","BRPT","TPIA","ESSA","MEDC","AKRA","ERAA","ACES","MAPI","SIDO","MYOR","CPIN","JPFA","SMGR","INTP","WIKA","ADHI","PTPP","JSMR","EXCL","ISAT","TOWR","MTEL","ARTO","BRIS","BSSR","MPMX","BUMI","DEWA","ENRG","RAJA","NCKL","MBMA","AMRT","LSIP","AALI","TAPG","DSNG","SMRA","CTRA","BSDE","PWON","AUTO","UNTR","PGEO","ADMR","INDY","BYAN","WIFI","DATA","MLPT"]
def kirim(p): requests.post(WEBHOOK,json={"content":p[:1900]})
hasil=[]
for kode in TICKERS:
    try:
        df=yf.Ticker(kode+".JK").history(period="2mo")
        if len(df)<25: continue
        h,k=df.iloc[-1],df.iloc[-2]
        close,vol=h["Close"],h["Volume"]
        avg=df["Volume"].iloc[-21:-1].mean()
        ma5=df["Close"].iloc[-5:].mean()
        val=close*vol
        rasio=vol/avg if avg else 0
        if rasio>=4 and close>ma5 and val>5e9 and close>k["High"]:
            chg=(close-k["Close"])/k["Close"]*100
            low20,high20=df["Low"].iloc[-20:].min(),df["High"].iloc[-20:].max()
            posisi=(close-low20)/(high20-low20)*100 if high20>low20 else 0
            hasil.append((rasio,kode,chg,vol,val,close,k["High"],low20,high20,posisi))
    except: pass
hasil.sort(reverse=True)
if not hasil:
    kirim("🔍 **Screener Swing**\nBelum ada volume >=4x + breakout saat ini min. Santai dulu.")
for i,(rasio,kode,chg,vol,val,close,hk,low20,high20,posisi) in enumerate(hasil[:10],1):
    kirim(f"🟢 **RANK {i} - BREAKOUT | {kode} [V]**\n\n**Sinyal**\nChg: **{chg:+.2f}%** | Vol {vol/100000:.1f} Ribu Lot (**{rasio:.2f}x Avg20**) | Value {val/1e9:.2f} M | Close {close:,.0f} | High Kemarin {hk:,.0f}\n\n📐 **Range 20 Hari:** {low20:,.0f} - {high20:,.0f}\nClose di **{posisi:.0f}%** range\n\n✅ Volume meledak {rasio:.2f}x\n✅ Jebol High Kemarin\n✅ Di atas MA5\n\n🎯 **Entry**\n1️⃣ HAKA: **{close:,.0f}** (Max {close*1.03:,.0f})\n2️⃣ Retest: **{hk:,.0f}**\n3️⃣ Cicil: **{hk:,.0f}** (20%) + **{hk*0.98:,.0f}** (80%)")
