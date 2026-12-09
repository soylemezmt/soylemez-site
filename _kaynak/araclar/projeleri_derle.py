"""Proje listesini derler → data/projeler.json

1. Eski WordPress "Proje ve Danışmanlıklar" sayfası (2002–2018)
2. Ana Kayıt (2026-12-09 Ozgecmis Karsilastirma ve Ana Kayit.md) §6'daki 2015 sonrası projeler

Kullanım (site klasöründe):  python _kaynak/araclar/projeleri_derle.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MD = ROOT / "_kaynak" / "wordpress-export" / "md" / "tr-projeler.md"
OUT = ROOT / "data" / "projeler.json"

# Ana Kayıt §6 — metinden aynen alındı (rol ve tarih aralığı orada yazdığı gibi)
ANA_KAYIT = [
    ("HISIMDAS: Hızlı ve Enerji Verimli Sürüş İçin Mobil Dijital Asistan Sistemi", "2024–", "TÜBİTAK", "yürütücü"),
    ("Parametrik Belirsiz Sistemler için Düşük Derece Dayanıklı Kontrolörlerin Performansının Geliştirilmesi", "2020–2025", "İTÜ BAP", "yürütücü"),
    ("DC Cer Gücü Sistemi Koruma Parametrelerinin Belirlenmesi için Kısa Devre Analiz Yöntemi", "2021–2023", "Özel kuruluş", "yürütücü"),
    ("ERTMS/DTYS Araçüstü Frenleme Eğrisi Algoritması Tasarımı", "2021–2023", "Özel kuruluş", "yürütücü"),
    ("Araçüstü Otomatik Tren İşletimi Hız Kontrol Algoritması Tasarımı", "2020–2022", "", "yürütücü"),
    ("Raylı Sistem İşletme Simülasyonu Projesi", "2020–2021", "", "yürütücü"),
    ("Çok Etmenli Sistemlerin Ulaşım Uygulaması", "2019–2024", "İTÜ BAP", "yürütücü"),
    ("E5000 Elektrikli Lokomotif Geliştirilmesi", "2017–2021", "TÜBİTAK 1007", "danışman"),
    ("Demiryolu Araç Altyapı Yeni Nesil Güvenli Haberleşme Sistemleri (TÜBİTAK 1140093)", "2015–", "TÜBİTAK", "danışman"),
]


def main():
    text = MD.read_text(encoding="utf-8")
    items = []
    for block in re.split(r"\n- ### ", "\n" + text.split("\n", 2)[2])[1:]:
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        title = lines[0]
        meta = lines[1] if len(lines) > 1 else ""
        desc = " ".join(lines[2:])
        m = re.match(r"^(\d{4}(?:\s*-\s*\d{4})?-?)\s*(.*)$", meta)
        years, sponsor = (m.group(1), m.group(2)) if m else ("", meta)
        if title.isupper():  # Python Türkçe İ/ı'yı bilmez; elle düzeltilmiş başlık
            title = {"RAYLI SİSTEM ARAÇLARININ ELEKTRİK TAHRİK SİSTEMLERİNİN DAYANIKLI KONTROLÜ":
                     "Raylı Sistem Araçlarının Elektrik Tahrik Sistemlerinin Dayanıklı Kontrolü"}.get(title, title)
        if desc.startswith("This could be"):
            desc = ""  # eski sitedeki yer tutucu metin
        items.append({"baslik": title, "yillar": years.replace(" ", "").replace("-", "–"),
                      "destekci": sponsor, "rol": "", "aciklama": desc, "kaynak": "Eski site (2018)"})
    old_titles = {i["baslik"].lower()[:25] for i in items}
    new = []
    for t, y, s, r in ANA_KAYIT:
        if t.lower()[:25] in old_titles:
            continue
        new.append({"baslik": t, "yillar": y, "destekci": s, "rol": r, "aciklama": "",
                    "kaynak": "Ana Kayıt §6 (YÖK24, İTÜ Akademi)"})
    allp = new + items
    OUT.write_text(json.dumps(allp, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(new), "yeni +", len(items), "eski")


if __name__ == "__main__":
    main()
