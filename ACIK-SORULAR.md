# Yayından önce kararınızı bekleyen konular

Site, kaynaklar arasındaki çelişkileri kendisi çözmeden kurulmuştur. Biyografiler bugünkü siteden (10/2025)
**aynen** taşındı. Aşağıdakiler sizin onayınızı ya da bilginizi bekliyor.

## A. İçerikte çelişkiler (Ana Kayıt'ta da işaretli)

1. **Sayılar biyografide tutarsız.** TR: "1 kitap, 28 dergi makalesi, 150+ bildiri; 8 doktora, 45+ YL".
   EN: "150+ makale; 10 doktora, ~60 YL". İTÜ Akademi: 11 doktora, 52 YL. Yayınlar sayfasında bugün 75 dergi
   makalesi ve 143 bildiri listeleniyor (ORCID + OpenAlex + eski site + Ana Kayıt, tekrarlar elenmiş; ulusal ve
   indekslenmeyen yayınlar dahil). Öğrenciler sayfasında 11 doktora ve 49 YL var.
   → Biyografideki sayılar güncellensin mi, yoksa sayı vermeyelim mi?
2. **IFAC TC 9.x:** TR biyografi "TC 9.2, 2009–2012", EN biyografi "TC 9.3, 2011–2013". Hangisi doğru?
3. **Tarihler TR ve EN biyografide farklı:** Elektrik Müh. Böl. Bşk. Yrd. (2002–2008 / 2003–2008), Kontrol Müh. Böl.
   Bşk. Yrd. (2008–2010 / 2008–2013), Shift2Rail Bilimsel Komite (2015–2023 / 2016–2023). CV sayfası her dilde kendi
   biyografisini izliyor.
4. **Tezler:** Ersin Atabay tezi (EU25 "2020, tamamlandı", YÖK24 "devam ediyor") listede yok. Canevi ve Akyol
   doktoraları İTÜ Akademi'ye göre tamamlanmış diye listelendi. 2019–2021 arası bitmiş YL tezleri eksik:
   Akademi 52 diyor, sitede 49 var. Ünal, Sulak, Solak ve Kaya tezlerinin yalnız konusu biliniyor (Akademi özeti); sitede "Konu:" diye gösteriliyor.
   Çiftcioğlu tezinin başlığı Ana Kayıt'ta kısaltılmış ("On the trail of west–east signalling interoperability: …");
   sitede Türkçe konu özetiyle duruyor. Bu beş tezin tam başlıkları lazım.
5. **Projeler:** HISIM/İTÜ'nün 2021 sonrası endüstriyel projeleri listede yok (Ana Kayıt §6: "listeyi sizden
   almam gerekiyor").
6. **Bölüm adı:** Ana sayfada "Kontrol ve Otomasyon Mühendisliği Bölüm Başkanı (2024–)" yazıyor (10/2025
   biyografisi ve İTÜ Akademi). EU25 ve YÖK24 "Robotik ve Otonom Sistemler Müh." diyor.

## B. Taşıma kararları (değiştirmek isterseniz kolay)

7. **Eski CV sayfasındaki kişisel bilgiler** (doğum yeri, medeni hâl, lise, TOEFL/KPDS puanları, eski programlama
   dilleri listesi) yeni CV sayfasına **alınmadı**. Metni `_kaynak/wordpress-export/md/tr-cv.md` içinde duruyor.
8. **Blog** (10.12.2026) eski ev sayfasının "Interests" bölümünden dolduruldu ve yayında: TR'de Karadeniz Fıkraları,
   Nasreddin Hoca, Diğer Fıkralar, Düşündüren Hikâyeler, Özlü Sözler, Şiir; EN'de Jokes, Short Jokes, I've Learned,
   Short Stories ve kendi öykünüz The Revenge. Metinler eskisi gibi bırakıldı (bir kısmı Türkçe karaktersiz yazılmış;
   yalnız başlıklar düzeltildi). Alınmayanlar: Cahit Sıtkı Tarancı'nın "Otuz Beş Yaş" şiiri (telif süresi 1.1.2027'de
   doluyor) ve İbrahim Okur'un "Black-Sea Anecdotes" derlemesi (başka yazarın eseri; EN blogdan eski sayfaya bağlantı
   var). TR blogun giriş paragrafı eski İngilizce metninizin benim çevirim, gözden geçirin. Eski WordPress
   taslakları `_kaynak/Önceki sürüm 2026-12-09 blog taslakları/` klasöründe. Boş "Kontrol Mühendisliği Nedir?"
   yazısı taşınmadı.
