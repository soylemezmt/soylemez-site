# soylemez.com — Barındırma ve DNS Geçiş Yönergesi

Hazırlanma: 9 Aralık 2026 (Claude, MTS adına). Bu belgedeki hiçbir adım henüz uygulanmadı: depo GitHub'a
gönderilmedi, DNS'e dokunulmadı, Turhost'ta değişiklik yapılmadı.

---

## 1. Bugünkü durum (9.12.2026'da dışarıdan, giriş yapmadan ölçüldü)

| Konu | Bulgu | Sonuç |
|---|---|---|
| Alan adı kaydı ve DNS | Ad sunucuları **Directnic** (`ns0–ns3.directnic.com`) | DNS değişikliği Turhost'ta değil, **Directnic panelinde** yapılır |
| Web sunucusu | `soylemez.com` A kaydı → `94.199.205.225` (`srvc222.trwww.com`, Turhost paylaşımlı sunucu) | Site Turhost'ta duruyor |
| E-posta | MX → `dnic-mxfwd2.directnic.net` (Directnic e-posta yönlendirmesi), TXT `v=spf1 mx ~all` | Posta Turhost'a bağlı değil; **MX ve TXT kayıtlarına dokunulmamalı** |
| HTTPS | 443'te kendinden imzalı, süresi **29.08.2026'da dolmuş** sertifika | Tarayıcılar uyarı veriyor; site fiilen yalnız HTTP |
| Yazılım | WordPress, PHP 7.4.33 (2022'de destek dışı kaldı), WPML 3.6.3 ve eski eklentiler | Güvenlik açığı riski yüksek |
| web.itu.edu.tr/soylemezm | İTÜ sunucusu `http://soylemez.com`'a yönlendiriyor; `/eski/` alt klasörü hâlâ İTÜ'de | İTÜ tarafında değişiklik gerekmez |

## 2. Barındırma seçenekleri

Yeni site **statik** (yalnız HTML/CSS/görsel; PHP, veritabanı yok). Bu yüzden üç seçenek de teknik olarak çalışır.

| | **GitHub Pages** (öneri) | **Turhost** (mevcut hizmet) | **Cloudflare Pages** |
|---|---|---|---|
| Ücret | Ücretsiz | Mevcut yıllık hizmet bedeli sürer | Ücretsiz |
| HTTPS | Otomatik (Let's Encrypt), kendiliğinden yenilenir | Panelden Let's Encrypt/SSL açılmalı; şu an çalışmıyor, yenilemenin de izlenmesi gerekir | Otomatik |
| Yayınlama | `git push` → GitHub kendisi derleyip yayınlar | FTP ile yükleme (elle ya da hazır GitHub iş akışıyla; FTP şifresi GitHub'a gizli olarak girilir) | `git push` → otomatik |
| Yayın listesinin tazelenmesi | Ayda bir kendiliğinden (iş akışı hazır; depoda 60 gün hiç değişiklik olmazsa GitHub zamanlanmış işi durdurur, Actions sekmesinden yeniden açılır) | FTP iş akışıyla aynı şekilde mümkün | Mümkün (ek ayar) |
| DNS değişikliği | Directnic'te A ve www kayıtları değişir; MX/TXT aynı kalır | **Gerekmez** | Ad sunucularını Cloudflare'e taşımak gerekir; Directnic posta yönlendirmesi bundan etkilenebilir |
| Sunucu bakımı | Yok | Paylaşımlı sunucu Turhost'ta; PHP/WordPress kaldırılınca risk düşer | Yok |
| Hız | Küresel CDN | Türkiye'den hızlı, yurt dışında orta | En hızlı CDN |
| Geri dönüş | DNS'i eski IP'ye çevirmek yeterli | — | Ad sunucularını geri almak gerekir |
| Sınırlar | Depo ≲1 GB, aylık ~100 GB trafik (bu site ~20 MB) | Paket kotası | Cömert |

### Öneri: GitHub Pages

- HTTPS'in kendiliğinden yenilenmesi, bugünkü "sertifikası dolmuş site" sorununu kalıcı olarak çözer.
- FTP şifresi, sunucu ve PHP sürümü gibi izlenecek bir şey kalmaz; her değişiklik GitHub'da geçmişiyle saklanır.
- DNS'te yalnız web kayıtları değişir; e-posta yönlendirmesi (MX) olduğu gibi kalır. Geri dönüş tek kayıtla yapılır.
- Turhost hizmeti, geçiş oturduktan sonra tam yedek alınıp yenilenmeyebilir (masraf düşer).

**Turhost'ta kalmak isterseniz** de site hazır: `.htaccess` dosyası ve FTP iş akışı eklendi (bölüm 4). Turhost'ta
kalmanın tek gerçek artısı DNS'e hiç dokunmamaktır. Eksisi, HTTPS'i sizin panelden açıp yenilenmesini izlemeniz
ve yıllık ücreti ödemeye devam etmenizdir.

**Cloudflare Pages'i önermiyorum**, çünkü ad sunucularının taşınması gerekir. Bu da Directnic'teki posta
yönlendirmesini riske atar ve kazanç (biraz daha hız) bu site için önemsizdir.

---

## 3. Adım adım geçiş — GitHub Pages

> Depoyu GitHub'a gönderme (push) işini sizin onayınızla ben yapabilirim. DNS ve panel adımlarını sizin
> yapmanız gerekir; şifre girme ve hesap ayarlarını değiştirme işlerini ben yapmıyorum.

### 3.1 Hazırlık (DNS değişikliğinden en az 1 gün önce)

1. **Directnic paneli → soylemez.com → DNS**: Bugünkü bütün kayıtların ekran görüntüsünü alın (geri dönüş için).
2. `@` (soylemez.com) ve `www` kayıtlarının **TTL** değerini 300 saniyeye indirin. Geçiş sırasında değişiklikler
   dakikalar içinde yayılır.
3. **Turhost paneli**: WordPress'in tam yedeğini alın (dosyalar + veritabanı; cPanel'de "Yedekleme / Full Backup",
   Plesk'te "Yedekleme Yöneticisi"). Eski sitenin içeriği ve 172 görseli zaten
   `_kaynak/wordpress-export/` altına indirildi (yalnız bu bilgisayarda; depoya konmaz), ama veritabanı yedeği yalnız panelden alınabilir.

### 3.2 GitHub deposu ve ilk yayın

1. GitHub'da **herkese açık** yeni bir depo açın, örneğin `soylemez-site`. Ücretsiz hesapta Pages için depo açık
   olmalı; zaten içerik herkese açık bir web sitesi.
2. Depoyu gönderme (bunu onayınızla ben de yapabilirim). **Dikkat:** ilk gönderimde site, `static/cv/` içindeki
   CV PDF'iyle birlikte herkese açık olur. Şu an o dosya taslak CV'nin kopyası; önce son hâliyle değiştirin.

   ```powershell
   cd C:\Users\soyle\Documents\GitHub\soylemez-site
   git remote add origin https://github.com/<kullanıcı-adınız>/soylemez-site.git
   git push -u origin main
   ```

3. GitHub → depo → **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. **Actions** sekmesinde "Siteyi derle ve yayınla" iş akışının yeşil bitmesini bekleyin (1–2 dk). Site önce
   `https://<kullanıcı-adınız>.github.io/soylemez-site/` adresinde açılır. Burada kontrol edin.

### 3.3 Alan adını doğrulama (önerilir, ele geçirmeye karşı koruma)

1. GitHub → sağ üstte profil → **Settings → Pages → Add a domain** → `soylemez.com`.
2. GitHub size bir TXT kaydı verir (`_github-pages-challenge-<kullanıcı-adınız>` → rastgele bir değer).
3. Directnic DNS'e bu TXT kaydını ekleyin, GitHub'da **Verify**'a basın.

### 3.4 DNS değişikliği (Directnic)

Depo → **Settings → Pages → Custom domain** kutusuna `soylemez.com` yazıp **Save** deyin. Sonra Directnic'te:

| Tür | Ad | Değer | İşlem |
|---|---|---|---|
| A | `@` | `94.199.205.225` | **Silin** (ya da aşağıdakilerden biriyle değiştirin) |
| A | `@` | `185.199.108.153` | Ekleyin |
| A | `@` | `185.199.109.153` | Ekleyin |
| A | `@` | `185.199.110.153` | Ekleyin |
| A | `@` | `185.199.111.153` | Ekleyin |
| AAAA | `@` | `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153` | İsteğe bağlı (IPv6) |
| CNAME | `www` | `<kullanıcı-adınız>.github.io` | Ekleyin ya da değiştirin |
| MX | `@` | `dnic-mxfwd2.directnic.net` | **Dokunmayın** |
| TXT | `@` | `v=spf1 mx ~all` | **Dokunmayın** |

Directnic'te "URL forwarding / web forwarding" açıksa kapatın; A kaydıyla çakışır.

### 3.5 HTTPS ve son kontroller

1. DNS yayıldıktan sonra (genelde 5–30 dk) GitHub sertifikayı kendiliğinden alır (en çok 24 saat). Settings → Pages'te
   **Enforce HTTPS** kutusu açılınca işaretleyin.
2. Kontrol listesi:
   - `https://soylemez.com` kilit simgesiyle açılıyor; `http://soylemez.com` ve `https://www.soylemez.com` oraya yönleniyor.
   - Eski adresler yenilerine yönleniyor: `/yayinlar/`, `/tezler/` → `/ogrenciler/`, `/kon314/` → `/dersler/kon314/`,
     `/foto-galerisi/` → `/galeri/`, `/en/makaleler/` → `/en/publications/`.
   - `http://web.itu.edu.tr/soylemezm` hâlâ siteye geliyor (İTÜ yönlendirmesi).
   - Kendinize **turan@soylemez.com**'a bir deneme e-postası gönderin; yönlendirme çalışıyor olmalı.
3. Google Search Console'a `https://soylemez.com` ekleyip `https://soylemez.com/sitemap.xml`'i bildirin (isteğe bağlı).

### 3.6 WordPress'in kapatılması

1. Yeni site 2–4 hafta sorunsuz çalıştıktan sonra Turhost'taki WordPress yedeğinin bilgisayarınızda olduğundan emin olun.
2. Turhost hizmetini yenilemeyin ya da iptal edin. Başka bir sitenin veya e-postanın o hizmete bağlı olmadığını
   önce kontrol edin; MX kaydı Directnic'i gösterdiği için soylemez.com postası Turhost'a bağlı görünmüyor.

### Geri dönüş

Bir sorun olursa Directnic'te `@` A kaydını yeniden `94.199.205.225` yapmanız yeterli (TTL düşük olduğu için
dakikalar içinde eski siteye dönülür).

---

## 4. Seçenek B — Turhost'ta kalmak

1. **Turhost paneli**: WordPress tam yedeğini alın (3.1/3).
2. Panelde **SSL/TLS → Let's Encrypt** (ya da Turhost'un "Ücretsiz SSL" seçeneği) ile `soylemez.com` ve
   `www.soylemez.com` için sertifika kurun. Kendiliğinden yenilemenin açık olduğunu kontrol edin.
3. `public_html` içindeki WordPress dosyalarını **silmeden** bir klasöre taşıyın (ör. `public_html/_wordpress-eski`;
   ardından bu klasöre erişimi panelden kapatın ya da yedeği indirdikten sonra kaldırın).
4. Siteyi derleyin ve yükleyin:
   - **Elle:** `hugo --gc --minify` komutunu çalıştırın; oluşan `public` klasörünün içeriğini FTP ile `public_html`'e yükleyin.
   - **Otomatik:** `.github/workflows/yayinla-turhost-ftp.yml.devre-disi` dosyasının adındaki `.devre-disi` ekini
     kaldırın. GitHub'da Settings → Secrets → Actions altına `FTP_SUNUCU`, `FTP_KULLANICI`, `FTP_SIFRE` girin
     (bu bilgileri Turhost panelinden siz girersiniz). Bu durumda GitHub Pages iş akışını silin ya da adını değiştirin.
5. Sertifika çalışınca `public/.htaccess` (kaynağı `static/.htaccess`) içindeki üç `Rewrite` satırının başındaki
   `#` işaretini kaldırın. Böylece HTTP isteği HTTPS'e yönlenir.
6. DNS'e dokunmaya gerek yok.

---

## 5. Günlük kullanım

| İş | Ne yapılır |
|---|---|
| Yerelde önizleme | `hugo server`, ardından tarayıcıda http://localhost:1313 |
| Sayfa metnini değiştirme | `content/tr/…md` ve `content/en/…md` dosyaları (Markdown) |
| Blog yazısı ekleme | `content/tr/blog/yeni-yazi.md` (ön bilgide `title`, `date`); İngilizcesi `content/en/blog/` altına |
| Yayın listesini tazeleme | Kendiliğinden ayda bir (GitHub, 60 gün değişiklik görmeyen herkese açık depoda zamanlanmış işi duraklatır; e-postayla haber verir, Actions → "Enable workflow" ile açılır). Elle: Actions → "Run workflow" ya da `python _kaynak/araclar/guncelle_yayinlar.py`. Yeni yayın önce **ORCID**'e eklenmeli (OpenAlex de ikinci kaynak olarak taranır) |
| Tez listesi | `data/tezler_ana_kayit.json` (2021 sonrası) ve `data/tezler_wp.json` (eski site) |
| Projeler | `data/projeler.json` (`_kaynak/araclar/projeleri_derle.py` ile üretildi; elle de düzenlenebilir) |
| CV PDF'i | `static/cv/M-Turan-Soylemez-CV-EN.pdf` dosyasını yenisiyle değiştirin |
| Profil fotoğrafı | `assets/img/m-turan-soylemez.jpg` (kare kırpılır) |
| Galeri | `assets/galeri/` klasörüne JPG ekleyin; küçük boyutlar kendiliğinden üretilir |

Hugo kurulu değilse: `winget install Hugo.Hugo.Extended`.
