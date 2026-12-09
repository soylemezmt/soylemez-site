"""Taşınan (WordPress'ten çevrilen) ders, tez konuları ve blog sayfalarını content/ altına yerleştirir.

Her sayfaya ön bilgi (front matter) ekler; eski adresler `aliases` ile yeni adrese yönlenir.
Kullanım (site klasöründe):  python _kaynak/araclar/tasinan_sayfalari_yerlestir.py
Var olan bir content dosyasının üzerine YAZMAZ (elle düzenlenmiş sayfayı korumak için).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MD = ROOT / "_kaynak" / "wordpress-export" / "md"

# (kaynak md, hedef, başlık, translationKey, aliases, ağırlık, ek front matter)
PAGES = [
    ("tr-kon314.md", "tr/dersler/kon314.md", "KON 314 – Kontrol Sistem Tasarımı", "kon314", ["/kon314/"], 1, ""),
    ("tr-kon314e.md", "tr/dersler/kon314e.md", "KON 314E – Control System Design", "kon314e", ["/kon314e/"], 2, ""),
    ("tr-kon411.md", "tr/dersler/kon411.md", "KON 411 – Kontrol Laboratuvarı", "kon411", ["/kon411/", "/kontrol-laboratuvari-kon-411/"], 3, ""),
    ("tr-kom501e.md", "tr/dersler/kom501e.md", "KOM 501E – Control of Systems with Parameter Uncertainties", "kom501e", ["/kom501e/"], 4, ""),
    ("tr-kom604e.md", "tr/dersler/kom604e.md", "KOM 604E – Robust Control Systems", "kom604e", ["/kom604e/"], 5, ""),
    ("en-kon314.md", "en/teaching/kon314.md", "KON 314 – Kontrol Sistem Tasarımı (in Turkish)", "kon314", ["/kon314/"], 1, ""),
    ("en-kon314e.md", "en/teaching/kon314e.md", "KON 314E – Control System Design", "kon314e", ["/kon314e/"], 2, ""),
    ("en-kon411e.md", "en/teaching/kon411e.md", "KON 411E – Control Laboratory", "kon411", ["/kon411e/"], 3, ""),
    ("en-kom501e.md", "en/teaching/kom501e.md", "KOM 501E – Control of Systems with Parameter Uncertainties", "kom501e", ["/kom501e/"], 4, ""),
    ("en-kom604e.md", "en/teaching/kom604e.md", "KOM 604E – Robust Control Systems", "kom604e", ["/kom604e/"], 5, ""),
    ("tr-tez-konulari.md", "tr/tez-konulari.md", "Tez Konuları", "tez-konulari", [], 0, ""),
    ("en-thesis-subject.md", "en/thesis-topics.md", "Thesis Topics", "tez-konulari", ["/thesis-subject/"], 0, ""),
    # Eski blog yazıları (fıkralar) — yayımlanıp yayımlanmayacağına kullanıcı karar verecek: taslak
    ("yazi-karadeniz-fikralari.md", "tr/blog/karadeniz-fikralari.md", "Karadeniz Fıkraları", "", ["/karadeniz-fikralari/"], 0, "draft: true\ndate: 2018-01-05\n"),
    ("yazi-nasreddin-hoca.md", "tr/blog/nasreddin-hoca.md", "Nasreddin Hoca", "", ["/nasreddin-hoca/"], 0, "draft: true\ndate: 2018-01-05\n"),
    ("yazi-diger-fikralar.md", "tr/blog/diger-fikralar.md", "Diğer Fıkralar", "", ["/diger-fikralar/"], 0, "draft: true\ndate: 2018-01-05\n"),
]


def main():
    for src, dst, title, key, aliases, weight, extra in PAGES:
        text = (MD / src).read_text(encoding="utf-8")
        src_line = text.split("\n", 1)[0]
        body = re.sub(r"^<!--.*?-->\n# .*?\n", "", text, count=1, flags=re.S).strip() + "\n"
        fm = f'---\ntitle: "{title}"\n'
        if key:
            fm += f'translationKey: "{key}"\n'
        if aliases:
            fm += "aliases: [" + ", ".join(f'"{a}"' for a in aliases) + "]\n"
        if weight:
            fm += f"weight: {weight}\n"
        fm += extra + "---\n" + src_line + "\n\n"
        out = ROOT / "content" / dst
        if out.exists():
            print("var, atlandı:", dst)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(fm + body, encoding="utf-8")
        print("yazıldı:", dst)


if __name__ == "__main__":
    main()
