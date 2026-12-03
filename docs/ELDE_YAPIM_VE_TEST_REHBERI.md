# `v4.1 DIY` Pilsiz 866,5 MHz Etiket — Resimli Elde Yapım & Masaüstü Test Rehberi

Bu rehber, **`v4.1 DIY`** (`0,6 mm` ince FR-4, `72 × 22 × 1,4 mm`, balunsuz ayarlanabilir `T-Match`) kartını **sıcak hava istasyonu veya mikroskop olmadan**, normal ince uçlu bir havyayla **~20 dakikada elde lehimleyip** 4 adımda pilsiz çalıştırman için hazırlanmıştır.

---

## 1. Gerekli Malzemeler & Aletler

### Elde Lehimleme Aletleri (Standart Elektronikçi Seti)
* **İnce uçlu havya** (`310–330 °C` ayarlı)
* **İnce lehim teli** (`0,5 mm` veya `0,6 mm`, kurşunlu `60/40` elde çok daha kolay akar!)
* **Lehim pastası / Flux** (sıvı veya jel flux — SMD bacaklarının köprü yapmasını engeller!)
* **İnce uçlu cımbız** (ESD cımbız) + cep telefonu kamerası (macro zoom ile lehim kontrolü için)
* **Multimetre** + normal makas / yan keski (`KES / CUT` kulakçığını kesmek için)

### Kart & Parça Siparişi (`~$2,60 / kart`, 5 kart yedekli `~$25`)
* **PCB:** [`uretim/pasif_etiket_v4_diy_gerber.zip`](../hardware/v4_1_diy_hand_solder/manufacturing/pasif_etiket_v4_diy_gerber.zip) dosyasını JLCPCB'ye yükle → **2 Layer**, **Thickness: `0.6 mm`** *(standart $2 fiyat! İnce ve esnek olur ama lehimlerken erimez!)*.
* **Komponentler:** Tamamı elde lehimlenebilir `0603`, `0805`, `SOT-23` ve `SOT-23-6` — detaylı liste [`uretim/BOM_v4_1_DIY_Elde_Lehim.csv`](../hardware/v4_1_diy_hand_solder/manufacturing/BOM_v4_1_DIY_Elde_Lehim.csv).

---

## 2. Resimli 5 Adımlı Elde Lehimleme Talimatı

![Elde Lehimleme Haritası](images/diy_lehim_haritasi.png)

> **Altın Kural (Teker Teker "1-Pad Sabitleme" Tekniği):** Her SMD parçayı lehimlerken önce PCB'deki **sadece 1 pade** çok az lehim koy → parçayı cımbızla yerine oturtup o tek lehimi eriterek sabitle → parça düz duruyorsa diğer bacakları flux + lehimle hızlıca tamamla!

### Adım 1 — Önce En Kritik Çip: `U2` (`PIC10LF322-I/OT`, `SOT-23-6`) · *~3 dk*
1. Kartın sol-altındaki `U2` yerine bak; serigrafideki **küçük beyaz daire (Pin 1 işareti) sol-alttadır**.
2. Çipin üstündeki nokta/çentik sol-alta gelecek şekilde hizala.
3. Sol-alt pade az lehim koyup cımbızla sabitle, sonra üstteki 3 ve alttaki 2 bacağı sırayla lehimle.
4. Telefon kamerasıyla zoom yapıp 6 bacak arasında lehim köprüsü olmadığını kontrol et.

### Adım 2 — 6 Adet `SOT-23` Yarıiletken (`Q2, D1, D2, U1, Q3, Q1`) · *~6 dk*
* `SOT-23` kılıfı **asimetrik 3 bacaklıdır** (üstte 1 bacak, altta 2 bacak) — **ters takma ihtimalin yoktur!**
* Sırayla:
  1. `D1`, `D2` → **Skyworks `SMS7630-005LF`** *(RF doğrultucu diyotları)*
  2. `Q2` → **`BF1212`** *(veya `DMN2058U` RF NMOS backscatter anahtarı)*
  3. `U1` → **`TPS3839G25`** *(150 nA süpervizör)*
  4. `Q3` → **`BSS138`** *(N-MOSFET inverter)*
  5. `Q1` → **`DMG2305UX`** *(veya `Si1013R` P-MOSFET yük anahtarı)*

