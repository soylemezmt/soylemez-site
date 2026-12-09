"""Eski WordPress "Yayınlar" sayfasındaki (AVESİS'ten alınmış, 2017'ye kadar) tabloları
data/yayinlar_ek.json'a çevirir. guncelle_yayinlar.py bunları yalnız ORCID'de bulunmayan
eserler için kullanır.

Kullanım (site klasöründe):  python _kaynak/araclar/wp_yayinlari_cikar.py
Gereken: beautifulsoup4
"""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "_kaynak" / "wordpress-export" / "json" / "pages-1.json"
OUT = ROOT / "data" / "yayinlar_ek.json"


def name_fix(n):
    """AVESİS biçimi 'Soyad Ad İkinciAd' → 'Ad İkinciAd Soyad'."""
    n = re.sub(r"\s+", " ", n).strip()
    if "," in n:  # 'SÖYLEMEZ, MEHMET TURAN'
        s, g = [x.strip() for x in n.split(",", 1)]
        return f"{g.title()} {s.title()}"
    parts = n.split(" ")
    if len(parts) < 2:
        return n
    return " ".join(parts[1:] + parts[:1])


def cell_texts(tr):
    return [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]


def main():
    page = next(p for p in json.load(open(SRC, encoding="utf-8")) if p["slug"] == "yayinlar")
    soup = BeautifulSoup(page["content"]["rendered"], "html.parser")
    out = []
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        head = cell_texts(rows[0])
        h0 = head[0]
        for tr in rows[1:]:
            c = cell_texts(tr)
            if len(c) < 4:
                continue
            if h0.startswith("Yıl") and "Dergi" in head[1]:
                yil, dergi, yazar, baslik, endeks, dil, cilt, sayi, ilk, son = (c + [""] * 10)[:10]
                out.append({
                    "baslik": baslik, "yazarlar": [name_fix(a) for a in yazar.split(",") if a.strip()],
                    "yil": int(yil) if yil.isdigit() else None, "yayin_yeri": dergi,
                    "cilt": cilt or None, "sayi": sayi or None,
                    "sayfa": f"{ilk}-{son}" if ilk and son else (ilk or None),
                    "tur": "makale", "doi": None, "kaynak": "Eski site (AVESİS, 2017)",
                    "endeks": endeks,
                })
            elif h0.startswith("Bildiri"):
                baslik, yazar, etkinlik, dil, bas, bit = (c + [""] * 6)[:6]
                y = re.match(r"(\d{4})", bas)
                out.append({
                    "baslik": baslik, "yazarlar": [name_fix(a) for a in yazar.split(",") if a.strip()],
                    "yil": int(y.group(1)) if y else None, "yayin_yeri": etkinlik,
                    "cilt": None, "sayi": None, "sayfa": None,
                    "tur": "bildiri", "doi": None, "kaynak": "Eski site (AVESİS, 2017)",
                })
            elif h0.startswith("Yıl") and "Kitap" in head[1]:
                yil, kitap, ktur, yazar, yayinevi, bolum, ys, dil, isbn = (c + [""] * 9)[:9]
                out.append({
                    "baslik": bolum or kitap, "yazarlar": [name_fix(a) for a in yazar.split(";") if a.strip()],
                    "yil": int(yil) if yil.isdigit() else None,
                    "yayin_yeri": (kitap + ", " if bolum else "") + yayinevi,
                    "cilt": None, "sayi": None, "sayfa": None,
                    "tur": "kitap" if not bolum else "kitap-bolumu", "doi": None,
                    "isbn": isbn or None, "kaynak": "Eski site (AVESİS, 2017)",
                })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(len(out), Counter(r["tur"] for r in out))


if __name__ == "__main__":
    main()
