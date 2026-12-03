# Battery-Free 866.5 MHz RF Energy-Harvesting Backscatter Tag & Passive Indoor Positioning

[![KiCad 10 DRC](https://img.shields.io/badge/KiCad_10_DRC-0_Errors_%7C_0_Unconnected-2ea44f)](#hardware-v3-pic10lf322--single-10-µf-capacitor)
[![SPICE Verified](https://img.shields.io/badge/ngspice_45.2-RF--DC_%2B_Cold--Start_%2B_FFT-0969da)](#kicad-10-ngspice-452-simulation-results)
[![Frequency](https://img.shields.io/badge/Band-BTK_ETSI_865--868_MHz_(License--Free)-8250df)](#rf-band--5g-ambient-iot-context)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Pilsiz, elektriksiz ve internetsiz çalışan **866,5 MHz RF enerji hasatlı akıllı backscatter etiketi** (KiCad 10 PCB + Gerber + BOM + SPICE simülasyonu + C yazılımı) ve **faz/açı tabanlı otomatik 3B depo konumlandırma sistemi**.

> **Amaç:** Barkod okutmak zorunda kalmadan, raftaki/depodaki ürünlerin üzerindeki **pilsiz RF etiketlerini** tavandaki antenlerle havadan enerjilendirip geri yansıyan (backscatter) sinyalin faz/açısından konumlarını otomatik olarak belirlemek — **WISP 5.1** ve **3GPP 5G-Advanced Ambient IoT (Sub-GHz)** fiziğini Türkiye **BTK 865–868 MHz ETSI** lisanssız bandında bugün üretilebilir gerçek donanıma dönüştürmek.

![v3 KiCad 10 PCB Layout](docs/images/v3_pcb_layout.png)

---

## Sistem Mimarisi

```mermaid
flowchart LR
    TX["866.5 MHz RF Aydınlatıcı<br/>(BTK 2 W ERP Lisanssız)"] -->|Radyo Dalgası| ANT["58 mm × 2 Simetrik<br/>Meandır Dipol (Topraksız)"]
    ANT --> BAL["T1: Johanson 1:1 Balun<br/>0896BM15A0001"]
    BAL --> VNA["J1: U.FL<br/>NanoVNA Portu"]
    BAL --> PI["ngspice Optimize Pi-Uyum<br/>3.3 pF · 39 nH · 0.5 pF"]
    PI --> RECT["4-Kademe Dickson Doğrultucu<br/>2× Skyworks SMS7630-005LF"]
    RECT --> CAP["TEK Depo Kondansatörü<br/>C_ST = 10 µF (0805) + Z1 3.3 V"]
    CAP --> SW["150 nA Soğuk Başlatma Anahtarı<br/>TPS3839G25 → BSS138 → Si1013"]
    SW -->|2.33 V Uyanış| MCU["U2: PIC10LF322 (SOT-23-6)<br/>25 µA/MHz · 20 nA Uyku · NCO1"]
    MCU -->|250/500 kHz Yan Bant| BS["Q2: BF1212 RF NMOS<br/>Backscatter Şöntü (R_PD 1 MΩ)"]
    BS -->|Modüle Yansıma| BAL
    BAL -.->|"866.5 ± 0.5 MHz Yansıyan Sinyal"| RX["Alıcı / Konumlandırma<br/>RTL-SDR · KrakenSDR · 2×2 AoA Faz Dizisi"]
```

---

## Donanım v3: `PIC10LF322` + Tek `10 µF` Kondansatör

v2 prototipindeki 20-pinli `MSP430FR2433` (`~$1.80`, ~1 mA @ 8 MHz) yerine v3'te **6-pinli `Microchip PIC10LF322-I/OT`** (`SOT-23-6`, `~$0.45–$0.55`, `25 µA/MHz`, `20 nA` uyku) kullanılarak kart alanı **%19 küçültüldü (`86 × 34 mm`)**, MCU maliyeti **~%70**, aktif akım **~8×**, enerji depolama kapasitesi **4,7×** (`47 µF → 10 µF`) azaltıldı.

### Tek Kondansatör Enerji Bütçesi & MCU Kıyaslaması

Tek bir `10 µF` düşük kaçaklı seramik kondansatörün `2,40 V` uyanış ile `1,85 V` kesim arasında sağladığı kullanılabilir enerji:

$$E_{\text{avail}} = \frac{1}{2} C_{\text{ST}} \left(V_{\text{ON}}^2 - V_{\text{OFF}}^2\right) = \frac{1}{2}(10\,\mu\text{F})(2.4^2 - 1.85^2) = \mathbf{11.69\,\mu\text{J}}$$

Aşağıdaki tablo **soğuk uyanış + 64-bit backscatter paketi (`1,6 ms` @ `40 kbps` + `0,016 µJ` RF anahtar gate enerjisi)** için tüm adayların tek `10 µF` kondansatördeki gerçek voltaj düşüşünü (droop) karşılaştırır:

| MCU | Kılıf | Tahmini Fiyat | $V_{\min}$ | Aktif Akım | Uyku Akımı | Toplam Paket Enerjisi | `10 µF` Voltaj Düşüşü | Güvenlik Marjı | Sonuç |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`PIC10LF322` (1 MHz / 250 kHz NCO)** | **SOT-23-6** | **\$0.45–0.55** | **1.80 V** | **~35 µA** | **20 nA** | **0.14 µJ** | **5.9 mV** | **82.0×** | **En düşük güç** |
| **`PIC10LF322` (4 MHz / 500 kHz NCO)** | **SOT-23-6** | **\$0.45–0.55** | **1.80 V** | **~120 µA** | **20 nA** | **0.45 µJ** | **18.9 mV** | **25.9×** | **v3 Seçimi** |
| `TI MSPM0C1104` (4 MHz) | SOT-23-8 | **\$0.16–0.25** | **1.62 V** | ~350 µA | 200 nA | 1.78 µJ | 75.2 mV | 6.6× | 10k+ hacim adayı |
| `ATtiny202` (4 MHz) | SOIC-8 | \$0.40–0.50 | 1.80 V | ~320 µA | 100 nA | 1.28 µJ | 54.1 mV | 9.1× | ~2.8× daha fazla güç |
| `MSP430FR2433` *(v2 referans)* | TSSOP-20 | \$1.50–2.10 | 1.80 V | ~1000 µA | 300 nA | 3.56 µJ | 153.1 mV | 3.3× | Gereğinden büyük/pahalı |
| `WCH CH32V003` (2 MHz) | SOP-8 | \$0.10–0.15 | **2.80 V** | ~500 µA | 11 µA | 2.66 µJ | 113.3 mV | **0×** | **Elendi (brownout)** |

### v3 Temel RF & Soğuk Başlatma Özellikleri
* **Simetrik 866,5 MHz Meandır Dipol:** Sol `58,0 mm` + sağ `58,0 mm` = `116,0 mm` bakır uzunluğu; üst yarı (`y = 0..17,5 mm`) `B.Cu` keep-out (sıfır GND), alt yarı lokal `B.Cu` GND düzlemi + çevre via dikişleri.
* **150 nA Soğuk Başlatma Yük Anahtarı:** `U1 (TI TPS3839G25, 2.33 V /RESET)` → `Q3 (BSS138 N-MOSFET inverter)` + `R_PU (10 MΩ)` → `Q1 (DMG2305UX / Si1013 P-MOSFET)`. `V_RECT < 2.33 V` iken `VDD_MCU = 0 V` kalır; zayıf RF sinyali MCU kaçağıyla kilitlenmez.
* **Soğuk Başlatma Güvenli Backscatter:** `Q2` RF NMOS kapısında `R_PD = 1 MΩ` pull-down bulunur; `VDD = 0 V` iken `Q2` kesinlikle kapalı kalır ve RF girişini kısa devre etmez.
* **KiCad 10.0.8 Doğrulama:** `kicad-cli pcb drc --refill-zones` → **0 Error, 0 Unconnected**; Gerber ihracı `--check-zones` ile doğrulanmış dolu `B.Cu` toprak düzlemi içerir.

---

## KiCad 10 (`ngspice-45.2`) Simülasyon Sonuçları

Tüm simülasyonlar doğrudan KiCad 10'un kendi **`ngspice-45.2`** motoruyla, **Skyworks `SMS7630`** datasheet SPICE parametreleri (`IS=5 µA, RS=20 Ω, CJO=0.14 pF, VJ=0.34 V`) ve gerçekçi `1,5 Ω` bobin kaybıyla koşturulmuştur.

### 1) Tek Kondansatör Soğuk Başlatma & `PIC10LF322` Uyanış Simülasyonu (`-5 dBm` / `~2,9 m`)
![v3 Single-Capacitor Cold-Start SPICE Simulation](docs/images/v3_coldstart_sim.png)
* `0 → 5,59 µs` *(hızlı SPICE zaman ölçeği; gerçek `10 µF` ile `~160 ms`)*: `C_ST` `0 V → 2,35 V`'a şarj olurken `VDD_MCU = 0,000 V` kalır.
* `t = 5,59 µs`: Süpervizör `VDD_MCU`'yu anında açar → `PIC10LF322` (`120 µA`) uyanır ve backscatter modülasyonunu sürdürür; histerezisli şarj/deşarj döngüsü kilitlenme olmadan tekrarlanır.

### 2) Pi-Uyum Optimizasyonu, RF → DC Verimliliği ve RTL-SDR Backscatter FFT Spektrumu
`ngspice` taramasıyla Pi-uyum ağı `18 nH / 1,5 pF`'den **`C1 = 3,3 pF, L1 = 39 nH, C2 = 0,5 pF`** değerlerine optimize edilerek `-10 dBm` (`~5,2 m`) çıkış gerilimi **`1,15 V → 2,23 V`** (açık devre **`3,09 V`**) seviyesine çıkarıldı:

| RF Gücü (BTK 2 W ERP Mesafesi) | Boşta / Soğuk Başlatma (`1 MΩ`) | `100 kΩ` Yükte DC | Gerçek `10 µF` Şarj Süresi (`0 → 2,4 V`) |
|---:|---:|---:|---:|
| **`-10 dBm`** (`~5,2 m`, `100 µW`) | **`2,54 – 3,09 V`** (uyanır) | `1,90 – 2,23 V` (`%36–59` verim) | `~800 ms` |
| **`-7 dBm`** (`~3,7 m`, `200 µW`) | **`3,20 V`** | `2,88 – 3,14 V` (`%42–66` verim) | `~347 ms` |
| **`-5 dBm`** (`~2,9 m`, `316 µW`) | **`3,22 V`** | `3,21 V` (`33 kΩ`'da `%69` verim) | `~160 ms` |
| **`0 dBm`** (`~1,6 m`, `1000 µW`) | **`3,25 V`** (`Z1` 3,3 V koruma) | `3,25 V` | `~64 ms` |

![RF to DC and Backscatter FFT Simulation](docs/images/v2_spice_rf_dc_fft.png)
* **Backscatter RF zarf modülasyonu (`0 dBm`):** `743 mVpp → 83 mVpp` (**`%88,9` modülasyon derinliği**), backscatter açıkken bile `V_RECT = 3,25 V` sabit kalır.
* **Yansıyan dalga FFT spektrumu:** Taşıyıcı `866,5 MHz (-8,0 dBm)` yanında **`865,5 MHz`** ve **`867,5 MHz`** yan bantlarında **`-9,7 dBm`** gücünde temiz backscatter pikleri (RTL-SDR ekranında gürültü tabanının 60+ dB üstünde görünür).

---

## Otomatik Konumlandırma Motoru & 3B Pasif Depo Demosu

`positioning/faz_konum_motoru.py`, 866,5 MHz pasif etiketlerden dönen sinyaller için 3 farklı anten mimarisini gerçekçi depo çoklu-yol (multipath) ve faz gürültüsü altında karşılaştırır (`python3 positioning/faz_konum_motoru.py --self-test`):

| Anten Mimarisi (`20 × 12 × 4 m` Depo) | Medyan Hata (`p50`) | `%90` Hata (`p90`) | Not |
|---|---:|---:|---|
| 4 geniş aralıklı RSSI anteni | `1,11 m` | `2,94 m` | Bölge / koridor tespiti |
| **3× (2×2 `@ λ/4 = 8,7 cm`) AoA Faz Dizisi** | **`0,17 m`** | **`0,36 m`** | **Sabit tavandan raf/koli hassasiyeti** |
| Hareketli tek anten SAR (forklift / ray) | `0,03 m` | `0,08 m` | Santimetre düzeyi tarama |

Tarayıcıda çalışan etkileşimli 3B depo simülasyonu için [`demo_3d_warehouse/index.html`](demo_3d_warehouse/index.html) dosyasını doğrudan açabilirsiniz.

---

## Depo Yapısı

```text
passive-868mhz-backscatter-tag/
├── hardware/
│   ├── v3_pic10lf322/                    # ANA TASARIM (86×34 mm, PIC10LF322, tek 10 µF)
│   │   ├── pasif_etiket_v3.kicad_pro     # KiCad 10 proje dosyası
│   │   ├── pasif_etiket_v3.kicad_pcb     # KiCad 10 PCB (0 DRC error, 0 unconnected)
│   │   ├── pasif_etiket_v3.kicad_sch     # Blok mimari şema
│   │   ├── pasif_etiket_v3_kicad.svg     # Vektör PCB çıktısı
│   │   ├── uret_kicad_v3.py              # Parametrik KiCad 10 üretici script
│   │   ├── V3_DESIGN_AND_BOM.md          # Detaylı v3 tasarım & enerji bütçesi rehberi
│   │   └── manufacturing/                # ÜRETİME HAZIR PAKET
│   │       ├── pasif_etiket_v3_gerber.zip # JLCPCB/PCBWay Gerber + Drill ZIP (B.Cu GND dolu!)
│   │       ├── BOM_v3_JLCPCB.csv          # JLCPCB SMT BOM (24 parça, ~$3.85/kart)
│   │       ├── BOM_v3_5Kart_Siparis.csv   # 5 prototip için yedekli Özdisan/Mouser listesi
│   │       ├── CPL_v3_JLCPCB.csv          # JLCPCB Pick-and-Place koordinatları
│   │       └── gerbers/                   # Zipsiz tek tek katman dosyaları (.gtl/.gbl/.drl...)
│   └── v2_msp430_wisp/                   # Referans v2 tasarım (MSP430FR2433, 86×42 mm)
├── firmware/
│   ├── pic10lf322/
│   │   └── firmware_pic10lf322_backscatter.c  # MPLAB XC8 C kodu (NCO1 + 20 nA SLEEP)
│   └── msp430fr2433/
│       └── firmware_msp430_backscatter.c      # MSP430 Timer_A0 1 MHz backscatter kodu
├── simulation/
│   └── spice_kicad10/
│       ├── pasif_etiket_v3_sim.kicad_sch # KiCad 10'da tek tıkla çalışan soğuk başlatma simülasyonu
│       ├── pasif_etiket_v3_sim.cir       # KiCad'den dışa aktarılmış SPICE netlist
│       ├── pasif_etiket_v2_sim.kicad_sch # RF → DC & 1 MHz backscatter simülasyon şeması
│       ├── pasif_etiket_v2_sim.cir       # SPICE netlist
│       └── kos_spice_rapor.py            # Python + libngspice.so otomatik grafik/FFT üretici
├── positioning/
│   └── faz_konum_motoru.py               # AoA faz dizisi / RSSI / SAR konum çözücü
├── demo_3d_warehouse/
│   └── index.html                        # Etkileşimli 3B pasif depo simülasyonu (tek HTML)
└── docs/
    ├── PASIF_IOT_PLANI.md                # BTK ETSI 865–868 MHz mimari & sistem planı
    └── images/                           # PCB renderları ve ngspice grafikleri
```

---

## Hızlı Başlangıç (KiCad 10 + Simülasyon + Test)

### 1) KiCad 10'da PCB ve Canlı SPICE Simülasyonunu Açma
1. **PCB:** `hardware/v3_pic10lf322/pasif_etiket_v3.kicad_pro` dosyasını KiCad 10 ile aç → **PCB Editor**'de **`B`** tuşuna bas (`B.Cu` toprak düzlemi dolar) → **`Alt+3`** ile 3B görünümü incele.
2. **Canlı SPICE Simülatör:** `simulation/spice_kicad10/pasif_etiket_v3_sim.kicad_sch` dosyasını aç → **Inspect → Simulator → Run (`F5`)** → `V(/V_RECT)`, `V(/VDD_MCU)`, `V(/RF_BAL)` ve `V(/SW_CTRL)` sinyallerini ekle. *(Linux Türkçe yerel ayarında `SIN` hatası görürseniz KiCad'i `LC_ALL=C kicad` ile başlatın.)*

### 2) Konumlandırma Motoru & 3B Demo
```bash
python3 positioning/faz_konum_motoru.py --self-test
# Ardından demo_3d_warehouse/index.html dosyasını tarayıcıda açın.
```

### 3) Masaüstü Laboratuvar Testi (4 Adım)
1. **Anten & Pi-Uyum (NanoVNA):** `R0` (`0 Ω`) sökükken `J1` (U.FL) üzerinden 866,5 MHz `S11` çukurunu doğrula (gerekirse dipol uçlarını 1–2 mm kırp).
2. **RF → DC Şarj (Multimetre):** `R0`'ı lehimle, 868 MHz verici (`SX1262` CW modu veya ETSI UHF RFID okuyucu) karşısında `TP_VR` ucunda `2,3–3,3 V DC` ölç.
3. **Yazılım Yükleme (ICSP):** PICkit 3/4/5'i karttaki 5 `ICSP` padine (`MCLR, VDD, GND, DAT, CLK`) bağlayıp `firmware/pic10lf322/firmware_pic10lf322_backscatter.c` kodunu yükle.
4. **Canlı Backscatter (RTL-SDR):** PC'de `SDR#` / `GQRX` açıp **`867,0 MHz`** (`866,5 + 0,5 MHz`) yan bandında pilsiz kartın ID paketlerini canlı izle.

---

## RF Bandı & 5G Ambient IoT Notu

* **Neden `866,5 MHz`?** Türkiye'de `3,5 GHz` (n78) 5G bandında bireysel yayın yapmak BTK iznine tabidir ve `3,5 GHz`'de dalga boyu küçüldüğü için pilsiz RF hasat menzili ciddi biçimde düşer. **`865–868 MHz` (ETSI UHF RFID / SRD)** bandı ise Türkiye'de **lisanssızdır** (UHF RFID okuyucular 2 W ERP'ye kadar serbesttir) ve 3GPP Release 19 **5G-Advanced Sub-GHz Ambient IoT** etiketleriyle aynı enerji hasadı / backscatter fiziğini paylaşır.
* **Ticari Kıyas:** Seri üretimde yalnızca sabit ID için fabrikasyon tek-silikon UHF RFID sticker'lar (`Impinj M730 / NXP UCODE 9`) `$0,04–$0,08` maliyetindedir. Bu açık kaynaklı v3 PCB tasarımı ise **programlanabilir MCU (`PIC10LF322`), özel backscatter protokolleri, sensör entegrasyonu ve bağımsız Ar-Ge prototipleme** amacıyla geliştirilmiştir (~`$3,85` tekli prototip, ~`$2,20–$2,80` @ 1.000 adet).

---

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile açık kaynak olarak sunulmuştur.
