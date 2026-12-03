# Battery-Free 866.5 MHz RF Energy-Harvesting Backscatter Tag & Passive Indoor Positioning

[![KiCad 10 DRC](https://img.shields.io/badge/KiCad_10_DRC-0_Errors_%7C_0_Unconnected-2ea44f)](#donanım-evrimi-v2--v3--v4-flex--v41-diy)
[![SPICE Verified](https://img.shields.io/badge/ngspice_45.2-RF--DC_%2B_Cold--Start_%2B_T--Match-0969da)](#kicad-10-ngspice-452--t-match-rf-doğrulaması)
[![Frequency](https://img.shields.io/badge/Band-BTK_ETSI_865--868_MHz_(License--Free)-8250df)](#rf-bandı--5g-ambient-iot-notu)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Pilsiz, elektriksiz ve internetsiz çalışan **866,5 MHz RF enerji hasatlı akıllı backscatter etiketi** (KiCad 10 PCB + Gerber + BOM + SPICE simülasyonu + çakışma önlemeli C yazılımı + ESP32/SX1262 verici + RTL-SDR Python çözücü + **resimli elde yapım rehberi**) ve **faz/açı tabanlı otomatik 3B depo konumlandırma sistemi**.

> 🏠 **HİÇ FABRİKA BEKLEMEDEN EVDE SIFIRDAN YAPMAK İSTİYORSAN BURADAN BAŞLA:**  
> 👉 [**Fotoğraflı "Evde Sıfırdan Nasıl Yapılır?" Rehberi — Malzemeler, 1:1 Çıktı, Pleksi/Ütüyle PCB Basımı, Lehimleme ve Masada Test (`docs/EVDE_SIFIRDAN_YAPIM_REHBERI.md`)**](docs/EVDE_SIFIRDAN_YAPIM_REHBERI.md)  
> 👉 [**Detaylı Renk Kodlu Lehim Haritası & Sorun Giderme (`docs/ELDE_YAPIM_VE_TEST_REHBERI.md`)**](docs/ELDE_YAPIM_VE_TEST_REHBERI.md)

| 1) Masadaki Malzemeler | 2) Evde Ütü & Eritmeyle PCB Basımı |
| :---: | :---: |
| ![Malzemeler](docs/images/gorsel_01_malzemeler.jpg) | ![Evde PCB Basımı](docs/images/gorsel_02_evde_pcb_basimi.jpg) |
| **3) Elde Havyayla SMD Lehimleme** | **4) Masada Pilsiz `2,85 V` & RTL-SDR Testi** |
| ![Elde Lehimleme](docs/images/gorsel_03_elde_lehimleme.jpg) | ![Masada Test](docs/images/gorsel_04_masada_test.jpg) |

---

## Donanım Evrimi: `v2` → `v3` → `v4 Flex` → `v4.1 DIY`

| Sürüm | Altlık & Kalınlık | Bitmiş Boyut | Anten / Uyum | MCU & Kılıflar | Parça & BOM | Kimin İçin? |
|---|---|---|---|---|---:|---|
| **`v4.1 DIY` *(Önerilen İlk Prototip)*** | **`0,6 mm` ince FR-4 (`~1,4 mm` toplam)** | **`72 × 22 mm`** *(+10 mm kesilebilir ICSP)* | **Balunsuz ayarlanabilir `T-Match` (`J_TL/J_TR 0Ω`)** | **`PIC10LF322` SOT-23-6 + %100 `0603`/`0805`/`SOT-23`** | **18 (`~$2,60`)** | **Normal havyayla evde/labda 20 dk'da elde yapılır!** |
| **`v4 Flex` *(Ultra-İnce Sticker)*** | **`0,11 mm` Polyimide FPC (`~0,85 mm` toplam)** | **`68 × 16 mm`** *(+10 mm kesilebilir ICSP)* | **Balunsuz `T-Match` (`|S11| = -33,8 dB`)** | **`PIC10LF322` DFN-8 + `0402`/`SOT-323`** | **18 (`~$2,57`)** | **Bükülebilir kağıt inceliğinde SMT dizgi** |
| **`v3` *(VNA Test Kartı)*** | `1,6 mm` FR-4 (`~2,5 mm`) | `86 × 34 mm` | `T1` Balun + `J1` U.FL + `3,3pF/39nH/0,5pF` | `PIC10LF322` SOT-23-6 + `0603`/`0805` | 24 (`~$3,85`) | NanoVNA ile empedans ölçüm & kıyaslama |
| **`v2` *(WISP 5.1 Referans)*** | `1,6 mm` FR-4 (`~2,6 mm`) | `86 × 42 mm` | `T1` Balun + `J1` U.FL + Pi-Uyum | `MSP430FR2433` TSSOP-20 + `47 µF` | 25 (`~$5,50`) | İleri seviye WISP / EPC Gen2 Ar-Ge |

### v4 Ultra-İnce Esnek Sticker (`68 × 16 × 0,85 mm` — `0,11 mm` Polyimide FPC)
![v4 Flex PCB Layout](docs/images/v4_flex_pcb_layout.png)

---

## Sistem Mimarisi

```mermaid
flowchart LR
    TX["866.5 MHz CW RF Aydınlatıcı<br/>(ESP32 + SX1262 · BTK Lisanssız)"] -->|Radyo Dalgası| ANT["Balunsuz T-Match Eşlenik Dipol<br/>(Z_ant = 25.4 + j279 Ω · |S11| = -33.8 dB)"]
    ANT -->|Balun & Bobin YOK!| RECT["4-Kademe Dickson Doğrultucu<br/>2× Skyworks SMS7630-005LF"]
    RECT --> CAP["TEK Depo Kondansatörü<br/>C_ST = 10 µF + Z1 3.3 V"]
    CAP --> SW["150 nA Soğuk Başlatma Anahtarı<br/>TPS3839G25 → BSS138 → DMG2305"]
    SW -->|2.33 V Uyanış| MCU["U2: PIC10LF322 (25 µA/MHz · 20 nA)<br/>Slotted ALOHA + NCO1 500 kHz"]
    MCU -->|500 kHz Yan Bant| BS["Q2: BF1212 RF NMOS<br/>Backscatter Şöntü (R_PD 1 MΩ)"]
    BS -.->|"867.0 MHz Modüle Yansıma"| RX["RTL-SDR Python Çözücü /<br/>2×2 AoA Faz Dizisi Konum Motoru"]
```

---

## Tek Kondansatör Enerji Bütçesi & MCU Kıyaslaması

Tek bir **`10 µF`** seramik kondansatör `2,40 V → 1,85 V` aralığında **`11,69 µJ`** kullanılabilir enerji depolar. **Soğuk uyanış + 64-bit backscatter paketi (`1,6 ms` @ `40 kbps` + `0,016 µJ` gate enerjisi)** kıyası:

| MCU | Kılıf | Fiyat | $V_{\min}$ | Aktif Akım | Uyku | Toplam Enerji | `10 µF` Düşüş | Güvenlik Marjı | Sonuç |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`PIC10LF322` (1 MHz / 250 kHz NCO)** | **SOT-23-6 / DFN-8** | **\$0.45–0.55** | **1.80 V** | **~35 µA** | **20 nA** | **0.14 µJ** | **5.9 mV** | **82.0×** | **En düşük güç** |
| **`PIC10LF322` (4 MHz / 500 kHz NCO)** | **SOT-23-6 / DFN-8** | **\$0.45–0.55** | **1.80 V** | **~120 µA** | **20 nA** | **0.45 µJ** | **18.9 mV** | **25.9×** | **v3/v4 Seçimi** |
| `TI MSPM0C1104` (4 MHz) | SOT-23-8 / WCSP | **\$0.16–0.25** | **1.62 V** | ~350 µA | 200 nA | 1.78 µJ | 75.2 mV | 6.6× | 10k+ hacim adayı |
| `ATtiny202` (4 MHz) | SOIC-8 | \$0.40–0.50 | 1.80 V | ~320 µA | 100 nA | 1.28 µJ | 54.1 mV | 9.1× | ~2.8× fazla güç |
| `MSP430FR2433` *(v2)* | TSSOP-20 | \$1.50–2.10 | 1.80 V | ~1000 µA | 300 nA | 3.56 µJ | 153.1 mV | 3.3× | Gereğinden pahalı |
| `WCH CH32V003` (2 MHz) | SOP-8 | \$0.10–0.15 | **2.80 V** | ~500 µA | 11 µA | 2.66 µJ | 113.3 mV | **0×** | **Elendi (brownout)** |

---

## KiCad 10 (`ngspice-45.2`) & `T-Match` RF Doğrulaması

### 1) Balunsuz `T-Match` Eşlenik Uyum (`|S11| = -33,8 dB`) & v3 vs v4 Kazancı
`ngspice-45.2` harmonik DFT ile çıkarılan `SMS7630` giriş empedansı ($Z_{\text{rect}} = 26,3 - j\,278,4\,\Omega$), Marrocco `T-Match` döngüsüyle (`a = 36 mm, b = 4,0 mm`) doğrudan eşlenerek balun (`T1`) ve Pi-uyum (`C1/L1/C2`) tamamen kaldırıldı:
* **`-10 dBm` (`~5,2 m`, `100 kΩ` yük):** v3 = `0,85 V` → **v4 = `2,16 V` (`+154%` artış!)**
* **`-8 dBm` (`~4,1 m`, `100 kΩ` yük):** v3 = `1,20 V` → **v4 = `2,98 V`** *(soğuk başlatma uyanışı doğrulandı!)*

![v4 Balunsuz T-Match Analizi](docs/images/v4_tmatch_analiz.png)

### 2) Tek Kondansatör Soğuk Başlatma & Backscatter FFT Spektrumu
![v3 Single-Capacitor Cold-Start SPICE Simulation](docs/images/v3_coldstart_sim.png)
![RF to DC and Backscatter FFT Simulation](docs/images/v2_spice_rf_dc_fft.png)

---

## Masaüstü Test Düzeneği (Uçtan Uca Yazılım & Donanım)

![4 Adımlı Masaüstü Test Düzeneği](docs/images/diy_test_duzenegi.png)

* **Etiket Yazılımı (Çakışma Önlemeli Slotted ALOHA + CRC-16 + `20 nA` Uyku):** [`firmware/pic10lf322/firmware_pic10lf322_anticollision.c`](firmware/pic10lf322/firmware_pic10lf322_anticollision.c)
* **866,5 MHz CW RF Aydınlatıcı (ESP32 + SX1262 LoRa):** [`tools/tx_esp32_sx1262/esp32_sx1262_cw_illuminator.ino`](tools/tx_esp32_sx1262/esp32_sx1262_cw_illuminator.ino)
* **Canlı RTL-SDR Python Backscatter Çözücü (yalnızca `numpy`):** [`tools/rx_rtlsdr/rtlsdr_tag_decoder.py`](tools/rx_rtlsdr/rtlsdr_tag_decoder.py)
  ```bash
  python3 tools/rx_rtlsdr/rtlsdr_tag_decoder.py --self-test
  # -> [OK] TAG ID: 0xB5600001 | CRC-16: GECERLI | Yan Bant SNR: 26.1 dB
  # -> [OK] TAG ID: 0xB5600002 | CRC-16: GECERLI | Yan Bant SNR: 23.1 dB
  ```
* **3B Depo Konum Motoru & Tarayıcı Demosu:**
  * `python3 positioning/faz_konum_motoru.py --self-test` → `3× (2×2 @ λ/4)` AoA faz dizisi: **`p50 = 0,17 m` / `p90 = 0,36 m`**
  * Etkileşimli 3B depo demosu: [`demo_3d_warehouse/index.html`](demo_3d_warehouse/index.html)

---

## Depo Yapısı

```text
passive-868mhz-backscatter-tag/
├── docs/
│   ├── ELDE_YAPIM_VE_TEST_REHBERI.md        # ★ RESİMLİ ELDE LEHİM & 4 ADIMLI TEST REHBERİ
│   ├── PASIF_IOT_PLANI.md                   # BTK ETSI 865-868 MHz sistem planı
│   └── images/                              # Lehim haritası, test düzeneği, PCB & SPICE grafikleri
├── hardware/
│   ├── v4_1_diy_hand_solder/                # ★ ELDE YAPILABİLİR İNCE PROTOTİP (0.6mm FR4, 0603/SOT23)
│   │   ├── pasif_etiket_v4_diy.kicad_*      # KiCad 10 proje/PCB/şema (0 DRC error!)
│   │   └── manufacturing/                   # Gerber ZIP (B.Cu dolu!) + BOM_v4_1_DIY + CPL
│   ├── v4_flex_ultra_thin/                  # ★ ULTRA-İNCE FLEX STICKER (0.11mm PI FPC, 68x16x0.85mm)
│   │   ├── pasif_etiket_v4_flex.kicad_*     # KiCad 10 Flex PCB (0 DRC error!)
│   │   └── manufacturing/                   # Flex Gerber ZIP + BOM + CPL
│   ├── v3_pic10lf322/                       # VNA test portlu (U.FL + Balun + Pi) PIC10LF322 kartı
│   └── v2_msp430_wisp/                      # Referans WISP 5.1 (MSP430FR2433) tasarımı
├── firmware/
│   ├── pic10lf322/
│   │   ├── firmware_pic10lf322_anticollision.c  # ★ Slotted ALOHA + CRC16 + NCO1 500 kHz + 20 nA SLEEP
│   │   └── firmware_pic10lf322_backscatter.c    # Basit tek-etiket sürümü
│   └── msp430fr2433/                        # v2 MSP430 C kodu
├── tools/
│   ├── tx_esp32_sx1262/esp32_sx1262_cw_illuminator.ino  # 866.5 MHz CW RF aydınlatıcı (RadioLib)
│   └── rx_rtlsdr/rtlsdr_tag_decoder.py                  # Canlı RTL-SDR backscatter ID çözücü
├── simulation/
│   ├── rf_tmatch/tmatch_ve_dogrultucu_analiz.py         # ngspice Z_rect çıkarımı + Marrocco T-Match
│   └── spice_kicad10/                                   # KiCad 10'da tek tıkla çalışan v2/v3/v4 SPICE şemaları
├── positioning/faz_konum_motoru.py                      # AoA faz dizisi / RSSI / SAR konum çözücü
└── demo_3d_warehouse/index.html                         # Etkileşimli 3B pasif depo simülasyonu
```

---

## RF Bandı & 5G Ambient IoT Notu

* **Neden `866,5 MHz`?** Türkiye'de `3,5 GHz` (n78) 5G bandında bireysel yayın yasaktır ve yüksek frekansta enerji hasat menzili ciddi oranda düşer. **`865–868 MHz` (BTK ETSI UHF RFID / SRD)** bandı ise **%100 lisanssızdır** (2 W ERP'ye kadar serbest) ve 3GPP Release 19 **5G-Advanced Sub-GHz Ambient IoT** etiketleriyle birebir aynı RF enerji hasadı & backscatter fiziğini paylaşır.
* **Lisans:** [MIT](LICENSE)
