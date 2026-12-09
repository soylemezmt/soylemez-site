"""eski_ilgi_aktar.py ciktisindan (Markdown) Hugo blog yazilarini olusturur.

Kullanim:  python eski_ilgi_yazilari_olustur.py <eski_ilgi_aktar_cikti_klasoru>

Mevcut bir yazinin uzerine yazmaz (once eskisini 'Onceki surum' klasorune tasiyin).
Kaynak: https://web.itu.edu.tr/soylemezm/eski/Interest/  (Ibrahim Okur'un "Black-Sea Anecdotes"
derlemesi baska bir yazarin eseri oldugu icin tasinmaz, blog sayfasindan baglanti verilir.)
"""
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
ESKI = "https://web.itu.edu.tr/soylemezm/eski/Interest/"

YAZILAR = [
    # (dil, kaynak, hedef ad, baslik, aciklama, agirlik, takma adlar, ozel islem)
    ("tr", "karadeniz", "karadeniz-fikralari", "Karadeniz Fıkraları", "Temel, Dursun ve Fadime", 1,
     ["/karadeniz-fikralari/"], None),
    ("tr", "nasreddin_hoca", "nasreddin-hoca", "Nasreddin Hoca", "Kazın ayağı", 2,
     ["/nasreddin-hoca/"], "baslik"),
    ("tr", "genel", "diger-fikralar", "Diğer Fıkralar", "Yöneticiler, mühendisler, pilotlar …", 3,
     ["/diger-fikralar/"], None),
    ("tr", "read-think", "dusunduren-hikayeler", "Düşündüren Hikâyeler",
     "Paranın alamadığı, beş ders, cırcır böceği, yaralar, yaban kazları", 4, [], "baslik"),
    ("tr", "ozlu_sozler", "ozlu-sozler", "Özlü Sözler", "Topladığım sözler", 5, [], "soz"),
    ("tr", "siir", "siir", "Şiir", "Eğer · Otuz Beş Yaş", 6, [], None),
    ("en", "general", "jokes", "Jokes", "Engineers, politicians, programmers and others", 1, [], None),
    ("en", "simple", "short-jokes", "Short Jokes", "One-liners and control-tower talk", 2, [], None),
    ("en", "sayings", "ive-learned", "I've Learned", "Sayings", 3, [], "learned"),
    ("en", "short_stories", "short-stories", "Short Stories", "Love · If you gotta go, start early", 4, [],
     "baslik"),
    ("en", "revenge", "the-revenge", "The Revenge", "A short story I wrote", 5, [], "revenge"),
]

BUYUK = re.compile(r"^[^a-zçğıöşü]{2,45}$")


def buyuk_baslik(p: str) -> bool:
    harf = [c for c in p if c.isalpha()]
    return bool(harf) and len(harf) >= 3 and BUYUK.match(p) is not None and "\n" not in p


def baslik_duzelt(t: str) -> str:
    turkce = "İ" in t or any(c in t for c in "ĞŞÇÖÜ")
    t = t.strip(" .-")
    kucuk = (t.replace("I", "ı").replace("İ", "i") if "İ" in t else t).lower()
    return " ".join(("İ" if (k[0] == "i" and "İ" in t) else k[0].upper()) + k[1:]
                    for k in kucuk.split() if k)


def islem_baslik(md: str) -> str:
    out = []
    for p in md.split("\n\n"):
        s = p.strip()
        if buyuk_baslik(s) and not s.startswith("##"):
            out.append("## " + baslik_duzelt(s))
        else:
            out.append(p)
    return "\n\n".join(out)


def islem_soz(md: str) -> str:
    """Soz + ayri satirdaki yazar adi -> soz ve altinda '— Yazar'."""
    paras = [p.strip() for p in md.split("\n\n") if p.strip()]
    out = []
    for p in paras:
        yazar = (out and len(p) <= 40 and not p.startswith("-") and not p.endswith((".", "!", "?", ",")))
        if yazar and not out[-1].startswith("—") and "\n" not in out[-1] and len(out[-1]) > 40:
            ad = p.strip("- ").strip()
            out[-1] = out[-1] + "  \n*— " + ad + "*"
        else:
            out.append(p)
    # son bolumdeki (yazari belirtilmemis) manzum parca tek blokta kalsin
    sonuc = []
    for p in out:
        p = re.sub(r"^-\s*", "", p)
        sonuc.append(p)
    return "\n\n".join(sonuc)


def islem_learned(md: str) -> str:
    paras = [p.strip() for p in md.split("\n\n") if p.strip()]
    bloklar = []
    for p in paras:
        if p.lower().startswith("i've learned") or not bloklar:
            bloklar.append(p)
        else:
            bloklar[-1] += "  \n" + p
    return "\n\n".join(re.sub(r"^I've learned-\s*", "**I've learned —** ", b) for b in bloklar)


def islem_revenge(md: str) -> str:
    md = re.sub(r"^## .*\n+", "", md)  # baslik + 'by M. T. Soylemez' sayfa basliginda
    return "*by Mehmet Turan Söylemez*\n\n" + md


def main():
    kaynak = Path(sys.argv[1])
    for dil, ad, hedef, baslik, aciklama, agirlik, takma, islem in YAZILAR:
        md = (kaynak / f"{ad}.md").read_text(encoding="utf-8").strip()
        if islem == "baslik":
            md = islem_baslik(md)
        elif islem == "soz":
            md = islem_soz(md)
        elif islem == "learned":
            md = islem_learned(md)
        elif islem == "revenge":
            md = islem_revenge(md)
        if ad == "nasreddin_hoca" and not md.startswith("##"):
            md = "## Kazın Ayağı\n\n" + md
        url = ESKI + ad.replace("read-think", "read&think") + ".htm"
        on = ["---", f'title: "{baslik}"', f'description: "{aciklama}"', f"weight: {agirlik}",
              "koleksiyon: true"]
        if takma:
            on.append("aliases: [" + ", ".join(f'"{a}"' for a in takma) + "]")
        on += ["---", f"<!-- kaynak: {url} -->", ""]
        yol = KOK / "content" / dil / "blog" / f"{hedef}.md"
        if yol.exists():
            print("ATLANDI (var):", yol)
            continue
        yol.write_text("\n".join(on) + md + "\n", encoding="utf-8")
        print("yazildi:", yol.relative_to(KOK))


if __name__ == "__main__":
    main()
