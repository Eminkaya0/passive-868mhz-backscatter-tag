# 866,5 MHz Pilsiz Backscatter Etiket v2 — Üretim, BOM ve NanoVNA/RTL-SDR Test Rehberi

Bu proje (`antigravity/pasif_pcb_v2/`), **WISP 5.1** mimarisinin **Türkiye BTK 865–868 MHz ETSI** bandına uyarlanmış, v1'deki 5 kritik RF hatasının tamamı giderilmiş v2 tasarımıdır.

## 1. v1 → v2 Düzeltilen 5 Kritik RF/Donanım Farkı
1. **Merkez-beslemeli simetrik 866,5 MHz dipol (~58 mm / kol):** Üst yarı (`y = 0..17,5 mm`) tamamen topraksız anten keep-out alanıdır; sol (`ANT_P`) ve sağ (`ANT_N`) kolları tam ortada `T1` balun'a `< 3,5 mm` simetrik hatlarla girer.
2. **1:1 RF Balun (`T1: Johanson 0896BM15A0001`):** Dengeli dipolü `B.Cu` lokal toprak düzlemine göre tek-uçlu `50 Ω` (`RF_BAL`) hatta dönüştürür.
3. **NanoVNA Test Portu (`J1: U.FL`) + `R0 (0 Ω)` + Pi-Uyum (`C1–L1–C2`):** `R0` sökülüp `J1`'e NanoVNA bağlanarak önce anten $S_{11}$'i, ardından `T1` ayrılıp doğrultucu $S_{11}$'i ölçülür ve `C1/L1/C2` ile 866,5 MHz'de $<-15\text{ dB}$'ye ayarlanır.
4. **Soğuk-Başlatma Güvenli Backscatter (`Q2 + C_BLK + R_PD 1M`):** `ADG902` CMOS kısa devre hatası yerine `BF1212` / RF NMOS şönt modülatörü kullanılır; `R_PD = 1 MΩ` nedeniyle `VDD = 0 V` iken `Q2` kesinlikle kapalı kalır.
5. **Gerçek Soğuk Başlatma + 4-Kademe Dickson:** `2× SMS7630-005LF` (çift seri SOT-23) + `4× 100 pF C0G` + `Z1 (3,3 V)` + `C_ST (47 µF)` + `U1 (TPS3839)` + `Q1 (Si1013 P-MOSFET yük anahtarı)` + `U2 (MSP430FR2433 TSSOP-20)` + `SBW` programlama padleri + opsiyonel `SOL_P/SOL_G` iç mekan güneş hücresi girişi.

---

## 2. Tam v2 Malzeme Listesi (BOM — JLCPCB PCBA / Özdisan)

