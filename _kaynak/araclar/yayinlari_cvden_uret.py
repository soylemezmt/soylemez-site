# -*- coding: utf-8 -*-
"""Yayın listesini güncel Europass CV'den üretir → data/yayinlar.json

Omurga: CV'nin "List of publications" ekindeki 6 kategori (kitap, kitap bölümü, uluslararası/ulusal dergi
makalesi, uluslararası/ulusal bildiri). Bilimsel raporlar (UMIST CSC Reports) CV'nin yayın sayısına
girmediği için ayrı "raporlar" anahtarına yazılır. Her CV kaydı önceki site verisiyle (ORCID/OpenAlex/Crossref, eski site) eşleştirilir:
DOI → elle verilen çeviri eşleri → başlık benzerliği (aynı türe öncelik). Eşleşen kayıttan tam yazar adları,
DOI, cilt/sayı/sayfa alınır; tür, kapsam, yıl ve başlık CV'den gelir. CV'de olmayan site kayıtları
_kaynak/yayinlar_cv_disi.json dosyasına yazılır, eşleştirme özeti _kaynak/yayin_cv_eslestirme.tsv'ye.

Kullanım (site klasöründe):
  python _kaynak/araclar/yayinlari_cvden_uret.py <Europass-CV-...-EN.docx> <önceki yayinlar.json> [ek.json ...]
Gereken: python-docx.
"""
import difflib, html, json, re, sys, unicodedata
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "yayinlar.json"
DISI = ROOT / "_kaynak" / "yayinlar_cv_disi.json"
TSV = ROOT / "_kaynak" / "yayin_cv_eslestirme.tsv"

CATS = [("Book", "kitap", None), ("Book chapters", "kitap-bolumu", None),
        ("International journal articles", "makale", "uluslararasi"),
        ("National journal articles", "makale", "ulusal"),
        ("International conference papers", "bildiri", "uluslararasi"),
        ("National conference papers (mostly in Turkish)", "bildiri", "ulusal")]
# CV başlığı (normalize) → önceki sitedeki başka dildeki başlığın normalize başı
CEVIRI = {"optimizationofcoastingpointsinamassrailtransitsystem": "raylitoplutasimasistemlerindebostagitme",
          "stabilizingconstantdiagonalcontrollersfortitosystems": "titosistemlerikararlikilansabit",
          "pandpicontrollerdesignforsystemswithunstructureduncertainty": "yapisalolmayanbelirsizligesahip"}

# CV dışı kayıtların açıklaması (kullanıcının 2026-12-10 değerlendirmesi)
NEDEN = {"stochasticrollingmotionofships": "M. Turan Söylemez'in değil, Muhittin Söylemez'in yayını (ORCID'de yanlış eşleşme)",
         "determinationofminimumrequireddamping": "M. Turan Söylemez'in değil, Muhittin Söylemez'in yayını (ORCID'de yanlış eşleşme)",
         "lgneersgstemler": "U. Yıldırım'ın 2010 yüksek lisans teziyle aynı (kopya kayıt)",
         "automaticgenerationofpetrinetsupervisorsforinterlockingdesign": "yinelenen kayıt (ELECO 2010 bildirisi listede)",
         "polynomialcontrolsystems": "yinelenen kayıt (DOI'li kayıt listede)",
         "controlofasinglelinkrobotarm": "yinelenen kayıt (CCA 2003 bildirisi listede)",
         "turkishjournalofelectricalengineeringandcomputersciencesguest": "editörlük yazısı",
         "untitled": "editörlük yazısı (TJEECS konuk editörlük)",
         "advancesincontroltheoryandapplications": "editörlük yazısı (TIMC özel sayı)"}


def nt(t):
    t = (t or "").replace("ı", "i").replace("İ", "I")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def cv_lists(path):
    cur, out = None, {}
    heads = "|".join(re.escape(k) for k, _, _ in CATS)
    for p in Document(path).paragraphs:
        t = p.text.strip()
        m = re.match(rf"^({heads}|Scientific reports|Earlier MSc theses.*?) \((\d+)\)$", t)
        if m:
            cur = m.group(1); out[cur] = []; continue
        if t.startswith("Total listed"): cur = None
        if cur and re.match(r"^\d+\. ", t): out[cur].append(re.sub(r"^\d+\. ", "", t))
    return out


