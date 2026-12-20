import os, requests, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

WEBHOOK = os.environ["DISCORD_WEBHOOK_NEWS"]

# saham yang dipantau beritanya, ganti sesukamu
WATCHLIST = ["ADRO","MPMX","BSSR","BBCA","BBRI","ANTM","MDKA","BRMS","BUMI","DEWA","RAJA","TAXI","GOTO","ENRG","AMMN","TLKM","ASII","UNTR","ITMG","INCO"]

POSITIF = ["dividen","laba naik","buyback","akuisisi","kontrak","ekspansi","rights issue","rekomendasi beli","target harga"]
NEGATIF = ["suspensi","uma","laba turun","rugi","denda","pailit","delisting","gagal bayar"]

def cek_news(kode):
    q = urllib.parse.quote(f"saham {kode}")
    url = f"https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id"
    r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
    root = ET.fromstring(r.content)
    hasil = []
    batas = datetime.now(timezone.utc) - timedelta(hours=48)  # cuma berita 2 jam terakhir biar nggak ngulang
    for item in root.findall(".//item")[:1]:
        judul = item.find("title").text
        link = item.find("link").text
        tgl = parsedate_to_datetime(item.find("pubDate").text)
        if tgl < batas: continue
        hasil.append((judul, link))
    return hasil

ada = 0
for kode in WATCHLIST:
    try:
        for judul, link in cek_news(kode):
            j = judul.lower()
            if any(k in j for k in NEGATIF):
                warna, ikon = 15548997, "🔴"  # merah
            elif any(k in j for k in POSITIF):
                warna, ikon = 5763719, "🟢"   # hijau
            else:
                warna, ikon = 3447003, "🔵"   # biru biasa
            embed = {
                "title": f"{ikon} {kode} — News",
                "description": f"**{judul}**\n\n[Baca beritanya]({link})",
                "color": warna,
                "footer": {"text": f"News VS · {datetime.now().strftime('%Y-%m-%d %H:%M')} WIB"}
            }
            requests.post(WEBHOOK, json={"embeds": [embed]})
            ada += 1
    except Exception as e:
        print(kode, e)

print("News terkirim:", ada)
