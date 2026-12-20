import os, re, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from collections import defaultdict
import requests

WEBHOOK = os.getenv("DISCORD_WEBHOOK_NEWS")  # secret di GitHub
WIB = timezone(timedelta(hours=7))

# ===== KATA KUNCI KATALIS =====
KATEGORI = [
    ("🔥", "BACKDOOR / PENGENDALI BARU", ["backdoor listing", "pengendali baru", "ambil alih pengendali"]),
    ("🏗️", "AKUISISI / MERGER", ["akuisisi", "merger", "ambil alih"]),
    ("💰", "PRIVATE PLACEMENT / RIGHTS ISSUE", ["private placement", "rights issue", "hmetd"]),
    ("📝", "KONTRAK GEDE / PROYEK", ["dapat kontrak", "kontrak baru", "menangkan kontrak", "proyek baru", "kerja sama strategis"]),
    ("🛒", "BUYBACK / TENDER OFFER", ["buyback", "tender offer"]),
    ("🚀", "LABA / DIVIDEN JUMBO", ["laba melonjak", "laba naik", "dividen jumbo"]),
]

QUERIES = [
    "backdoor listing saham BEI",
    "akuisisi saham emiten BEI",
    "private placement saham BEI",
    "rights issue saham BEI",
    "emiten dapat kontrak baru",
    "pengendali baru saham BEI",
    "buyback saham emiten",
]

def waktu_lalu(hari):
    if hari == 0: return "hari ini"
    if hari == 1: return "kemarin"
    return f"{hari} hari lalu"

def judul_pendek(judul):
    # buang nama media di belakang, potong biar simpel
    judul = re.sub(r"\s+-\s+[^-]+$", "", judul).strip()
    return judul[:85] + ("..." if len(judul) > 85 else "")

def ambil_berita():
    hasil, seen = [], set()
    batas = datetime.now(timezone.utc) - timedelta(days=14)

    for q in QUERIES:
        url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(q + " when:14d") + "&hl=id&gl=ID&ceid=ID:id"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            root = ET.fromstring(urllib.request.urlopen(req, timeout=15).read())
        except Exception as e:
            print("Gagal ambil:", q, e)
            continue

        for item in root.findall(".//item"):
            judul = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            try:
                tgl = parsedate_to_datetime(item.findtext("pubDate", ""))
            except:
                continue
            if tgl < batas:
                continue

            kunci = judul_pendek(judul).lower()
            if kunci in seen:
                continue
            seen.add(kunci)

            icon = nama_kat = None
            skor = 0
            for ic, nama, keywords in KATEGORI:
                if any(kw in judul.lower() for kw in keywords):
                    icon, nama_kat = ic, nama
                    skor += 20
                    break
            if not icon:
                continue

            umur = (datetime.now(timezone.utc) - tgl).days
            skor += max(0, 14 - umur)  # makin baru makin atas

            m = re.search(r"\(([A-Z]{4})\)", judul)
            ticker = m.group(1) if m else "BEI"
            sumber = judul.rsplit(" - ", 1)[-1] if " - " in judul else "News"

            hasil.append({
                "icon": icon, "kat": nama_kat, "ticker": ticker,
                "judul": judul_pendek(judul), "link": link,
                "sumber": sumber, "umur": umur, "skor": skor,
            })

    hasil.sort(key=lambda x: x["skor"], reverse=True)
    return hasil[:10]  # maksimal 10, minimal target 5

def kirim_discord(berita):
    now = datetime.now(WIB)
    
    desc = f"🔥 **{len(berita)} katalis penting** • 14 hari terakhir\n"
    desc += "━━━━━━━━━━━━━━━━━━━━\n\n"

    grup = defaultdict(list)
    for b in berita:
        grup[(b["icon"], b["kat"])].append(b)

    for (icon, kat), items in grup.items():
        desc += f"{icon} **{kat}**\n"
        for b in items:
            bintang = "⭐⭐⭐" if b["umur"] <= 2 else "⭐⭐" if b["umur"] <= 7 else "⭐"
            desc += f"**{b['ticker']}** ━ {b['judul']}\n"
            desc += f"└ {bintang} 🕐 {waktu_lalu(b['umur'])} • {b['sumber']} [🔗 Baca]({b['link']})\n"
        desc += "\n"

    desc += "━━━━━━━━━━━━━━━━━━━━\n"
    desc += "⚠️ *Katalis judul berita, bukan sinyal beli. Cek dulu ya min.*"

    embed = {
        "title": f"📰 KATALIS & BERITA — {now.strftime('%d %b %Y')}",
        "description": desc[:4096],
        "color": 0x00B0F4,  # biru kayak screeningan
        "footer": {"text": "🤖 News Bot • Backdoor • Akuisisi • Private Placement • Kontrak"},
        "timestamp": now.isoformat()
    }

    r = requests.post(WEBHOOK, json={"embeds": [embed]})
    print("Status Discord:", r.status_code, "| Berita:", len(berita))

if __name__ == "__main__":
    if not WEBHOOK:
        print("❌ WEBHOOK_NEWS belum diisi di Secrets GitHub!")
    else:
        berita = ambil_berita()
        print(f"Dapet {len(berita)} berita")
        for b in berita:
            print(b["icon"], b["ticker"], "-", b["judul"])
        kirim_discord(berita)