def parse(raw):
    m = re.match(r'^(.*?)\s*\((\d{4})[^)]*\)\s*[.,]?\s*["“”]\s*(.+?)\s*["”“]\s*[.,]?\s*(.*)$', raw)
    au, yil, ti, rest = m.groups()
    au = [a.strip() for a in re.split(r",\s*| and | ve ", au) if a.strip()]
    doi = re.search(r"DOI:\s*(\S+?)[.,;]?(\s|$)", rest)
    isbn = re.search(r"ISBN:?\s*([0-9X-]+)", rest)
    yer = re.sub(r",?\s*DOI:\s*\S+", "", rest)
    yer = re.sub(r",?\s*ISBN:?\s*[0-9X-]+", "", yer).strip(" .,")
    return dict(yazarlar=au, yil=int(yil), baslik=ti.strip(" .,“”\""), yayin_yeri=yer,
                doi=doi.group(1).lower() if doi else None, isbn=isbn.group(1) if isbn else None)


def tam_adlar(ad):
    return ad and all("," not in a and a != "IEEE" and not a.isupper() for a in ad)


def yazarlar(cv_ad, site_ad):
    """Yazar listesi ve sırası CV'den; site kaydında aynı kişi açıkça bulunursa adın açık yazılışı alınır.
    Eşleşme: CV adının son sözcüğü site adının sözcüklerinden biri, CV'deki öteki sözcüklerin baş harfleri de
    site adının öteki sözcüklerinin baş harfleri arasında olmalı (ör. "İ Mutlu" ≠ "Alhan Mutlu")."""
    if not tam_adlar(site_ad):
        return cv_ad
    sonuc = []
    for a in cv_ad:
        at = [nt(x) for x in a.replace(".", " ").split() if nt(x)]
        bul = a
        for b in site_ad:
            bt = [nt(x) for x in b.replace(".", " ").split() if nt(x)]
            if at and at[-1] in bt and len(at[-1]) > 1:
                kalan = list(bt); kalan.remove(at[-1])
                if all(any(k.startswith(x[0]) for k in kalan) for x in at[:-1]) and len(bt) >= len(at):
                    bul = b; break
        sonuc.append(bul)
    return sonuc


def onceki_kaynak(s):
    """Havuz kaydının kaynağı, başındaki eski özgeçmiş etiketi atılarak."""
    return re.sub(r"^Özgeçmiş [0-9-]+( \+ )?", "", s["kaynak"]) if s else ""