| Ref | Parça / MPN | Kılıf | Adet | Not |
|---|---|---|---:|---|
| PCB | `pasif_etiket_v2.kicad_pcb` (`86 × 42 mm`, 2 katman FR-4 `1,6 mm`, 1 oz bakır) | — | 5 | JLCPCB / yerli PCB (~5 $ + kargo) |
| T1 | Johanson **0896BM15A0001** (868/915 MHz 1:1 Balun) | 0805 6-pin | 1 | Alternatif: `0896BM15E0025` |
| J1 | Hirose **U.FL-R-SMT-1** | U.FL SMT | 1 | NanoVNA test portu (seri üretimde DNP) |
| R0 | `0 Ω` (test köprüsü) | 0603 | 1 | Anten ölçerken sökülür |
| C1, L1, C2 | `3,3 pF C0G`, `39 nH` yüksek-Q (ör. LQW18AN39N), `0,5 pF C0G` (veya DNP) | 0603 | 3 | `ngspice-45.2` ile 866,5 MHz optimize edildi; VNA ile ince ayarlanır |
| D1, D2 | Skyworks **SMS7630-005LF** (çift seri RF Schottky) | SOT-23 | 2 | JLCPCB/LCSC kütüphanesinde mevcut |
| C3, C4, C5, C6, C_BLK | `100 pF` C0G/NP0 (düşük kayıp) | 0603 | 5 | RF pompa + AC kuplaj |
| Z1 | `3,3 V` düşük kaçaklı Zener (ör. `MM3Z3V3T1G` / `BZT52C3V3`) | 0603/SOD-323 | 1 | Yüksek RF gücü koruması |
| C_ST | `47 µF` 6,3 V X5R/tantal (düşük kaçaklı!) | 0805 | 1 | Enerji deposu |
| D_SOL | `BAT54` (opsiyonel — yalnız `SOL_P` güneş hücresi takılırsa) | 0603/SOT-23 | 1 | Ters akım engelleme |
| U1 | **Aktif-HIGH** ultra-düşük akımlı süpervizör (ör. Ablic **S-80822CNNB** / onsemi **NCP302HSN22T1G** — veya TI `TPS3839G25` + 1× N-MOSFET inverter) | SOT-23 | 1 | 2,2 V eşik (< 1 µA); `V_RECT < 2,2 V` iken HIGH (`Q1` kapalı), `≥ 2,2 V` olunca LOW (`Q1` açık) |
| Q1 | Vishay **Si1013R** (veya `DMG2305UX`, düşük $V_{GS(th)}$ P-MOSFET) | SOT-23 | 1 | Soğuk başlatmada MCU'yu tam izole eder |
| U2 | TI **MSP430FR2433IPW20** (FRAM, TSSOP-20) | TSSOP-20 | 1 | Özdisan / JLCPCB stoklu; elde lehimlenebilir |
| C7 | `100 nF` X7R | 0603 | 1 | MCU dekuplaj |
| Q2 | **BF1212** veya **SKY13351** / düşük $C_{oss}$ RF NMOS (`DMN2058` ilk test için) | SOT-23 | 1 | Backscatter şönt modülatörü |
| R_G, R_PD | `10 kΩ`, `1 MΩ` | 0603 | 2 | RF izolasyon + soğuk başlatma pull-down |

> **Önemli not (U1 çıkış polaritesi ve pin dizilimi):** P-MOSFET `Q1`'in kapısı **LOW**'da iletime geçtiği için `U1` **aktif-HIGH reset** (`V_RECT < 2,2 V` → çıkış HIGH, `Q1` kapalı; `V_RECT ≥ 2,2 V` → çıkış LOW, `Q1` açık) olmalıdır. PCB'deki `U1` SOT-23-3 footprint'i `Pin 1 = GND, Pin 2 = OUT, Pin 3 = V_RECT` dizilimindedir; seçeceğiniz süpervizörün (ör. `S-80822CNNB` veya SOT-23-5 `NCP302HSN22T1G`) datasheet pin dizilimini siparişte mutlaka teyit edin (`TPS3839` aktif-LOW olduğundan doğrudan `Q1` kapısını sürmez, araya küçük bir N-MOSFET inverter ister).

---

## 3. Kart Gelince 4 Adımlı Laboratuvar Doğrulama Prosedürü

1. **Anten ayarı (NanoVNA, ~5 dk):** `R0`'ı lehimlemeden `J1` (U.FL) üzerinden NanoVNA bağla. 866,5 MHz'de rezonans çukurunu (`S11`) gör. Rezonans 866,5 MHz'in altındaysa dipol uçlarından 1–2 mm maket bıçağıyla kısalt; üstündeyse bakır bantla 1–2 mm uzat.
2. **RF → DC enerji hasadı testi (Multimetre):** `R0`'ı lehimle, `U2`'yi henüz takma (veya uyut). Kartı 868 MHz okuyucu/vericiden 1 m öne koy → `TP_VRECT` ile `TP_GND` arasında **2,2–3,3 V DC** görmelisin!
3. **Yazılım yükleme:** TI MSP430 LaunchPad'in SBW pinlerini (`VCC, GND, SBWTDIO, SBWTCK`) karttaki `SBW_*` padlerine bağlayıp `firmware_msp430_backscatter.c` kodunu yükle.
4. **Canlı Backscatter testi (RTL-SDR ~1.500 TL):** PC'de `SDR#` veya `GQRX` açıp `867,5 MHz`'e (866,5 MHz taşıyıcı + 1 MHz yan bant!) bak. Kartı 868 MHz vericinin önüne tuttuğunda **pilsiz kartın her şarj döngüsünde 867,5 MHz'de parlayan ID paketini** canlı göreceksin!
