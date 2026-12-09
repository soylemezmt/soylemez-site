# soylemez.com

Prof. Dr. M. Turan Söylemez'in kişisel akademik sitesi. [Hugo](https://gohugo.io) ile üretilen statik, iki dilli
(TR varsayılan, EN `/en/`) site; WordPress'in yerine geçer.

- Barındırma ve DNS geçişi: [YAYIN-VE-DNS-YONERGESI.md](YAYIN-VE-DNS-YONERGESI.md)
- Yayından önce karar bekleyen konular: [ACIK-SORULAR.md](ACIK-SORULAR.md)

## Yapı

| Klasör | İçerik |
|---|---|
| `content/tr`, `content/en` | Sayfalar (Markdown). Eş sayfalar `translationKey` ile bağlanır |
| `data/yayinlar.json` | Yayın listesi; **elle düzenlenmez**, `_kaynak/araclar/guncelle_yayinlar.py` üretir (ORCID → OpenAlex → Crossref → ekler; elenen tekrarlar `_kaynak/yayin_eleme_kaydi.tsv`) |
| `data/yayinlar_ana_kayit.json`, `data/yayinlar_ek.json` | Hiçbir veri tabanında olmayan eserler: Ana Kayıt §5'ten ve eski sitenin AVESİS tablosundan (2017) |
| `data/tezler_*.json`, `data/projeler.json` | Tezler ve projeler |
| `data/profiller.json` | Alt bilgideki ve schema.org `sameAs` içindeki profil bağlantıları |
| `layouts/` | Şablonlar (tema yok, bakım için yalın tutuldu) |
| `assets/` | CSS, profil fotoğrafı, galeri fotoğrafları (Hugo küçültür, WebP'ye çevirir) |
| `static/` | Olduğu gibi kopyalanan dosyalar (CV PDF, favicon, `.htaccess`) |
| `_kaynak/wordpress-export/` | Eski sitenin dışa aktarımı: REST JSON, Markdown'a çevrilmiş sayfalar, medya — **yalnız yerelde**, depoya konmaz (`.gitignore`) |
| `_kaynak/araclar/` | Taşıma ve veri üretme betikleri |

## Komutlar

```powershell
hugo server                                   # yerel önizleme: http://localhost:1313
hugo --gc --minify                            # public/ klasörüne derle
python _kaynak/araclar/guncelle_yayinlar.py   # yayın listesini ORCID/OpenAlex/Crossref'ten tazele
```

SEO: her sayfada `canonical`, `hreflang` (tr/en/x-default) ve Open Graph etiketleri var. Ana sayfada schema.org
`Person` (JSON-LD; ORCID, Scopus, ResearcherID ve `sameAs` profilleri) bulunur. Ayrıca `sitemap.xml` ve
`robots.txt` üretilir. Eski WordPress adresleri `aliases` ile yeni adreslere yönlenir.