9. **Eski "Görevler" sayfası** (2016–2017 tarihli, "Aktif" yazan bitmiş görevlerle) taşınmadı. CV sayfasındaki
   görev listesi 10/2025 biyografisinden üretildi. `/gorevler/` adresi CV sayfasına yönleniyor.
10. Ana sayfadaki **logo ızgarası** (İTÜ, IEEE, IFAC … logoları) yerine yalın bir bağlantı satırı kondu. Eski bağlantılardan
    shift2rail.org, cedm.itu.edu.tr ve fbe.itu.edu.tr çıkarıldı (kurumlar adını değiştirdi). Çalışmayan TOK (`/tr`, `/en`),
    EEF ve IEEE VTS standart bağlantıları çalışan adreslerle değiştirildi. ResearchGate, LinkedIn ve İTÜ Research
    bağlantıları bot korumasıyla açılmadığı için doğrulanamadı (eski siteden / Ana Kayıt'tan alındı).
11. **Yeni yazdığım kısa metinler** (gözden geçirin): Araştırma sayfasının giriş paragrafı, Projeler sayfasındaki
    HISIM paragrafı ve ana sayfadaki tek cümlelik tanıtım (`lead`). EN ilgi alanlarındaki "Modelling and Simulation
    of Multiagent Systems" maddesini, TR'deki karşılığına uyması için "…of Railway Systems" yaptım.
12. **Profil fotoğrafı** 2011 tarihli (eski siteden). Yenisi varsa `assets/img/m-turan-soylemez.jpg`'nin yerine konabilir.
13. **CV PDF'i** şu an `Europass-CV-20261209-Söylemez-EN-TASLAK.pdf`'in kopyası. Son hâli hazır olunca
    `static/cv/M-Turan-Soylemez-CV-EN.pdf` değiştirilmeli.
14. **Ders sayfaları** eski siteden olduğu gibi taşındı (KON 314: 2026 Bahar, KOM 501E: 2026 Güz ders planları).
    Her dönem başında bu Markdown dosyaları güncellenmeli.
15. **Google Scholar profili yok.** Footer'daki eski "Scholar arama" bağlantısı kaldırıldı. Profil açılırsa
    `data/profiller.json`'a eklenir.

16b. **Yayın listesi** ORCID'de olmayan 2021–2024 eserlerinin çoğunu OpenAlex'ten alıyor. ORCID kaydınızı
    tamamlamanız (OpenAlex/Crossref'ten içe aktarma) listeyi daha güvenilir kılar. TOK 2022/2023 bildirileri
    (Ana Kayıt: "7 bildiri, tam liste YÖKSİS'ten alınacak") hiçbir açık kaynakta bulunamadı.

16c. **Menü** eski sitedeki gibi alt menülü: Araştırma ▸ Projeler, Yayınlar, Öğrenciler ve Tezler, Tez Konuları;
    Dersler ▸ dersler + RSM 511E; Blog ▸ yazılar; sonda "Eski Ev Sayfam". Eski sitedeki "Görevler" menüde yok (CV'ye
    yönleniyor).

## C. Barındırma

16. GitHub Pages mi, Turhost mu? (Karşılaştırma ve öneri: `YAYIN-VE-DNS-YONERGESI.md`.)

## D. Yeni tasarım (10.12.2026, "Geri Besleme")

17. **Görev hattı** (`data/gorevler.json`) TR biyografideki tarihleri kullanıyor; 2. ve 3. maddedeki farklar
    çözülünce bu dosya da düzeltilmeli. Shift2Rail için 2015 alındı (EN biyografide 2016).
18. **Ana sayfadaki "Kısaca" paragrafları ve öne çıkanlar** (TR/EN, `content/*/_index.md` başındaki alanlar)
    benim kısaltmalarım; gözden geçirin. Tez sayıları TR (8 doktora, 45+ YL) ve EN (10 doktora, ~60 YL)
    biyografide farklı olduğu için öne çıkanlara konmadı.
19. **Yazı tipi** (Archivo) şimdilik Google Fonts'tan yükleniyor. İsterseniz yazı tipi dosyası indirilip siteye
    gömülür (dış bağlantı kalmaz, KVKK/GDPR açısından daha temiz).
20. **github.io alt adresi:** İçerikteki "/" ile başlayan bazı bağlantılar (favicon, birkaç blog/ders bağlantısı,
    EN CV PDF'i) yalnız `soylemezmt.github.io/soylemez-site/` adresinde kırık; soylemez.com kök adreste
    yayınlanınca düzelir.
21. **IFAC TC 7.4 başkanlığı (Ağustos 2026–)** sitede işlendi (ana sayfa, biyografi, CV sayfası, görev hattı).
    2026-12-10: CV PDF'i (`static/cv/M-Turan-Soylemez-CV-EN.pdf`) yeni Europass CV ile değiştirildi (TC 7.4
    başkanlığı, yeni alt başlık, 11 doktora / 56 YL, 245 yayın); dosya adı aynı kaldı. Eski PDF
    `_kaynak/Önceki sürüm/` klasöründe (depoya eklenmedi).
22. **Yayın sayısı farkı:** biyografi ve CV 245 yayın diyor; Yayınlar sayfası `data/yayinlar.json`'dan 225
    kayıt listeliyor (75 makale, 143 bildiri…). Liste CV ile eşitlenince fark kapanır.
23. **Arama motorları ve yapay zekâ indekslemesi (2026-12-10):** ad biçimleri ve konu terimleri `data/kimlik.json`'da;
    JSON-LD (ProfilePage + Person), anasayfa başlığı, Araştırma/Projeler metinleri ve `llms.txt` bunları kullanıyor.
    Kök-göreli bağlantılar (madde 20) bağlantı işleyicisi ve `relURL` ile düzeltildi. `robots.txt` ve `llms.txt`
    yalnız alan adının kökünde okunur: soylemez.com bu siteye geçince etkili olur. Sizin yapmanız gerekenler:
    Google Search Console ve Bing Webmaster'da siteyi doğrulayıp site haritasını göndermek; ORCID, Scopus,
    İTÜ Akademi, LinkedIn, ResearchGate profillerinde web sitesi olarak soylemez.com'u göstermek.
24. **Site–CV eşitlemesi (2026-12-10, Europass CV TR/EN):** CV sayfaları, biyografiler, görev hattı, projeler
    (67: 19 Ar-Ge + 48 seçilmiş endüstriyel, TR/EN) ve tezler (11 doktora, 56 YL) CV'ye göre güncellendi. Eski
    `projeler.json` ve `tezler_ana_kayit.json` `_kaynak/Önceki sürüm/` klasöründe. Açık kalanlar:
    - Yayınlar sayfası hâlâ ORCID tabanlı 225 kayıt (sınıflama da farklı: 75 makale / 143 bildiri); CV 245
      (47 makale / 194 bildiri). Eşitleme ayrı bir iş.
      → 2026-12-10 yapıldı: CV'ye CoDIT 2014 ve ACATTA 2013 bildirileri eklendi; site ve CV artık 247 yayın
      (47 makale / 196 bildiri). Ayrıntı: `_kaynak/2026-12-10 yayin karsilastirma raporu.md`.
    - "Verdiğim dersler" CV'deki güncel derslerden farklı: sitede KON 314, KON 411, KOM 604E gibi eski dersler
      var; CV'deki KON 4901E/4902E ve KON 492E sitede yok.
25. **ORCID otomatik tazeleme kapatıldı (2026-12-10):** GitHub Actions her derlemede `guncelle_yayinlar.py` ile
    yayın listesini ORCID'den yeniden üretiyor ve CV'ye göre eşitlenen 247 kaydın üzerine yazıyordu (canlıda 149
    görünüyordu). Kullanıcı onayıyla adım ve aylık zamanlama iş akışından çıkarıldı; liste artık
    `yayinlari_cvden_uret.py` ile CV'den üretiliyor. Yeni yayın eklenince önce CV, sonra bu betik.

26. **Özgeçmiş 13.12.2026 sürümü (2026-12-13)** — CV'ye 3 yayın eklendi (IFAC 2026 "Three control design
    questions…", ICEET 2026 Abu Zaid–Söylemez (kabul), Mimar ve Mühendis 62 (2011)). Liste
    `yayinlari_cvden_uret.py` ile yeni CV'den yeniden üretildi: 250 yayın (1 kitap, 3 kitap bölümü,
    48 dergi makalesi, 198 bildiri) + 6 rapor. Biyografilerdeki sayılar ve CV PDF'leri yenilendi; eski
    dosyalar `_kaynak/Önceki sürüm/` içinde. Üretici artık CV tarihini dosya adından alıyor.
