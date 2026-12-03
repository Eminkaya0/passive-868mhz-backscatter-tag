# v4 Ultra-İnce Esnek PCB (0,11 mm Polyimide FPC) — Balunsuz T-Match 866,5 MHz Etiket

Bu tasarım (`antigravity/pasif_pcb_v4/`), v3'ü hem **fiziksel olarak 3 kat inceltip %62 küçülten** hem de **balun (`T1`) ve Pi-uyum ağını (`C1/L1/C2`) tamamen silerek `~5 dB` daha yüksek hassasiyet** kazandıran v4 esnek (flex) etiket prototipidir.

---

## 1. v3 (Rijit FR-4) → v4 (Esnek Polyimide FPC) Kıyaslama

| Özellik | v3 (`FR-4`) | **v4 (`Polyimide FPC`)** | Kazanım |
|---|---|---|---|
| **Bitmiş etiket boyutu** | `86 × 34 mm` (`29,2 cm²`) | **`68 × 16 mm`** (`10,9 cm²`) *(+10 mm kesilebilir ICSP kulakçığı)* | **%62 daha küçük alan** |
| **Toplam kalınlık** | `~2,5 mm` (1,6 mm FR-4) | **`~0,85–0,95 mm`** (`0,11 mm` PI FPC + `0402`/`DFN-8`/`SOT-323`) | **~3× daha ince, bükülebilir!** |
| **Empedans uyumu** | `T1` Balun + `C1/L1/C2` Pi-uyum | **Doğrudan `T-Match` eşlenik dipol (`a=36 mm, b=4,0 mm`)** | **Balun & bobin YOK!** |
| **Parça sayısı & BOM** | 24 parça (`~$3,85`) | **18 parça (`~$2,57`)** | **%33 daha ucuz** |
| **`-10 dBm` (`~5,2 m`) DC voltaj (`ngspice`, 100 kΩ)** | `0,85 V` *(1,2 dB balun kaybıyla)* | **`2,16 V`** (`+154%` artış!) | **~5 dB (~1,8×) daha uzun menzil** |
| **`-8 dBm` (`~4,1 m`) DC voltaj (`ngspice`, 100 kΩ)** | `1,20 V` | **`2,98 V`** *(soğuk başlatma uyanışı doğrulandı!)* | — |
| **KiCad 10.0.8 DRC** | 0 hata, 0 bağlantısız | **0 hata, 0 bağlantısız** (`B.Cu` GND dolu Gerber doğrulandı) | Üretime hazır |

---

## 2. T-Match Eşlenik Anten Fiziği & `ngspice-45.2` Sentezi

1. **Doğrultucu giriş empedansı (`ngspice-45.2` harmonik DFT):** 4-kademeli `SMS7630` doğrultucusunun (`0,25 pF` pad paraziti dahil) `866,5 MHz`'deki gerçek büyük-sinyal giriş empedansı:
   $$Z_{\text{rect}} = 26,3 - j\,278,4\,\Omega \quad (C_{\text{eq}} \approx 0,66\text{ pF})$$
2. **Hedef eşlenik anten empedansı:** $Z_{\text{ant}}^* = 26,3 + j\,278,4\,\Omega$ ($L_{\text{eq}} \approx 51,1\text{ nH}$).
3. **Marrocco T-Match sentezi (`0,11 mm` Polyimide, $\varepsilon_{\text{eff}} \approx 1,18$):**
   * Ana meandır dipol uzunluğu: $L_{\text{eff}} = 120,0\text{ mm}$ (`68 × 16 mm` içine kıvrılmış), genişlik $w_1 = 2,2\text{ mm}$
   * T-Match paralel döngüsü: uzunluk **$a = 36,0\text{ mm}$**, ara mesafe **$b = 4,0\text{ mm}$**, kol genişliği $w_2 = 0,8\text{ mm}$
   * Çift-hat empedansı $Z_0 = 274,8\,\Omega$, akım adım faktörü $(1+\alpha)^2 = 6,26$
   * **Elde edilen anten empedansı:** $Z_{\text{ant}}(866,5\text{ MHz}) = \mathbf{25,4 + j\,279,0\,\Omega}$ → **$|S_{11}| = -33,8\text{ dB}$ (`%99,96` güç aktarımı!)**, **`28,5 MHz`** `-10 dB` bant genişliği!
4. **Yüzey kayması (Detuning) uyarısı:** Karton koli üstünde ($\varepsilon_{\text{eff}} \approx 1,28$) rezonans `852 MHz`'e kayar ama `866,5 MHz`'de hâlâ **`-10,0 dB`** (%90 aktarım) korunur. Kalın plastik yüzeyler ($\varepsilon_{\text{eff}} \approx 1,40$) için iki dipol kanat ucundan 3–4 mm kısaltarak kolayca yeniden `866,5 MHz`'e çekilebilir.

---

## 3. Üretim & Programlama (JLCPCB Flex PCB)
1. **Flex PCB Siparişi:** `uretim/pasif_etiket_v4_flex_gerber.zip` dosyasını JLCPCB'ye yükle → **Material: Flex (Polyimide)**, **Layers: 2**, **Thickness: `0,11 mm`** *(isteğe bağlı: `x = 13..56 mm, y = 8..14 mm` devre adasının altına `0,15 mm` PI stiffener ekleyebilirsin; katlanırken lehim çatlamasını önler!)*.
2. **Programlama & Kesim:** Sağdaki `10 mm` **ICSP kulakçığından** (`MCLR, VDD, GND, DAT, CLK`) `firmware_pic10lf322_backscatter.c` kodunu yükle → test et → `CUT` çizgisinden makasla kes → elinde **`68 × 16 × 0,85 mm`** bükülebilir pilsiz barkod etiketi kalsın!
3. **KiCad 10 SPICE Simülasyonu:** `pasif_etiket_v4_sim.kicad_sch` dosyasını aç → **Inspect → Simulator → Run (`F5`)** → `-8 dBm` (`~4,1 m`) gibi zayıf bir RF sinyalinde bile balunsuz/bobinsiz `PIC10LF322` uyanışını canlı izle.
