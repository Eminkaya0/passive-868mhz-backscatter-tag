# v3 Single-Capacitor Ultra-Low-Power 866.5 MHz Backscatter Tag (`PIC10LF322`)

This v3 design (`antigravity/pasif_pcb_v3/`) replaces the v2 `MSP430FR2433` (`TSSOP-20`, ~$1.80, ~1 mA active) with a **Microchip `PIC10LF322-I/OT`** (`SOT-23-6`, ~$0.45–$0.55, **25 µA/MHz**, **20 nA sleep**), shrinks the PCB to **`86 × 34 mm`**, cuts storage capacitance **4.7×** (single **`10 µF`** ceramic capacitor instead of `47 µF`), and verifies cold-start wake-up + backscatter in **KiCad 10 (`ngspice-45.2`)**.

---

## 1. MCU Evaluation & Single-Capacitor Energy Budget

A single storage capacitor $C_{\text{ST}} = 10\,\mu\text{F}$ switching ON at $V_{\text{ON}} = 2.4\text{ V}$ and cutting off at $V_{\text{OFF}} = 1.85\text{ V}$ provides:

$$E_{\text{avail}} = \frac{1}{2} C_{\text{ST}} (V_{\text{ON}}^2 - V_{\text{OFF}}^2) = 11.69\,\mu\text{J}$$

Comparing a **cold wake-up + 64-bit backscatter burst (`1.6 ms` @ `40 kbps` + `0.016 µJ` RF switch gate charge)** across MCU candidates:

| MCU | Pkg | Est. Price | $V_{\min}$ | Active Current | Sleep | Total Burst Energy | `10 µF` Droop | Safety Margin | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **PIC10LF322** *(1 MHz / 250 kHz NCO)* | **SOT-23-6** | **$0.45–0.55** | **1.80 V** | **~35 µA** | **20 nA** | **0.14 µJ** | **5.9 mV** | **82.0×** | **BEST POWER** |
| **PIC10LF322** *(4 MHz / 500 kHz NCO)* | **SOT-23-6** | **$0.45–0.55** | **1.80 V** | **~120 µA** | **20 nA** | **0.45 µJ** | **18.9 mV** | **25.9×** | **SELECTED** |
| **TI MSPM0C1104** *(4 MHz)* | SOT-23-8 | **$0.16–0.25** | **1.62 V** | ~350 µA | 200 nA | 1.78 µJ | 75.2 mV | 6.6× | Best >10k volume cost |
| **ATtiny202** *(4 MHz)* | SOIC-8 | $0.40–0.50 | 1.80 V | ~320 µA | 100 nA | 1.28 µJ | 54.1 mV | 9.1× | Larger pkg, ~2.8× power |
| **MSP430FR2433** *(v2 baseline, 8 MHz)* | TSSOP-20 | $1.50–2.10 | 1.80 V | ~1000 µA | 300 nA | 3.56 µJ | 153.1 mV | 3.3× | Overkill / expensive |
| **WCH CH32V003** *(2 MHz)* | SOP-8 | $0.10–0.15 | **2.80 V** | ~500 µA | 11 µA | 2.66 µJ | 113.3 mV | **0×** | **DISQUALIFIED** (browns out!) |

* **Why `PIC10LF322-I/OT` wins:**
  1. **Lowest active + sleep current (`25 µA/MHz`, `20 nA` sleep):** An entire 64-bit backscatter packet burns **`0.14–0.45 µJ`**, giving **`26×–82×` margin** on a single `10 µF` ceramic capacitor (only `6–19 mV` droop!).
  2. **Hardware `NCO1` on Pin 4 (`RA2`):** Generates a clean `250 kHz` or `500 kHz` backscatter subcarrier (`866.5 ± 0.25/0.5 MHz`) in pure hardware while the CPU idles/steps bits.
  3. **Instant cold boot (`< 50 µs`):** With `PWRTE = OFF` and `BOREN = OFF` in config bits, there is no 64 ms power-up delay and no internal brownout drain.
  4. **6-pin `SOT-23-6`:** Tiny footprint, hand-solderable, ~70% cheaper than MSP430FR2433.

---

## 2. Single-Capacitor Cold-Start Circuit (`150 nA` Leakage)

