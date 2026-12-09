"""Yayın listesini ORCID'den alıp Crossref ile zenginleştirir → data/yayinlar.json

Elle yayın girilmez. Kaynaklar:
  1. ORCID genel API (pub.orcid.org) — ORCID kaydındaki bütün eserler
  2. OpenAlex (api.openalex.org) — ORCID'e girilmemiş eserler (DOI ya da başlıkla ORCID'dekiler elenir)
  3. Crossref (api.crossref.org) — DOI'si olan eserlerin yazar/dergi/cilt/sayfa bilgisi
  4. data/yayinlar_ana_kayit.json — Ana Kayıt §5'te olup yukarıdakilerde bulunmayanlar (elle aktarıldı)
  5. data/yayinlar_ek.json — eski WordPress yayın sayfasındaki (AVESİS, 2017) eserler
     (`wp_yayinlari_cikar.py` ile çıkarıldı)
  Elenen tekrarlar _kaynak/yayin_eleme_kaydi.tsv dosyasına yazılır.

Kullanım (site klasöründe):  python _kaynak/araclar/guncelle_yayinlar.py
Gereken: Python 3.9+ (yalnız standart kütüphane).
"""
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ORCID = "0000-0002-7600-0707"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "yayinlar.json"
EKLER = [ROOT / "data" / "yayinlar_ana_kayit.json", ROOT / "data" / "yayinlar_ek.json"]
LOG = ROOT / "_kaynak" / "yayin_eleme_kaydi.tsv"
OPENALEX = "A5059955311"
CACHE = ROOT / "_kaynak" / "onbellek"
UA = "soylemez-site-yayin-guncelleyici/1.0 (static site build script)"