### Adım 3 — `0603` ve `0805` Pasifler + `Z1` Zener · *~8 dk*
* **Yönsüz kapasitörler (`C3, C4, C5, C6, C_BLK` = `100 pF C0G`, `C7` = `100 nF`, `C_ST` = `10 µF 0805`):** İstediğin yönde takabilirsin; **`C3..C6` ve `C_BLK` mutlaka `C0G/NP0`** olmalı (X7R yüksek frekansta kayıp yapar!).
* **Yönsüz dirençler:** `R_G = 10 kΩ`, `R_PD = 1 MΩ`, `R_PU = 10 MΩ`.
* **DİKKAT — `Z1` (`3,3 V` Zener):** Tek yönlü parçadır! Üzerindeki **katot çizgisi üstte (`V_RECT` tarafında)**, diğer ucu altta (`GND` viasına bakan tarafta) olmalıdır.

### Adım 4 — `J_TL`, `J_TR` ve `C_TUNE`'u İlk Testte BOŞ Bırak!
* **`J_TL`, `J_TR` (T-Match ayar köprüleri):** İlk testte **boş bırak** (`a = 40 mm` açık hava/serbest uzay ayarı). Eğer etiketi kalın karton veya plastik kutu üstüne yapıştırdığında menzil düşerse iki köprüye de `0 Ω` (veya bir tel köprü) lehimleyip döngüyü `a = 35 mm`'ye kısaltabilirsin.
* **`C_TUNE`:** Başlangıçta **boş (DNP)** bırak.

### Adım 5 — Yazılımı Yükle, Test Et, Sonra `KES / CUT` Çizgisinden Kes!
* Sağdaki `10 mm` **ICSP kulakçığını** kartı test edip çalıştırana kadar **KESME!**
* Tüm testler bitince makasla kesikli `KES / CUT` çizgisinden düzgünce kestiğinde elinde **`72 × 22 × 1,4 mm`** incecik, pilsiz akıllı barkod etiketi kalır.

---

## 3. Resimli 4 Adımlı Masaüstü Test & Çalıştırma Rehberi

![4 Adımlı Test Düzeneği](images/diy_test_duzenegi.png)

### Hazırlık: RF Aydınlatıcıyı Kur (`esp32_sx1262_cw_illuminator.ino`)
1. Arduino IDE → Library Manager'dan **`RadioLib`** kütüphanesini kur.
2. **868 MHz patch anteni** ESP32 + SX1262 kartına **mutlaka tak** *(antensiz çalıştırma!)*.
3. [`esp32_sx1262_cw_illuminator.ino`](../tools/tx_esp32_sx1262/esp32_sx1262_cw_illuminator.ino) kodunu ESP32'ye yükle ve Serial Monitor'ü (`115200 baud`) aç → **`[ACIK] 866.5 MHz CW RF Aydinlatma AKTIF (22 dBm)`** yazısını gör.

### Test 1 — Multimetreyle Pilsiz Elektrik Üretimini Gör *(Yazılımdan Önce!)*
1. Multimetreyi **DC Volt (`20 V`)** kademesine al.
2. Siyah probu **`TP_GND`**, kırmızı probu **`TP_VR`** padine değdir.
3. Kartı 866,5 MHz patch antenin **50 cm – 1,5 m** önüne tut (anten kolları verici antenle aynı polarizasyonda — örn. ikisi de yatay olsun).
4. **Beklenen sonuç:** `TP_VR` ucunda **`2,3 V – 3,3 V DC`** görmelisin! *(Kablolu pil yok, kart havadan elektrik üretiyor!)*
5. Kırmızı probu **`TP_VDD`** padine al → `TP_VR` `2,33 V`'u geçtiği anda **`TP_VDD`'nin `2,2 – 3,2 V`'a sıçradığını** gör!

