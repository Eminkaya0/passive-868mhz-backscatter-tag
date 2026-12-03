# Evde Sıfırdan Pilsiz Akıllı Barkod (`866,5 MHz`) Nasıl Yapılır?

Bu rehber, hiç fabrika beklemeden **evde kendi masanda, sıfırdan** bu pilsiz RF etiketini nasıl yapacağını **en sade ve görsel haliyle** anlatır.

---

## Adım 0 — Masaya Ne Alıyoruz? (Alışveriş Listesi)

![Evde Yapım Malzemeleri Masada](images/gorsel_01_malzemeler.jpg)

### A) Kartı Evde Yapmak İçin (İki Seçenekten Birini Seç)
1. **Seçenek 1 — Evde Gerçek PCB Basımı *(En Sağlamı — Ütü + Eritme)*:**
   * **Tek yüzlü bakır kaplı FR-4 plaket** (`0,6 mm` veya `0,8 mm` ince plaket — elektronikçide ~50 TL)
   * **Kuşe kağıt** (dergi sayfası veya matbaadan 1 yaprak 130 gr kuşe kağıt) + **Lazer yazıcı** *(mürekkepli yazıcı olmaz, mutlaka tonerli lazer yazıcı!)*
   * **Bakır eritme banyosu:** Güvenli olan **Sodyum Persülfat** veya **Demir-3 Klorür** *(elektronikçide hazır satılır)* — alternatif olarak eldiven + balkon/açık havada **3 ölçek Tuz Ruhu + 1 ölçek Perhidrol**
   * **Aseton** (oje çıkarıcı) + **bulaşık süngeri / 1000'lik zımpara** + **ev ütüsü**
