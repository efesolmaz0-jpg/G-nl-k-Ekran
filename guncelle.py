"""Yeni haberleri çeker ve haberler.json arşivine ekler (hiçbir haberi silmez)."""
import json, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

# (kategori, Google Haberler araması, her güncellemede en fazla haber sayısı)
ARAMALAR = [
    ("oyun", "oyun dünyası video oyunu", 15),
    ("film", "sinema film vizyon", 15),
    ("teknoloji", 'elektronik mühendisliği OR robotik OR "yarı iletken" OR çip', 10),
    ("teknoloji", "mühendislik teknoloji OR savunma sanayi OR enerji teknolojisi", 8),
    ("teknoloji", "teknoloji", 5),
    # Yabancı (İngilizce) kaynaklar: son değer "en"
    ("oyun", "video games", 8, "en"),
    ("film", "movies cinema", 8, "en"),
    ("teknoloji", 'electronics engineering OR robotics OR semiconductor', 10, "en"),
    ("teknoloji", "technology", 4, "en"),
    ("spor", 'soccer OR "Premier League" OR "Champions League" OR "La Liga" OR basketball OR tennis OR volleyball -NFL -"American football" -quarterback', 15, "en"),
    ("spor", "spor futbol OR basketbol OR voleybol", 6),
    ("dovus", 'UFC OR MMA OR boxing OR kickboxing', 15, "en"),
    ("dovus", 'UFC OR boks OR "kick boks" OR güreş', 6),
    ("motor", 'Formula 1 OR MotoGP OR WRC OR WEC OR motorsport', 15, "en"),
    ("motor", 'Formula 1 OR MotoGP OR "motor sporları" OR ralli', 6),
]

BOLGE = {"tr": "&hl=tr&gl=TR&ceid=TR:tr", "en": "&hl=en-US&gl=US&ceid=US:en"}

def cek(sorgu, dil):
    url = ("https://news.google.com/rss/search?q="
           + urllib.parse.quote(sorgu + " when:1d") + BOLGE[dil])
    istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(istek, timeout=30) as cevap:
        return ET.fromstring(cevap.read()).findall("./channel/item")

try:
    with open("haberler.json", encoding="utf-8") as f:
        arsiv = json.load(f)
except FileNotFoundError:
    arsiv = []

gorulen = {h["baslik"] for h in arsiv}
eklenen = basarili = 0
for kategori, sorgu, adet, *dil in ARAMALAR:
    try:
        ogeler = cek(sorgu, dil[0] if dil else "tr")
        basarili += 1
    except Exception as hata:
        print(kategori, "alınamadı:", hata)
        continue
    yeni = 0
    for o in ogeler:
        baslik = o.findtext("title", "")
        if not baslik or baslik in gorulen or yeni >= adet:
            continue
        gorulen.add(baslik)
        arsiv.append({
            "baslik": baslik,
            "link": o.findtext("link", ""),
            "kaynak": o.findtext("source", ""),
            "tarih": parsedate_to_datetime(o.findtext("pubDate")).isoformat(),
            "kategori": kategori,
        })
        yeni += 1
    eklenen += yeni

if not basarili:
    raise SystemExit("Hiçbir kategori alınamadı.")
arsiv.sort(key=lambda h: h["tarih"], reverse=True)
with open("haberler.json", "w", encoding="utf-8") as f:
    json.dump(arsiv, f, ensure_ascii=False, indent=1)
print(eklenen, "yeni haber eklendi.")
