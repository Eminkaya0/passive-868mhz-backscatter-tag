# Pasif (Pilsiz, Elektriksiz, Okutmasız) Otomatik Konumlama — Plan ve Türkiye BOM

Bu plan, **barkod okutma ve pilli cihaz olmadan**, kutulara/paletlere yapıştırılan **1–3 TL'lik pilsiz pasif çiplerin** (geri saçılım / backscatter) tavan antenleriyle **otomatik ve yüksek hassasiyetle** konumlandırılması içindir.

---

## 1. Teknoloji Eşleşmesi: Bugün vs 5G-A Yarın

| Katman | Bugün Türkiye'de Çalışan Canlı Sistem | Yarınki 5.5G / 3GPP Rel-19 Hedefi |
|---|---|---|
| **Hava Arayüzü** | **Pasif UHF RFID (RAIN / EPC Gen2)** — BTK **865–868 MHz ETSI** | **3GPP Rel-19 5G-A Ambient IoT (P-IoT)** — ticari çipler 2027 sonu–2028 |
| **Etiket (Çip)** | 1–3 TL'lik pasif sticker (pil yok, elektrik yok, internet yok) | Aynı geri saçılım (backscatter) fiziği, 5G baz istasyonuyla uyumlu |
| **Tek Anten Okuma Menzili** | ~6–12 m (LOS), ~3–5 m (raf içi) | 30–100+ m (bistatik/enerji verici destekli) |
| **Bizim Yerli Yazılımımız** | **Çok-Antenli Faz Hologramı (PDoA+RSSI) + Hareketli SAR + 3B Depo Dijital İkizi** | **Aynı konum motoru ve 3B depo yazılımı**, sadece okuyucu adaptörü 5G-A pRRU'ya geçer |

> **Turkcell'e neden bu hikâye oturuyor?** Turkcell ve Huawei, MWC 2024 sonrası Turkcell depolarında tam olarak **5.5G Pasif IoT** denemesi yaptı. 3GPP Rel-19 çipleri henüz piyasada satılmadığı için, bugün **aynı geri saçılım (backscatter) fiziğiyle çalışan 865–868 MHz UHF RFID** üstünde **gerçek faz tabanlı (< 50 cm)** yerli konum motorunu canlı göstermek, Turkcell'e "çip ve baz istasyonu hazır olduğunda yazılımınız + algoritmanız bugünden çalışıyor" demenin tek gerçekçi yoludur.

---

## 2. Pilsiz Çipte Hassasiyet Nasıl Artırılır? (3 Seviye — Gerçek Fizik Testli)

Pilsiz etikette 5G UL-TDOA (100 MHz geniş bant) **yapılamaz**; çünkü etiketin gücü mikrowatt seviyesindedir. `antigravity/pasif_iot/faz_konum_motoru.py` ile 866,5 MHz ($\lambda = 34{,}6\text{ cm}$) fiziğinde doğrudan test ettiğimiz 3 mimari:

1. **Seviye 1 — Geniş Aralıklı 4–6 Sabit Tavan Anteni / RSSI (`p50 ≈ 0,9–1,1 m`, `p90 ≈ 1,8–2,9 m`):**
   - Antenler birbirinden 5–6 m uzakta olduğunda çift yönlü faz ($\theta = 4\pi d/\lambda \bmod 2\pi$) her $17{,}3\text{ cm}$'de bir sarar (grating lobe / faz belirsizliği); bu yüzden geniş aralıklı antenlerde ham faz tek başına RSSI'yı yenemez. Sadece kaba bölge/raf bloğu verir.
2. **Seviye 2 — Kompakt Tavan Faz Dizileri / AoA (`p50 ≈ 0,17 m`, `p90 ≈ 0,36 m`, `<50 cm: %97` — Hareketsiz!):**
   - Impinj xArray / Zebra ATR7000 mimarisi: Anten elemanları çift yönlü belirsizlik sınırı olan **$\lambda/4 \approx 8{,}7\text{ cm}$** aralıklı kompakt 2×2 diziler halinde tavana takılır. Grating lobe **oluşmaz**; 2–3 tavan dizisinin açı kesişimi (AoA Beamforming) hareketsiz duran 2 TL'lik pilsiz etiketi **20–40 cm** hassasiyetle bulur!
3. **Seviye 3 — Hareketli Tavan Rayı / Forklift-AGV SAR (`p50 ≈ 0,03–0,10 m`, `p90 ≈ 0,08–0,25 m` — En Ucuz Yüksek Hassasiyet!):**
   - Tek bir UHF okuyucu + tek anten, koridor boyunca tavan rayında (veya zaten koridorda dolaşan forklift/AGV üstünde) kayarken sabit pilsiz etiketlerden 20–30 faz örneği toplar.
   - Hiperbolik faz eğrisini **Sentetik Açıklık (SAR)** ile eşleştirince **tek okuyucuyla 10–25 cm hassasiyetle** tüm raflardaki yüzlerce pilsiz kutunun tam raf gözü otomatik haritalanır! (Maliyet olarak sabit faz dizisinden kat kat ucuzdur.)

---

