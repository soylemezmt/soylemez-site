"""Eski WordPress sayfalarını temizlenmiş Markdown'a çevirir.

- WPBakery (Visual Composer) kısa kodları ([vc_row] …) atılır.
- Metin Markdown'a çevrilir; tablolar okunaklı kalsın diye sadeleştirilmiş HTML olarak bırakılır
  (Hugo bunları olduğu gibi gösterir).
- soylemez.com/wp-content/uploads/… görsel bağlantıları /wp-content/uploads/… olarak bırakılır
  (static/wp-content/uploads altına kopyalananlar çalışır).

Kullanım (site klasöründe):  python _kaynak/araclar/wp_sayfalari_aktar.py
Çıktı: _kaynak/wordpress-export/md/<dil>-<slug>.md  (gözden geçirip content/ altına alınır)
Gereken: beautifulsoup4, markdownify
"""
import html
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup, Comment
from markdownify import markdownify

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "_kaynak" / "wordpress-export" / "json"
OUT = ROOT / "_kaynak" / "wordpress-export" / "md"
KEEP_ATTR = {"href", "src", "colspan", "rowspan", "alt", "title"}


def clean_html(h):
    h = re.sub(r"\[/?vc_[^\]]*\]", "", h)
    h = re.sub(r"<(script|style)[\s\S]*?</\1>", "", h)
    soup = BeautifulSoup(h, "html.parser")
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in soup.find_all(True):
        for a in list(t.attrs):
            if a not in KEEP_ATTR:
                del t.attrs[a]
        if t.name in ("span", "font"):
            t.unwrap()
    for img in soup.find_all("img"):
        if img.get("src", "").startswith("data:"):
            img.decompose()
    return soup


def absolutize(text):
    text = re.sub(r"https?://(www\.)?soylemez\.com/wp-content/", "/wp-content/", text)
    return text


def convert(h):
    soup = clean_html(h)
    tables = []
    for i, tb in enumerate(soup.find_all("table")):
        for p in tb.find_all("p"):
            p.unwrap()
        tables.append(str(tb))
        tb.replace_with(f"TABLOYERI{i}X")
    md = markdownify(str(soup), heading_style="ATX", bullets="-")
    for i, t in enumerate(tables):
        t = re.sub(r"\n\s*\n", "\n", t)
        # Eski sayfalarda <ul> olmadan yazılmış <li>'ler iç içe geçiyor: satır başı + tire yap
        t = re.sub(r"\s*<li>\s*", "<br/>– ", t).replace("</li>", "")
        t = re.sub(r"</?ul>", "", t)
        md = md.replace(f"TABLOYERI{i}X", "\n\n" + t + "\n\n")
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return absolutize(md)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f, lang in [("pages-1.json", "tr"), ("pages-en.json", "en"), ("posts-1.json", "yazi")]:
        for p in json.load(open(SRC / f, encoding="utf-8")):
            title = html.unescape(p["title"]["rendered"])
            body = convert(p["content"]["rendered"])
            head = f"<!-- kaynak: {p['link']} · son değişiklik {p['modified'][:10]} -->\n# {title}\n\n"
            (OUT / f"{lang}-{p['slug']}.md").write_text(head + body, encoding="utf-8")
            print(lang, p["slug"], len(body))


if __name__ == "__main__":
    main()