def get_json(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


ORCID_TYPE = {
    "journal-article": "makale",
    "conference-paper": "bildiri",
    "book-chapter": "kitap-bolumu",
    "book": "kitap",
    "edited-book": "kitap",
    "dissertation-thesis": "tez",
    "patent": "patent",
}
OA_TYPE = {
    "article": "makale",
    "conference-paper": "bildiri",
    "book-chapter": "kitap-bolumu",
    "book": "kitap",
}
CR_TYPE = {
    "journal-article": "makale",
    "proceedings-article": "bildiri",
    "book-chapter": "kitap-bolumu",
    "book": "kitap",
    "monograph": "kitap",
    "posted-content": "diger",
}


def crossref(doi):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / ("crossref_" + re.sub(r"[^A-Za-z0-9._-]", "_", doi) + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    d = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    msg = d.get("message") if d else None
    f.write_text(json.dumps(msg, ensure_ascii=False), encoding="utf-8")
    time.sleep(0.2)
    return msg


def from_crossref(m):
    authors = []
    for a in m.get("author", []) or []:
        name = " ".join(x for x in [a.get("given"), a.get("family")] if x) or a.get("name", "")
        authors.append(name)
    year = None
    for k in ("published-print", "published-online", "issued", "created"):
        dp = (m.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            year = dp[0][0]
            break
    venue = (m.get("container-title") or [""])[0]
    if not venue and m.get("event"):
        venue = m["event"].get("name", "")
    return {
        "baslik": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (m.get("title") or [""])[0])).strip(),
        "yazarlar": authors,
        "yil": year,
        "yayin_yeri": venue,
        "cilt": m.get("volume"),
        "sayi": m.get("issue"),
        "sayfa": m.get("page"),
        "tur": CR_TYPE.get(m.get("type"), "diger"),
    }


def main():
    summary = get_json(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    if not summary:
        sys.exit("ORCID'e ulaşılamadı")
    items = []
    by_title = {}
    dropped = []
    for g in summary.get("group", []):
        ws = g["work-summary"][0]
        title = ws["title"]["title"]["value"]
        doi = None
        for eid in (ws.get("external-ids") or {}).get("external-id", []):
            if eid["external-id-type"] == "doi":
                doi = eid["external-id-value"].strip().lower()
                doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
                break
        if not doi:  # grubun diğer kayıtlarında DOI olabilir
            for ws2 in g["work-summary"][1:]:
                for eid in (ws2.get("external-ids") or {}).get("external-id", []):
                    if eid["external-id-type"] == "doi":
                        doi = eid["external-id-value"].strip().lower()
                        break
        pd = ws.get("publication-date") or {}
        rec = {
            "baslik": title,
            "yazarlar": [],
            "yil": int(pd["year"]["value"]) if pd.get("year") else None,
            "yayin_yeri": (ws.get("journal-title") or {}).get("value", ""),
            "cilt": None,
            "sayi": None,
            "sayfa": None,
            "tur": ORCID_TYPE.get(ws.get("type"), "diger"),
            "doi": doi,
            "kaynak": "ORCID",
        }
        if doi:
            m = crossref(doi)
            if m:
                cr = from_crossref(m)
                for k, v in cr.items():
                    if v and (k != "tur" or rec["tur"] == "diger"):
                        if k == "yil" and rec["yil"]:
                            continue  # ORCID yılı öncelikli
                        rec[k] = v
                rec["kaynak"] = "ORCID+Crossref"
        if not rec["yazarlar"]:  # DOI yoksa ORCID ayrıntı kaydından yazarları al
            det = get_json(f"https://pub.orcid.org/v3.0/{ORCID}/work/{ws['put-code']}")
            if det:
                for c in ((det.get("contributors") or {}).get("contributor") or []):
                    n = (c.get("credit-name") or {}).get("value")
                    if n:
                        rec["yazarlar"].append(n)
            time.sleep(0.1)
        key = norm_title(rec["baslik"])
        if key in by_title:  # ORCID'de aynı başlık iki kez (ör. dergi + bildiri girişi): DOI'li olan kalsın
            prev = by_title[key]
            dropped.append(("ORCID-ayni-baslik", rec["yil"], rec["baslik"]))
            if rec["doi"] and not prev["doi"]:
                items[items.index(prev)] = rec
                by_title[key] = rec
            continue
        by_title[key] = rec
        items.append(rec)

    n_orcid = len(items)
    dois = {r["doi"] for r in items if r["doi"]}

    def is_dup(rec):
        key = norm_title(rec["baslik"])
        if not key:
            return True
        if rec.get("doi") and rec["doi"] in dois:
            return True
        # yazım farkı olan aynı eseri (ör. 'Stabililisig' / 'stabilising') de ele
        for s in by_title:
            if s == key or difflib.SequenceMatcher(None, key, s).ratio() >= 0.9:
                return True
        return False

    def add(rec, why):
        if is_dup(rec):
            dropped.append((why, rec.get("yil"), rec["baslik"]))
            return False
        by_title[norm_title(rec["baslik"])] = rec
        if rec.get("doi"):
            dois.add(rec["doi"])
        items.append(rec)
        return True

    # 2) OpenAlex: ORCID'e girilmemiş eserler (çoğu 2021 sonrası)
    n_oa = 0
    oa = get_json(f"https://api.openalex.org/works?filter=author.id:{OPENALEX}&per-page=200"
                  "&select=id,doi,title,publication_year,type,primary_location,authorships,biblio")
    for w in (oa or {}).get("results", []):
        if w.get("type") in ("book-review", "editorial", "conference-abstract", "erratum", "paratext"):
            continue
        doi = (w.get("doi") or "").lower().replace("https://doi.org/", "") or None
        src = ((w.get("primary_location") or {}).get("source") or {})
        bib = w.get("biblio") or {}
        rec = {
            "baslik": re.sub(r"<[^>]+>", "", w.get("title") or "").strip(),
            "yazarlar": [a["author"]["display_name"] for a in w.get("authorships", [])],
            "yil": w.get("publication_year"),
            "yayin_yeri": src.get("display_name") or "",
            "cilt": bib.get("volume"), "sayi": bib.get("issue"),
            "sayfa": "-".join(x for x in [bib.get("first_page"), bib.get("last_page")] if x) or None,
            "tur": OA_TYPE.get(w.get("type"), "diger"),
            "doi": doi, "kaynak": "OpenAlex",
        }
        if doi and is_dup(rec):
            continue
        if doi:
            m = crossref(doi)
            if m:
                cr = from_crossref(m)
                for k, v in cr.items():
                    if v and k != "yil":
                        rec[k] = v
                rec["kaynak"] = "OpenAlex+Crossref"
        if add(rec, "OpenAlex-tekrar"):
            n_oa += 1

    # 3) Elle derlenmiş ekler: eski site (AVESİS 2017) ve Ana Kayıt §5
    n_ek = 0
    for f in EKLER:
        if f.exists():
            for rec in json.loads(f.read_text(encoding="utf-8")):
                if add(rec, "ek-tekrar:" + f.name):
                    n_ek += 1

    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(f"{a}\t{b}\t{c}" for a, b, c in dropped) + "\n", encoding="utf-8")

    items.sort(key=lambda r: (-(r["yil"] or 0), r["baslik"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        "uretim_tarihi": time.strftime("%Y-%m-%d"),
        "orcid": ORCID,
        "orcid_eser": n_orcid,
        "openalex_eser": n_oa,
        "ek_eser": n_ek,
        "toplam": len(items),
    }
    OUT.write_text(json.dumps({"meta": meta, "yayinlar": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(meta)
    print(Counter(r["tur"] for r in items))


if __name__ == "__main__":
    main()
