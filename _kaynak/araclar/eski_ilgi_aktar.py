"""Eski ev sayfasindaki (web.itu.edu.tr/soylemezm/eski/Interest/) yazilari Markdown'a cevirir.

Kullanim:  python eski_ilgi_aktar.py <indirilen_htm_klasoru> <cikti_klasoru>

FrontPage sayfalaridir: karakter kodlamasi windows-1254 (Ingilizce sayfalar 1252, ikisi bu sayfalarda
ayni sonucu verir). Basliklar ya tablo satirinin ilk hucresinde, ya <h3> ya da tek basina kalin bir
paragraftir. Metindeki elle kirilmis satirlar (FrontPage'in sardigi satirlar) birlestirilir, <br> ve
<p> korunur. Yalniz okur, mevcut hicbir dosyanin uzerine yazmaz.
"""
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

BLOK = {"p", "div", "center", "h1", "h2", "h3", "h4", "table", "tr", "li", "ul", "ol", "blockquote"}
CUMLE_SONU = tuple('.!?:;"\'”’…)»')


def oku(yol: Path) -> BeautifulSoup:
    metin = yol.read_bytes().decode("windows-1254", errors="replace")
    metin = re.sub(r"<script.*?</script>", "", metin, flags=re.S | re.I)
    return BeautifulSoup(metin, "html.parser")


def icerik_koku(s: BeautifulSoup):
    """Sayfa basligini (h1/h2) ve ondan sonraki ogeleri dondurur; ust gezinme menusu atlanir."""
    for nav in s.find_all(string=re.compile(r"webbot")):
        pass
    h = s.find(["h1", "h2"])
    return h


def satir_metni(dugum) -> str:
    """Dugumun metni: <br> -> \n, <p>/blok -> \n\n, ham satir sonu -> bosluk."""
    parcalar = []

    def gez(d):
        if isinstance(d, NavigableString):
            if d.__class__.__name__ in ("Comment", "Doctype"):
                return
            parcalar.append(re.sub(r"\s+", " ", str(d).replace("\xa0", " ")))
            return
        if not isinstance(d, Tag):
            return
        if d.name == "br":
            parcalar.append("\n")
            return
        if d.name in ("img", "script", "style"):
            return
        blok = d.name in BLOK
        if blok:
            parcalar.append("\n\n")
        kalin = d.name in ("b", "strong")
        for c in d.children:
            gez(c)
        if blok:
            parcalar.append("\n\n")

    gez(dugum)
    t = "".join(parcalar)
    t = re.sub(r"[ \t]*\n[ \t]*", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def paragraflari_onar(metin: str) -> str:
    """FrontPage'in yanlis yerde boldugu paragraflari birlestirir (cumle bitmemis + kucuk harfle devam)."""
    paras = [p.strip() for p in metin.split("\n\n") if p.strip()]
    sonuc = []
    for p in paras:
        if (sonuc and not sonuc[-1].endswith(CUMLE_SONU) and p[:1].islower()
                and not p.startswith(("-", "–"))):
            sonuc[-1] = sonuc[-1] + " " + p
        else:
            sonuc.append(p)
    # satir ici: cumle ortasinda kirilan satirlari da birlestir
    out = []
    for p in sonuc:
        satirlar = p.split("\n")
        birlesik = [satirlar[0]]
        for s in satirlar[1:]:
            onceki = birlesik[-1]
            if (s[:1].islower() and not onceki.endswith(CUMLE_SONU)
                    and not s.startswith(("-", "–"))):
                birlesik[-1] = onceki + " " + s
            else:
                birlesik.append(s)
        out.append("  \n".join(x.strip() for x in birlesik))
    return "\n\n".join(out)


def baslik_mi(p_dugum) -> bool:
    """Tek basina kalin ve kisa (buyuk harfli) bir paragraf baslik sayilir."""
    t = p_dugum.get_text(" ", strip=True).replace("\xa0", " ").strip()
    if not t or len(t) > 60:
        return False
    kalin = p_dugum.find(["b", "strong"])
    if not kalin:
        return False
    if kalin.get_text(" ", strip=True).replace("\xa0", " ").strip() != t:
        return False
    harfler = [c for c in t if c.isalpha()]
    return bool(harfler) and sum(c.isupper() for c in harfler) / len(harfler) > 0.8


def baslik_duzelt(t: str) -> str:
    """BUYUK HARFLI basligi ilk harfleri buyuk yazar. Kaynak noktali I (İ) kullaniyorsa Turkce kurala gore."""
    t = re.sub(r"\s+", " ", t.replace(" ", " ")).strip()
    turkce = "İ" in t
    kucuk = (t.replace("I", "ı").replace("İ", "i") if turkce else t).lower()
    kelimeler = []
    for k in kucuk.split(" "):
        if not k:
            continue
        ilk = "İ" if (k[0] == "i" and turkce) else k[0].upper()
        kelimeler.append(ilk + k[1:])
    return " ".join(kelimeler)


def tablo_bolumleri(s: BeautifulSoup):
    """Baslik | metin bicimindeki tablo satirlarini (baslik, metin) olarak dondurur."""
    bolumler = []
    for tr in s.find_all("tr"):
        tdler = tr.find_all("td", recursive=False)
        if len(tdler) != 2:
            continue
        b = tdler[0].get_text(" ", strip=True).replace("\xa0", " ").strip()
        m = satir_metni(tdler[1])
        if not m:
            continue
        bolumler.append((b, m))
    return bolumler


def akis_bolumleri(kok):
    """Tablo olmayan sayfalar: baslik paragraflarina gore bol."""
    bolumler = []
    baslik, govde = None, []
    ogeler = kok.find_all(["p", "h3", "h4"]) if kok else []
    for o in ogeler:
        if o.find_parent(["p", "h3", "h4"]):
            continue
        if o.name in ("h3", "h4") or baslik_mi(o):
            if baslik is not None or govde:
                bolumler.append((baslik or "", "\n\n".join(govde)))
            baslik, govde = o.get_text(" ", strip=True), []
        else:
            t = satir_metni(o)
            if t:
                govde.append(t)
    if baslik is not None or govde:
        bolumler.append((baslik or "", "\n\n".join(govde)))
    return bolumler


def markdown(bolumler, baslik_bicimle=True) -> str:
    out = []
    for b, m in bolumler:
        if b:
            out.append("## " + (baslik_duzelt(b) if baslik_bicimle else b.strip()))
        out.append(paragraflari_onar(m))
    return "\n\n".join(x for x in out if x.strip()) + "\n"


def main():
    kaynak, hedef = Path(sys.argv[1]), Path(sys.argv[2])
    hedef.mkdir(parents=True, exist_ok=True)
    for yol in sorted(kaynak.glob("*.htm")):
        s = oku(yol)
        # FrontPage ust gezinme satiri ve sayfa basligi
        for nob in s.find_all("nobr"):
            ust = nob.find_parent("p")
            if ust:
                ust.decompose()
        for h in s.find_all(["h1", "h2"]):
            h.decompose()
        bol = tablo_bolumleri(s)
        if len(bol) < 2:
            govde = s.body
            bol = akis_bolumleri(govde)
            # ust menu ve sayfa basligini at
            bol = [(b, m) for b, m in bol if not m.startswith("[")]
        (hedef / (yol.stem.replace("&", "-") + ".md")).write_text(markdown(bol), encoding="utf-8")
        print(yol.name, len(bol), "bolum")


if __name__ == "__main__":
    main()
