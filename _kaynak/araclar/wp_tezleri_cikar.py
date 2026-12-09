"""Eski WordPress "Tezler" sayfasındaki (2019'a kadar) tez tablolarını data/tezler_wp.json'a çevirir.

Satır biçimi:  E Dincel (2019, 1), "Başlık", ITU Institute …, … Program
Kullanım (site klasöründe):  python _kaynak/araclar/wp_tezleri_cikar.py
"""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "_kaynak" / "wordpress-export" / "json" / "pages-1.json"
OUT = ROOT / "data" / "tezler_wp.json"

ROW = re.compile(r"^(?P<ogr>[^\"'“”‘’(]+?)\s*(?:\((?P<yil>\d{4})(?:,\s*(?P<ay>\d+))?\))?\s*,\s*[\"'“”‘’](?P<baslik>.+?)[\"'“”‘’]\s*(?P<dil>\([^)]*\))?\s*,\s*(?P<kalan>.*)$")


def main():
    page = next(p for p in json.load(open(SRC, encoding="utf-8")) if p["slug"] == "tezler")
    soup = BeautifulSoup(page["content"]["rendered"], "html.parser")
    out = []
    for table in soup.find_all("table"):
        head = " ".join(th.get_text(" ", strip=True) for th in table.find_all("th"))
        level = "doktora" if "PhD" in head else "yuksek-lisans"
        for tr in table.find_all("tr"):
            tds = [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tr.find_all("td")]
            if len(tds) < 3:
                continue
            m = ROW.match(tds[2])
            if not m:
                out.append({"duzey": level, "yil": int(tds[1]) if tds[1].isdigit() else None,
                            "ogrenci": "", "baslik": tds[2], "program": "", "not": "", "kaynak": "Eski site (2019)"})
                continue
            kalan = m.group("kalan")
            note = ""
            n = re.search(r"\(((?:co-supervisor|eş danışman)[^)]*)\)", kalan)
            if n:
                note = n.group(1)
                kalan = kalan.replace(n.group(0), "")
            if "in Turkish" in kalan:
                kalan = kalan.replace(", in Turkish", "")
            program = re.sub(r"^(ITU Institute of Science and Technology|İTÜ Fen Bilimleri Enstitüsü),\s*", "", kalan.strip().rstrip(","))
            out.append({
                "duzey": level, "yil": int(m.group("yil") or tds[1]), "ogrenci": m.group("ogr").strip(),
                "baslik": m.group("baslik").strip(), "program": program, "not": note,
                "kaynak": "Eski site (2019)",
            })
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(len(out), Counter(t["duzey"] for t in out), sum(1 for t in out if not t["ogrenci"]), "çözümlenemeyen")


if __name__ == "__main__":
    main()