### Test 2 — `PIC10LF322`'ye Çakışma Önlemeli Kodu Yükle (ICSP)
1. **PICkit 3 / 4 / 5** programlayıcıyı sağdaki 5 ICSP padine 5 kısa jumper veya pogo-pin ile bağla:
   * `PICkit Pin 1` → **`MCLR`**
   * `PICkit Pin 2` → **`VDD`**
   * `PICkit Pin 3` → **`GND`**
   * `PICkit Pin 4` → **`DAT`**
   * `PICkit Pin 5` → **`CLK`**
2. **MPLAB X IDE (XC8)** ile [`firmware_pic10lf322_anticollision.c`](../firmware/pic10lf322/firmware_pic10lf322_anticollision.c) kodunu aç. *(Birden fazla kart yapıyorsan her kartta `TAG_ID_B3` değerini `0x01, 0x02, 0x03...` diye değiştir!)*
3. **Program Device** tuşuna basıp yükle, ardından PICkit kablolarını tamamen sök.

### Test 3 — RTL-SDR ile Canlı Backscatter & ID Okuma (`867,0 MHz`)
1. **RTL-SDR v4**'ü bilgisayara tak.
2. **Görsel kontrol (`SDR#` veya `GQRX`):**
   * `866,5 MHz`'de vericinin büyük taşıyıcı çizgisini göreceksin.
   * Pilsiz kartı vericinin 1–3 metre önüne tuttuğunda, **`867,0 MHz`** ve **`866,0 MHz`** (`±500 kHz` yan bantlar!) üzerinde parlayan dijital paket çizgilerini canlı görürsün!
3. **Otomatik ID Çözücü (Python):**
   ```bash
   # Önce RTL-SDR olmadan kendi testini doğrula:
   python3 tools/rx_rtlsdr/rtlsdr_tag_decoder.py --self-test

   # Canlı RTL-SDR ile pilsiz etiketin ID'sini oku:
   pip install pyrtlsdr numpy
   python3 tools/rx_rtlsdr/rtlsdr_tag_decoder.py --live --freq 866.5e6 --subcarrier 500e3
   ```
   Ekranda şu satırı gördüğün an sistem **%100 pilsiz ve kablosuz** çalışmıştır:
   ```text
   [ETIKET ALGILANDI] TAG_ID = 0xB5600001  |  SNR = 26.1 dB  |  CRC-16 OK
   ```

---

## 4. Hızlı Sorun Giderme (Troubleshooting)

| Sorun | Olası Sebep | Çözüm |
|---|---|---|
| `TP_VR = 0,0 V` | `Z1` ters takılmış veya `D1/D2` soğuk lehim | `Z1` katot çizgisinin üstte (`V_RECT`) olduğunu doğrula; `D1/D2` bacaklarını fluxla tazele; etiketi TX antenine 30 cm yaklaştır ve 90° çevirip polarizasyonu dene |
| `TP_VR = 2,8 V` ama `TP_VDD = 0 V` | `U1` (`TPS3839`), `Q3` (`BSS138`) veya `Q1` (`DMG2305`) lehim/yön hatası | `U1` bacaklarını kontrol et; `TP_VR > 2,4 V` iken `Q3` kapısı (`SUP_NRST`) HIGH (`~2,8 V`), `Q1` kapısı (`PMOS_G`) LOW (`~0 V`) olmalıdır |
| `TP_VDD` var ama `867,0 MHz`'de sinyal yok | `Q2` veya `R_G` lehim hatası / `PIC10` programlanmamış | Osiloskop veya multimetreyle `TP_SW`'ye bak (paket anında voltaj sıçrar); PICkit ile kodu tekrar yükle |
| Menzil kısa (`< 1 m`) | Anten yüzey nedeniyle hafif kaymış (`detuning`) | `J_TL` + `J_TR` üzerine `0 Ω` lehimle (`a = 35 mm`) ve menzil farkını ölç; gerekirse dipol iç uçlarından 2 mm kısalt |