To prevent MCU startup leakage from stalling weak RF harvesting (`-10 dBm`), v3 uses a **zero-ambiguity 150 nA high-side load switch**:
1. **`V_RECT < 2.33 V`:** `U1 (TI TPS3839G25)` holds `/RESET` **LOW** → `Q3 (BSS138)` is **OFF** → `R_PU (10 MΩ)` holds `Q1 (Si1013 P-MOSFET)` gate at `V_RECT` → **`Q1` is 100% OFF** (`VDD_MCU = 0 V`). Total cold-start draw is only **`~160 nA`**.
2. **`V_RECT ≥ 2.33 V`:** `U1` snaps `/RESET` **HIGH** → `Q3` pulls `Q1` gate to **GND** → **`Q1` snaps ON** → `PIC10LF322` wakes in `< 50 µs`, transmits its 64-bit backscatter packet (`1.6 ms`), and enters **`20 nA` SLEEP**.

**Cold-Start Charge Time of Single `10 µF` Capacitor (`0 V → 2.4 V`, from real `ngspice-45.2` harvest power):**
* **`0 dBm` (`~1.6 m`, `450 µW`):** `~64 ms` cold start
* **`-5 dBm` (`~2.9 m`, `180 µW`):** `~160 ms` cold start
* **`-7 dBm` (`~3.7 m`, `83 µW`):** `~347 ms` cold start
* **`-10 dBm` (`~5.2 m`, `36 µW`):** `~800 ms` cold start

---

## 3. v3 Bill of Materials (BOM — ~\$2.90 Total @ 100 pcs)

| Ref | Part / MPN | Package | Qty | Notes |
|---|---|---|---:|---|
| PCB | `pasif_etiket_v3.kicad_pcb` (`86 × 34 mm`, 2-layer FR-4 `1.6 mm`) | — | 5 | KiCad 10 DRC: **0 errors, 0 unconnected** |
| T1 | Johanson **0896BM15A0001** (868/915 MHz 1:1 Balun) | 0805 6-pin | 1 | Center dipole feed |
| J1 | Hirose **U.FL-R-SMT-1** | U.FL SMT | 1 | NanoVNA test port (DNP in production) |
| R0 | `0 Ω` | 0603 | 1 | VNA isolation bridge |
| C1, L1, C2 | `3.3 pF C0G`, `39 nH` high-Q (`LQW18AN39N`), `0.5 pF C0G` (or DNP) | 0603 | 3 | `ngspice-45.2` tuned for 866.5 MHz |
| D1, D2 | Skyworks **SMS7630-005LF** (dual series RF Schottky) | SOT-23 | 2 | 4-stage Dickson multiplier |
| C3–C6, C_BLK | `100 pF` C0G/NP0 | 0603 | 5 | Low-loss RF pump + backscatter coupling |
| Z1 | `3.3 V` low-leakage Zener (`MM3Z3V3T1G`) | 0603 | 1 | Over-voltage protection at close range |
| **C_ST** | **`10 µF` 6.3 V X5R/X7R (low leakage)** | **0805** | **1** | **Single energy-storage capacitor** |
| U1 | TI **TPS3839G25** (`150 nA`, `2.33 V` `/RESET`) | SOT-23-3 | 1 | Nanopower voltage supervisor |
| Q3 | **BSS138** (N-MOSFET inverter) | SOT-23 | 1 | Drives `Q1` gate LOW when `V_RECT ≥ 2.33 V` |
| R_PU | `10 MΩ` | 0603 | 1 | Keeps `Q1` OFF during cold-start (`230 nA` ON) |
| Q1 | Vishay **Si1013R** (or `DMG2305UX`, low-$V_{GS(th)}$ P-MOSFET) | SOT-23 | 1 | High-side cold-start load switch |
| **U2** | **Microchip `PIC10LF322-I/OT`** | **SOT-23-6** | **1** | **`25 µA/MHz`, `20 nA` sleep, hardware `NCO1`** |
| C7 | `100 nF` X7R | 0603 | 1 | MCU local decoupling |
| Q2 | **BF1212** (or low-$C_{oss}$ RF NMOS) | SOT-23 | 1 | Backscatter shunt modulator |
| R_G, R_PD | `10 kΩ`, `1 MΩ` | 0603 | 2 | Gate RF isolation + cold-start pull-down |

---

## 4. How to Open & Simulate v3 in KiCad 10
1. **PCB:** Open `pasif_etiket_v3.kicad_pro` in KiCad 10 → open **PCB Editor** → press **`B`** to fill the `B.Cu` local ground plane (top antenna area stays 100% copper-free).
2. **Live SPICE Cold-Start Simulation:** Open `pasif_etiket_v3_sim.kicad_sch` → **Inspect → Simulator → Run (`F5`)** → plot **`V(/V_RECT)`**, **`V(/VDD_MCU)`**, **`V(/RF_BAL)`**, and **`V(/SW_CTRL)`** to watch the single capacitor charge `0 → 2.35 V`, snap `VDD_MCU` ON, wake `PIC10LF322`, and modulate 866.5 MHz backscatter without brownout.