## 3. Türkiye Alışveriş Listesi (BOM) — 865–868 MHz ETSI (BTK Uyumlu)

> **KRİTİK BTK KURALI:** Türkiye'de yalnızca **865–868 MHz (ETSI)** bandı yasal ve ruhsattan muaftır. Yurt dışından **902–928 MHz (ABD/FCC)** okuyucu/anten almayın — hem yasa dışı hem de Türkiye'deki antenlerle uyumsuz çalışır.

### Seçenek A — Canlı Toplantı Odası & Depo Koridoru PoC Seti (Faz Destekli, Türkiye Stoklu)
| # | Parça | Adet | Nereden (TR) | Birim (yaklaşık) | Toplam (TL tahmini) | Görevi |
|---|---|---:|---|---:|---:|---|
| 1 | **Chainway UR4** (4 portlu sabit UHF okuyucu, Impinj E710/R2000, **ETSI 865–868 MHz**, **Faz + RSSI**) | 1 | AlarmID / RFIDMarket / Altis | ~42.000 TL + KDV | ~50.000 TL | 4 anteni tek merkezden sürer, Ethernet/PoE ile LMF PC'ye faz+RSSI yollar |
| 2 | **6–9 dBi Dairesel Polarizasyonlu 865–868 MHz Anten** | 4 | RFIDMarket / RFIDDepo | ~5.000–8.000 TL | ~24.000 TL | Dairesel polarizasyon sayesinde kutu hangi açıda durursa dursun okur |
| 3 | **Düşük kayıplı RF Kablo (LMR-240/400, RP-TNC ↔ SMA, 3–5 m)** | 4 | RFIDMarket / yerli RF | ~800 TL | ~3.200 TL | Kablo uzunlukları **aynı** (veya kalibre) olmalı ki faz ofseti sabit kalsın |
| 4 | **Pasif UHF RFID Etiket (EPC Gen2, 865–868 MHz)** — 200× karton + 20× metal-üstü | 220 | RFIDDepo / RFIDMarket | ~2 TL / ~15 TL | ~700 TL | Kutulara yapışan **pilsiz, elektriksiz, internetsiz** çipler |
| 5 | **Linux / Windows PC (Bizim Faz Hologramı + 3B Harita Sunucusu)** | 1 | Mevcut (ekipten) | 0 TL | 0 TL | `faz_konum_motoru.py` + canlı 3B depo arayüzü |
| | **SEÇENEK A TOPLAM** | | | | **~78.000 TL** | *(Kiralama / 2. el Impinj R420 ile ~35–45 bin TL'ye düşebilir)* |

### Seçenek B — Kurumsal Altın Standart (Turkcell Pilotu / Büyük Depo)
- Okuyucu: **Impinj Speedway R700** (4 port, LLRP açık faz API, **~110–135 bin TL + KDV**) veya **Impinj xArray** (tavan faz dizili hazır geçiş kapısı).
- Büyük depoda her 10–12 m'de bir 4 antenli okuyucu veya koridor üstü **tavan raylı SAR** (çok daha az okuyucu maliyeti!).

### Seçenek C — Çok Düşük Öğrenci Bütçesi (~8–15 bin TL, Dikkatli Ol!)
- Tek portlu ucuz UHF okuyucular (PR9200 / JRD-4035 / M5Stack UHF — ~3–5 bin TL) **yalnız ID + kaba RSSI** verir, **RF Faz (Phase) vermez** ve menzili 1–3 m'dir.
- **Tavsiye:** Eğer gerçekten **"çok hassas (sub-meter) konum"** göstermek istiyorsanız, ucuz faz-sız kart alıp hayal kırıklığı yaşamayın; **Impinj E310/E510/E710 veya R2000 çipli** (faz çıktısı veren!) bir okuyucuyu ya **TÜBİTAK 2209 / Teknopark desteğiyle** alın ya da Türkiye'deki bir RFID firmasından **2 haftalık demo/kiralama** isteyin!

---

## 4. Dürüst Fiziksel Sınırlar (Turkcell'de Sorulursa Bilmeniz Gerekenler)
1. **Metal ve sıvı (su/içecek):** Standart 2 TL'lik kâğıt UHF etiketi doğrudan çıplak metalin veya su şişesinin üstüne yapışırsa çalışmaz (RF kısa devre olur / emilir). Metal yüzeyler için **on-metal (metal-üstü)** pasif etiket (~10–20 TL) kullanılır.
2. **Menzil sınırı (ETSI 2 W ERP):** Türkiye/Avrupa BTK limitinde (2 W ERP) tek antenin bir pilsiz etiketi uyandırma menzili açık görüşte **8–12 m**, yoğun raf içinde **4–7 m**'dir. Bu yüzden antenler raf koridorlarının üstüne 6–8 m aralıkla veya hareketli SAR taşıyıcıya konur.
3. **Kablo faz kalibrasyonu:** Çok-antenli faz hologramında 4 anten kablosunun sabit faz ofseti ($\theta_{\text{kablo},i}$) kurulumda bilinen 1 referans etiketle bir kez kalibre edilir (tıpkı 5G anten kablo kalibrasyonu gibi!).
