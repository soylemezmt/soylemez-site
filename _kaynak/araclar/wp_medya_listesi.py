"""WordPress dışa aktarımındaki (REST JSON) bütün wp-content/uploads bağlantılarını listeler.

Kullanım: python wp_medya_listesi.py <json klasörü> <çıktı.txt>
Küçük boyutlu kopyaları (…-150x150.jpg gibi) atar, asıl dosyayı tutar.
"""
import glob
import json
import re
import sys
from urllib.parse import unquote

src, out = sys.argv[1], sys.argv[2]
pat = re.compile(r'https?://(?:www\.)?soylemez\.com/wp-content/uploads/[^"\'\s<>)\]]+', re.I)
urls = set()
for f in glob.glob(src + '/*.json'):
    data = json.load(open(f, encoding='utf-8'))
    text = json.dumps(data, ensure_ascii=False)
    text = text.replace('\\/', '/')
    for m in pat.finditer(text):
        u = m.group(0).rstrip('\\,.')
        u = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', u)
        urls.add(u)
urls = sorted(urls)
open(out, 'w', encoding='utf-8').write('\n'.join(urls) + '\n')
print(len(urls), 'adres')
