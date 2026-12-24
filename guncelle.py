"""Yeni haberleri çeker ve haberler.json arşivine ekler (hiçbir haberi silmez)."""
import json, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

# Kategori -> Google Haberler arama sözcüğü
KATEGORILER = {
    "oyun": "oyun dünyası video oyunu",
    "film": "sinema film vizyon",
    "teknoloji": "teknoloji",
}

def cek(sorgu):
    url = ("https://news.google.com/rss/search?q="
           + urllib.parse.quote(sorgu + " when:1d") + "&hl=tr&gl=TR&ceid=TR:tr")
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
for kategori, sorgu in KATEGORILER.items():
    try:
        ogeler = cek(sorgu)
        basarili += 1
    except Exception as hata:
        print(kategori, "alınamadı:", hata)
        continue
    yeni = 0
    for o in ogeler:
        baslik = o.findtext("title", "")
        if not baslik or baslik in gorulen or yeni >= 15:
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