2. **Seçenek 2 — Asitsiz Hızlı Anten Denemesi *(Pleksi / Asetat + Bakır Bant)*:**
   * **İnce şeffaf pleksi (0,5–1 mm) veya kalın asetat / PVC kart**
   * **Kendinden yapışkanlı iletken bakır folyo bant** (`6 mm` ve `3 mm` genişlik, elektronikçide/Trendyol'da ~100 TL)
   * **Maket bıçağı + cetvel**
   *(Not: Anten kolları koca `2,2 mm` şeritler olduğu için pleksi üzerine bakır bantla 10 dakikada harika yapılır! Ortadaki 6 bacaklı `PIC10LF322` çipini ise bakır bant üstüne direkt lehimlemek zor olacağından çipi küçük bir `SOT-23-6` adaptör kartına lehimleyip pleksiye sabitlemek çok daha kolay olur.)*
3. **Seçenek 3 — "Hiç Asitle Uğraşmayayım, Boş Kart Hazır Gelsin":**
   * [`pasif_etiket_v4_diy_gerber.zip`](../hardware/v4_1_diy_hand_solder/manufacturing/pasif_etiket_v4_diy_gerber.zip) dosyasını JLCPCB'ye yükle (`0,6 mm` seç → 5 boş kart `$2`).

### B) Elektronik Parçalar (`~$2,60 / kart` — Özdisan / Direnc.net / Mouser)
* **1× `PIC10LF322-I/OT`** (`SOT-23-6`, pilsiz çalışacak minik beyin)
* **2× `SMS7630-005LF`** (`SOT-23`, radyo dalgasını elektriğe çeviren RF diyotları)
* **1× `TPS3839G25`** (`SOT-23`, kondansatör `2,33 V` olunca çipi uyandıran bekçi)
* **1× `DMG2305UX`** (P-MOSFET) + **1× `BSS138`** (N-MOSFET) + **1× `BF1212`** (backscatter anahtarı)
* **1× `10 µF` `0805`** (tek enerji deposu kondansatörü!) + **5× `100 pF` C0G `0603`** + **1× `100 nF` `0603`** + **1× `3,3 V` Zener**
* **3 direnç (`0603`):** `10 kΩ`, `1 MΩ`, `10 MΩ`
* **Lehimleme:** İnce uçlu havya (`320 °C`), `0,5 mm` lehim teli, cımbız, flux, multimetre.

---

## Adım 1 — Önce 1:1 Kağıda Çıktı Al, Sonra Evde PCB'yi Bas!

![Evde PCB Üretim Adımları](images/gorsel_02_evde_pcb_basimi.jpg)

### Hazır 1:1 Ölçekli Yazdırma Dosyaları (A4'e `%100 Gerçek Boyut` ile Yazdır!)
* **Evde Ütü / Toner Transferi için (Ayna görüntülü, siyah-beyaz):** [`evde_utu_toner_1to1_AYNA.pdf`](../hardware/v4_1_diy_hand_solder/evde_utu_toner_1to1_AYNA.pdf)
* **Pleksi + Bakır Bant için (Düz görüntü, parça isimleriyle):** [`evde_pleksi_bakir_bant_1to1.pdf`](../hardware/v4_1_diy_hand_solder/evde_pleksi_bakir_bant_1to1.pdf)

> **Kontrol:** Çıktıyı aldıktan sonra cetvelle kartın dış çerçevesini ölç: **tam `82 mm × 22 mm`** çıkmalı! *(Yazıcı ayarında "Sayfaya Sığdır / Fit to Page" kesinlikle KAPALI, **"Gerçek Boyut / %100"** açık olsun.)*

### Evde Ütü + Eritme ile PCB Basımı (4 Kolay Aşama)
1. **Bakırı Parlat:** Bakır plaketi bulaşık teli veya ince zımparayla ayna gibi parlayana kadar temizle, asetonla/alkolle yağını al (parmak izin kalmasın).
2. **Ütü ile Toneri Geçir (Panel 1 → 2):** Kuşe kağıttaki siyah çıktıyı yüzü bakıra bakacak şekilde koy, kâğıt bantla sabitle. **Buharsız, en sıcak ütüyle** 3–4 dakika her köşeye bastırarak ütüle. Sonra ılık suya koyup kağıdı parmağınla nazikçe soy — siyah devre yolları bakırın üstünde kalacak!
3. **Fazlalık Bakırı Erit (Panel 3):** Plaketi plastik bir kaba koyup hazırladığın eritme banyosuna bırak (açık havada ve eldivenle!). Kabı hafifçe salladıkça **10–15 dakikada** siyah tonerin kapatmadığı boş bakırlar tamamen eriyip yok olur.
4. **Temizle (Panel 4):** Bol suyla durula, pamuğa biraz **aseton** döküp siyah toneri sil — altından pırıl pırıl **`866,5 MHz` T-Match antenin ve lehim padlerin** çıkacak!
   * *(Tek yüzlü ev baskısı notu: Bizim PCB'de alt katmanda (`B.Cu`) 4 kısa atlama yolu ve küçük bir toprak adası var. Tek taraflı evde bastığında, bu 4 kısa mavi yolu ince izoleli tel köprüyle (`jumper wire`) kartın üstünden/altından atlayarak birebir aynı devreyi tek katmanda çalıştırabilirsin!)*

### Pleksi + Bakır Bant ile Hızlı Anten Yapımı (Asitsiz Alternatif)
1. `evde_pleksi_bakir_bant_1to1.pdf` çıktısını masaya bantla, üstüne **şeffaf ince pleksiyi** koy (alttan çizgiler net görünür!).
2. **Bakır folyo bandı** üstteki kalın anten çizgilerinin üstüne yapıştır, maket bıçağıyla `2,2 mm` ana dipolü ve ortadaki `0,8 mm` T-Match döngüsünü düzgünce kes.
3. Bantların birleştiği köşelere havyayla minik birer lehim noktası at (yapışkan tabaka iletkenliği bozmasın diye!).
4. Ortadaki devre bölümünü küçük bir hazır PCB parçasına / adaptör karta lehimleyip pleksinin ortasındaki 2 besleme ucuna (`RF_IN` ve `GND`) kısa kablolarla lehimle.

---

## Adım 2 — Parçaları Elde Havyayla Lehimle (~20 Dakika)

![Elde SMD Lehimleme Yakın Çekim](images/gorsel_03_elde_lehimleme.jpg)

Hiç gözün korkmasın; tüm parçalar (`0603`, `0805`, `SOT-23`, `SOT-23-6`) normal havyayla rahatça lehimlenir. Tek sır: **her parçada önce tek bacağı sabitle!**

1. **Önce `U2` (`PIC10LF322`, 6 bacaklı):** Sol-alt pade toplu iğne başı kadar lehim koy → cımbızla çipi oturt (**Pin-1 noktası sol-altta!**) → o tek bacağı ısıtıp sabitle → diğer 5 bacağa biraz flux sürüp hızlıca dokundur.
2. **Sonra 6 tane 3-bacaklı parça (`D1, D2, Q2, U1, Q3, Q1`):** Üstte 1, altta 2 bacak olduğu için **ters takman imkânsız**. Hepsini tek-bacak sabitlemeyle tak.
3. **En son dikdörtgen direnç & kondansatörler:** `C3, C4, C5, C6, C_BLK` (`100 pF`), `C_ST` (`10 µF` büyük 0805), `C7` (`100 nF`), `R_G (10k)`, `R_PD (1M)`, `R_PU (10M)`.
4. **Tek yönlü dikkat edilecek parça (`Z1` `3,3 V` Zener):** Üzerindeki **çizgili (katot) taraf üstte (`V_RECT`)** olsun!
5. **`J_TL`, `J_TR` ve `C_TUNE`'u ilk testte BOŞ bırak!** *(Ayrıntılı renk kodlu parça yerleşim haritası için [`ELDE_YAPIM_VE_TEST_REHBERI.md`](ELDE_YAPIM_VE_TEST_REHBERI.md) dosyasına bakabilirsin.)*

---

## Adım 3 — Masada Kablosuz & Pilsiz Test Et!

![Masada Kablosuz Pilsiz Test](images/gorsel_04_masada_test.jpg)

Şimdi en keyifli an — **hiç pil takmadan** kartın havadan elektrik üretip kendi ID'sini yolladığını göreceğiz:

### 1. RF Aydınlatıcıyı Aç (100% Yasal BTK `866,5 MHz`)
* **ESP32 + SX1262 (868 MHz LoRa)** kartına **868 MHz patch anteni** tak *(antensiz açma!)*.
* Arduino IDE'de **`RadioLib`** kurup [`esp32_sx1262_cw_illuminator.ino`](../tools/tx_esp32_sx1262/esp32_sx1262_cw_illuminator.ino) kodunu yükle → `866,5 MHz` sürekli dalga (el feneri gibi radyo enerjisi) yaymaya başlar.

### 2. Multimetre ile "Havadan Elektrik" Kontrolü
* Multimetreyi **DC Volt** kademesine al, probları karttaki **`TP_GND`** ve **`TP_VR`** padlerine dokundur.
* Kartı antenin **50 cm – 1,5 m** önüne koy → ekranda **`2,3 V – 3,3 V DC`** yükseldiğini göreceksin! *(Pil yok, kablo yok — tamamen radyo dalgasından!)*
* Kırmızı probu **`TP_VDD`** padine al → `TP_VR` `2,33 V`'u geçince **`TP_VDD`'nin anında `~2,5–3,2 V`'a açıldığını** gör.

### 3. Çipe Kodunu Yükle ve Kulakçığı Kes
* Sağdaki 5 **`ICSP`** padine (`MCLR, VDD, GND, CLK, DAT`) **PICkit 3/4**'ü bağlayıp [`firmware_pic10lf322_anticollision.c`](../firmware/pic10lf322/firmware_pic10lf322_anticollision.c) kodunu yükle.
* Kabloları sök.

### 4. Bilgisayarda RTL-SDR ile Canlı ID Oku!
* **RTL-SDR v4**'ü PC'ye tak ve terminalde şunu çalıştır:
  ```bash
  pip install pyrtlsdr numpy
  python3 tools/rx_rtlsdr/rtlsdr_tag_decoder.py --live --freq 866.5e6 --subcarrier 500e3
  ```
* Kartı antenin önüne tuttuğunda `867,0 MHz` yan bandında parlayan sinyali ve terminalde:
  ```text
  [ETIKET ALGILANDI] TAG_ID = 0xB5600001  |  SNR = 26.1 dB  |  CRC-16 OK
  ```
  yazısını gördüğün an **pilsiz akıllı barkodun çalışıyor demektir!** Artık sağdaki `KES / CUT` çizgisinden makasla kesip kartonu/ürünü etiketleyebilirsin.