def main():
    cv = cv_lists(sys.argv[1])
    m = re.search(r"(\d{4})(\d{2})(\d{2})", Path(sys.argv[1]).name)  # CV sürüm tarihi dosya adından
    cvtarih = f"{m[1]}-{m[2]}-{m[3]}"
    cvad = re.sub(r"-(EN|TR)$", "", Path(sys.argv[1]).stem)
    kaynak_cv = f"Özgeçmiş {cvtarih}"
    havuzlar = [json.load(open(f, encoding="utf-8")) for f in sys.argv[2:]]
    havuzlar = [h["yayinlar"] if isinstance(h, dict) else h for h in havuzlar]
    site = havuzlar[0]
    kayit = []
    for kat, tur, kap in CATS:
        for i, raw in enumerate(cv[kat]):
            p = parse(raw); p.update(kat=kat, tur=tur, kapsam=kap, sira=i, raw=raw, n=nt(p["baslik"]))
            kayit.append(p)

    def esle(havuz, adaylar, kullanilan):
        pairs = []
        for ci in adaylar:
            c = kayit[ci]
            for j, s in enumerate(havuz):
                if j in kullanilan: continue
                sn = nt(s["baslik"])
                if c["doi"] and s.get("doi") and c["doi"] == s["doi"].lower(): r = 2.0
                elif c["n"] in CEVIRI and sn.startswith(CEVIRI[c["n"]]): r = 1.5
                elif sn == c["n"]: r = 1.0
                else:
                    r = difflib.SequenceMatcher(None, c["n"], sn).ratio()
                    a, b = sorted([c["n"], sn], key=len)
                    if len(a) >= 30 and b.startswith(a): r = max(r, 0.95)
                    if s.get("yil") and abs(c["yil"] - s["yil"]) > 1: r -= 0.05
                if s.get("tur") == c["tur"]: r += 0.01
                if r >= 0.93: pairs.append((r, ci, j))
        sonuc = {}
        for r, ci, j in sorted(pairs, key=lambda x: -x[0]):
            if ci in sonuc or j in kullanilan: continue
            sonuc[ci] = (j, r); kullanilan.add(j)
        return sonuc

    site_kul = set()
    es = {ci: (0, j, r) for ci, (j, r) in esle(site, range(len(kayit)), site_kul).items()}
    for hi, h in enumerate(havuzlar[1:], 1):
        for ci, (j, r) in esle(h, [ci for ci in range(len(kayit)) if ci not in es], set()).items():
            es[ci] = (hi, j, r)

    yay, tsv = [], ["kategori\tcv_sira\tyil\tbaslik_cv\teslesme\tskor\tbaslik_site\ttur_site\tdoi"]
    for ci, c in enumerate(kayit):
        s = None
        if ci in es:
            hi, j, r = es[ci]; s = havuzlar[hi][j]
        ad = yazarlar(c["yazarlar"], s.get("yazarlar") if s else None)
        yer = c["yayin_yeri"]
        if s and s.get("yayin_yeri") and "AVESIS" not in s["yayin_yeri"]:
            # künye ayrıntısı (cilt/sayfa) yalnız CV'de varsa CV'deki yayın yeri yazısı kullanılır
            if s.get("cilt") or s.get("sayfa") or not re.search(r"\bpp?\b|\d+\(\d+\)|, \d+,", c["yayin_yeri"]):
                yer = s["yayin_yeri"]
        e = dict(baslik=c["baslik"], yazarlar=ad, yil=c["yil"], yayin_yeri=yer,
                 cilt=s.get("cilt") if s and yer != c["yayin_yeri"] else None,
                 sayi=s.get("sayi") if s and yer != c["yayin_yeri"] else None,
                 sayfa=s.get("sayfa") if s and yer != c["yayin_yeri"] else None,
                 tur=c["tur"], kapsam=c["kapsam"],
                 doi=((s.get("doi") if s else None) or c["doi"] or None),
                 kaynak=" + ".join(x for x in (kaynak_cv, onceki_kaynak(s)) if x))
        if e["doi"]: e["doi"] = e["doi"].lower()
        for f in ("baslik", "yayin_yeri"):
            if e[f]: e[f] = html.unescape(e[f])
        isbn = (s.get("isbn") if s else None) or c["isbn"]
        if isbn: e["isbn"] = isbn
        if s and s.get("endeks"): e["endeks"] = s["endeks"]
        e["_k"] = (CATS.index(next(x for x in CATS if x[0] == c["kat"])), c["sira"])
        yay.append(e)
        tsv.append("\t".join(map(str, [c["kat"], c["sira"] + 1, c["yil"], c["baslik"],
                                        ("site" if ci in es and es[ci][0] == 0 else "ek-dosya" if ci in es else "YOK"),
                                        round(es[ci][2], 2) if ci in es else "",
                                        s["baslik"] if s else "", s.get("tur", "") if s else "", e["doi"] or ""])))
    yay.sort(key=lambda e: (-e["yil"], e["_k"]))
    for e in yay: del e["_k"]
    # Bilimsel raporlar (UMIST CSC Reports): CV'deki gibi ayrı listelenir, yayın sayısına girmez
    rap = []
    for raw in cv.get("Scientific reports", []):
        p = parse(raw)
        rap.append(dict(baslik=p["baslik"], yazarlar=p["yazarlar"], yil=p["yil"], yayin_yeri=p["yayin_yeri"].replace("--", "–"),
                        cilt=None, sayi=None, sayfa=None, tur="rapor", kapsam=None, doi=None,
                        kaynak=kaynak_cv))
    rap_n = {nt(r["baslik"]) for r in rap}
    def neden(s):
        n = nt(s["baslik"])
        if n in rap_n: return "özgeçmişte bilimsel rapor"
        for bas, ned in NEDEN.items():
            if n.startswith(bas): return ned
        return "özgeçmişte yok"
    disi = [dict(s, neden=neden(s)) for j, s in enumerate(site) if j not in site_kul]

    from collections import Counter
    say = Counter((e["tur"], e["kapsam"]) for e in yay)
    meta = dict(uretim_tarihi=cvtarih, kaynak_cv=cvad,
                toplam=len(yay), sayilar={f"{t}{'-' + k if k else ''}": n for (t, k), n in say.items()},
                not_tr="Bu liste güncel özgeçmişimdeki yayın listesinden üretilmiştir; DOI ve künye ayrıntıları ORCID, OpenAlex ve Crossref kayıtlarından tamamlanmıştır.",
                not_en="This list is generated from the publication list of my current CV; DOIs and bibliographic details are completed from ORCID, OpenAlex and Crossref records.")
    OUT.write_text(json.dumps(dict(meta=meta, yayinlar=yay, raporlar=rap), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    DISI.write_text(json.dumps(disi, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    TSV.write_text("\n".join(tsv) + "\n", encoding="utf-8")
    print(len(yay), dict(say), "rapor", len(rap), "eşleşen", len(es), "(site", sum(1 for v in es.values() if v[0] == 0), ") cv-dışı", len(disi))


if __name__ == "__main__":
    main()
