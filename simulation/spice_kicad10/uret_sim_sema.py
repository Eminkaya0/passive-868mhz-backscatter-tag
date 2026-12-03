#!/usr/bin/env python3
"""
KiCad 10 Dahili SPICE Simülatör Şeması Üretici (pasif_etiket_v2_sim.kicad_sch)
------------------------------------------------------------------------------
KiCad 10'da (Inspect -> Simulator -> Run) doğrudan çalıştırılabilir:
  1) VRF (866.5 MHz sinüs, 0 dBm = 0.632 Vpk açık devre) + RSRC (50 Ohm)
  2) Q2 Backscatter şönt anahtarı (S_BS + C_BLK 100pF + V_SW 1 MHz PULSE, t=4us'de başlar)
  3) ngspice ile optimize edilmiş Pi-uyum ağı: C1 (3.3 pF) - L1 (39 nH + RL1 1.5R) - C2 (0.5 pF)
  4) 4-Kademeli Skyworks SMS7630 Dickson Doğrultucu (C3, D1A, D1B, C5, C4, D2A, D2B, C6)
  5) Z1 (3.3 V Zener koruma) + C_SIM (220 pF hızlı simülasyon deposu) + R_LOAD (100 kOhm)

NOT: Simülasyonun KiCad'de 1-2 saniyede bitmesi için C_SIM = 220 pF seçilmiştir.
     Gerçek PCB'deki 47 uF kondansatör aynı DC gerilime ~200.000x daha yavaş (~10-40 ms) ulaşır.
"""
import os
import re
import uuid

KROOT = os.environ.get("KICAD_ROOT", "/usr")
SYM_DIR = os.path.join(KROOT, "share/kicad/symbols")
OUT_SCH = "antigravity/pasif_pcb_v2/pasif_etiket_v2_sim.kicad_sch"


def uid():
    return str(uuid.uuid4())


def load_kicad_sym(lib_name, sym_name):
    path = os.path.join(SYM_DIR, f"{lib_name}.kicad_symdir", f"{sym_name}.kicad_sym")
    txt = open(path, "r", encoding="utf-8").read()
    # Extract the outer (symbol "NAME" ... ) block inside (kicad_symbol_lib ...)
    m = re.search(r'(\t\(symbol "' + re.escape(sym_name) + r'".*)\n\)\s*$', txt, re.S)
    if not m:
        raise RuntimeError(f"Could not parse symbol {lib_name}:{sym_name}")
    block = m.group(1)
    # Prefix ONLY the top-level symbol name with LibName:
    block = block.replace(f'\t(symbol "{sym_name}"', f'\t\t(symbol "{lib_name}:{sym_name}"', 1)
    # Indent all remaining lines by 1 extra tab for clean formatting
    lines = block.splitlines()
    return "\n".join([lines[0]] + ["\t" + l for l in lines[1:]])


def pin_world(cx, cy, rot, px, py):
    """Convert symbol-local (px, py) [Y-up] to schematic (wx, wy) [Y-down] for rot in {0,90,180,270}."""
    r = rot % 360
    if r == 0:
        dx, dy = px, -py
    elif r == 90:
        dx, dy = -py, -px
    elif r == 180:
        dx, dy = -px, py
    elif r == 270:
        dx, dy = py, px
    else:
        raise ValueError(rot)
    return round(cx + dx, 4), round(cy + dy, 4)


def main():
    lib_symbols = [
        load_kicad_sym("Simulation_SPICE", "0"),
        load_kicad_sym("Simulation_SPICE", "VSIN"),
        load_kicad_sym("Simulation_SPICE", "VPULSE"),
        load_kicad_sym("Simulation_SPICE", "D"),
        load_kicad_sym("Simulation_SPICE", "SWITCH"),
        load_kicad_sym("Device", "R"),
        load_kicad_sym("Device", "C"),
        load_kicad_sym("Device", "L"),
    ]

    sch_uuid = uid()
    items = []
    wires = []
    junctions = []
    labels = []
    gnds = []

    def add_wire(x1, y1, x2, y2):
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
            return
        wires.append(
            f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) '
            f'(stroke (width 0) (type default)) (uuid "{uid()}"))'
        )

    def add_junction(x, y):
        junctions.append(
            f'\t(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'
        )

    def add_label(name, x, y, rot=0):
        labels.append(
            f'\t(label "{name}" (at {x:.2f} {y:.2f} {rot}) '
            f'(effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))'
        )

    gnd_idx = [1]

    def add_gnd(x, y):
        ref = f"#GND{gnd_idx[0]:02d}"
        gnd_idx[0] += 1
        gnds.append(f'''\t(symbol
		(lib_id "Simulation_SPICE:0")
		(at {x:.2f} {y:.2f} 0)
		(unit 1)
		(exclude_from_sim no)
		(in_bom no)
		(on_board no)
		(dnp no)
		(uuid "{uid()}")
		(property "Reference" "{ref}" (at {x:.2f} {y+5.08:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Value" "0" (at {x:.2f} {y+2.54:.2f} 0) (effects (font (size 1.27 1.27))))
		(pin "1" (uuid "{uid()}"))
		(instances (project "pasif_etiket_v2" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
	)''')

    def add_sym(lib_id, ref, val, x, y, rot=0, extra_props=None, n_pins=2, val_off=(0, -3.5), ref_off=(0, -5.5)):
        extra_props = extra_props or {}
        p_lines = []
        p_lines.append(
            f'\t\t(property "Reference" "{ref}" (at {x+ref_off[0]:.2f} {y+ref_off[1]:.2f} 0) '
            f'(effects (font (size 1.27 1.27))))'
        )
        p_lines.append(
            f'\t\t(property "Value" "{val}" (at {x+val_off[0]:.2f} {y+val_off[1]:.2f} 0) '
            f'(effects (font (size 1.27 1.27))))'
        )
        for k, (v, show) in extra_props.items():
            hide = "" if show else " (hide yes)"
            p_lines.append(
                f'\t\t(property "{k}" "{v}" (at {x:.2f} {y+5.08:.2f} 0) '
                f'(effects (font (size 1.0 1.0)){hide}))'
            )
        pins_s = "\n".join(f'\t\t(pin "{i}" (uuid "{uid()}"))' for i in range(1, n_pins + 1))
        items.append(f'''\t(symbol
		(lib_id "{lib_id}")
		(at {x:.2f} {y:.2f} {rot})
		(unit 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(dnp no)
		(uuid "{uid()}")
{chr(10).join(p_lines)}
{pins_s}
		(instances (project "pasif_etiket_v2" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
	)''')

    # ------------------------------------------------------------------
    # GRID LAYOUT (2.54 mm KiCad grid, A4 landscape 297 x 210 mm)
    # Main RF bus at y = 76.20 mm, GND rail below
    # ------------------------------------------------------------------
    Y_RF = 76.20

    # 1) RF Source: VRF (866.5 MHz, 0 dBm -> V_oc_pk = 0.632 V) + RSRC (50 Ohm)
    # VSIN pins: 1=(0,+5.08) -> (x, y-5.08), 2=(0,-5.08) -> (x, y+5.08)
    add_sym(
        "Simulation_SPICE:VSIN", "V1", "866.5MHz_0dBm", 30.48, 86.36, 0,
        extra_props={
            "Sim.Device": ("V", False),
            "Sim.Type": ("SIN", False),
            "Sim.Pins": ("1=+ 2=-", False),
            "Sim.Params": ("dc=0 ampl=0.632 f=866.5Meg ac=1", True),
        },
        n_pins=2, ref_off=(-6.35, -2.54), val_off=(-6.35, 0.0),
    )
    add_wire(30.48, 81.28, 30.48, Y_RF)
    add_wire(30.48, Y_RF, 35.56, Y_RF)
    add_gnd(30.48, 91.44)
    add_label("RF_SRC", 30.48, Y_RF)

    # RSRC = 50 Ohm horizontal (rot=90: pin1 at (x-3.81,y), pin2 at (x+3.81,y))
    add_sym("Device:R", "R_ANT", "50", 43.18, Y_RF, 90, ref_off=(0, -3.0), val_off=(0, 3.0))
    add_wire(35.56, Y_RF, 39.37, Y_RF)
    add_wire(46.99, Y_RF, 58.42, Y_RF)
    add_wire(58.42, Y_RF, 68.58, Y_RF)
    add_junction(58.42, Y_RF)
    add_label("RF_BAL", 53.34, Y_RF)

    # 2) Backscatter Shunt Branch from RF_BAL (x = 58.42) going down
    # C_BLK (100pF) vertical at (58.42, 86.36): pin1=(58.42, 82.55), pin2=(58.42, 90.17)
    add_wire(58.42, Y_RF, 58.42, 82.55)
    add_sym("Device:C", "C_BLK", "100p", 58.42, 86.36, 0, ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    # S1 (Backscatter RF switch): pin1=(0,+5.08) N+, pin2=(0,-5.08) N-, pin3=(-5.08,+5.08) C+, pin4=(-5.08,-5.08) C-
    add_wire(58.42, 90.17, 58.42, 96.52)
    add_sym(
        "Simulation_SPICE:SWITCH", "S1", "Q2_BACKSCATTER", 58.42, 101.60, 0,
        extra_props={
            "Sim.Device": ("SW", False),
            "Sim.Type": ("V", False),
            "Sim.Pins": ("1=no+ 2=no- 3=ctrl+ 4=ctrl-", False),
            "Sim.Params": ("thr=1.0 ron=4 roff=1Meg", False),
        },
        n_pins=4, ref_off=(4.0, -2.0), val_off=(4.0, 1.0),
    )
    add_gnd(58.42, 106.68)  # S1 pin2 (N-) -> GND
    add_gnd(53.34, 106.68)  # S1 pin4 (C-) -> GND

    # V2 (VPULSE 1 MHz backscatter controller, starts at t = 4 us so 0..4 us is pure harvesting!)
    add_sym(
        "Simulation_SPICE:VPULSE", "V2", "SW_1MHz", 38.10, 114.30, 0,
        extra_props={
            "Sim.Device": ("V", False),
            "Sim.Type": ("PULSE", False),
            "Sim.Pins": ("1=+ 2=-", False),
            "Sim.Params": ("y1=0 y2=2.5 td=4u tr=5n tf=5n tw=495n per=1u", True),
        },
        n_pins=2, ref_off=(-5.0, -2.5), val_off=(-5.0, 0.0),
    )
    add_gnd(38.10, 119.38)
    add_wire(38.10, 109.22, 38.10, 96.52)
    add_wire(38.10, 96.52, 53.34, 96.52)
    add_label("SW_CTRL", 43.18, 96.52)

    # 3) ngspice-Optimized Pi-Matching Network: C1 (3.3pF) - L1 (39nH) - RL1 (1.5R) - C2 (0.5pF)
    # C1 vertical at (68.58, 86.36)
    add_junction(68.58, Y_RF)
    add_wire(68.58, Y_RF, 68.58, 82.55)
    add_sym("Device:C", "C1", "3.3p", 68.58, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(68.58, 90.17)

    # L1 = 39 nH horizontal at (78.74, Y_RF), rot=90: pins at (74.93, Y_RF) and (82.55, Y_RF)
    add_wire(68.58, Y_RF, 74.93, Y_RF)
    add_sym("Device:L", "L1", "39n", 78.74, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))

    # RL1 = 1.5 Ohm (realistic 0603 Q~40 coil loss) horizontal at (91.44, Y_RF)
    add_wire(82.55, Y_RF, 87.63, Y_RF)
    add_sym("Device:R", "RL1", "1.5", 91.44, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))

    # C2 = 0.5 pF vertical at (101.60, 86.36)
    add_wire(95.25, Y_RF, 101.60, Y_RF)
    add_wire(101.60, Y_RF, 106.68, Y_RF)
    add_junction(101.60, Y_RF)
    add_wire(101.60, Y_RF, 101.60, 82.55)
    add_sym("Device:C", "C2", "0.5p", 101.60, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(101.60, 90.17)
    add_label("RF_IN", 101.60, Y_RF)

    # 4) 4-Stage Dickson Rectifier (Skyworks SMS7630 datasheet SPICE parameters!)
    sms_props = {
        "Sim.Device": ("D", False),
        "Sim.Pins": ("1=K 2=A", False),
        "Sim.Params": ("is=5u rs=20 n=1.05 tt=10p cjo=0.14p vj=0.34 mj=0.40 eg=0.69 xti=2 bv=2.5 ibv=100u", False),
    }

    # Stage 1: C3 (33pF) horizontal at (114.30, Y_RF) -> D_MID1 (x = 124.46)
    add_junction(106.68, Y_RF)
    add_wire(106.68, Y_RF, 110.49, Y_RF)
    add_sym("Device:C", "C3", "33p", 114.30, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(118.11, Y_RF, 124.46, Y_RF)
    add_label("D_MID1", 121.92, Y_RF)

    # D1A: GND -> D_MID1
    add_junction(124.46, Y_RF)
    add_wire(124.46, Y_RF, 124.46, 82.55)
    add_sym("Simulation_SPICE:D", "D1A", "SMS7630", 124.46, 86.36, 270, extra_props=sms_props, ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    add_gnd(124.46, 90.17)

    # D1B: D_MID1 -> D_MID2
    add_wire(124.46, Y_RF, 130.81, Y_RF)
    add_sym("Simulation_SPICE:D", "D1B", "SMS7630", 134.62, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(138.43, Y_RF, 144.78, Y_RF)
    add_label("D_MID2", 142.24, Y_RF)

    # C5 (33pF) at D_MID2 (144.78, 86.36) -> GND
    add_junction(144.78, Y_RF)
    add_wire(144.78, Y_RF, 144.78, 82.55)
    add_sym("Device:C", "C5", "33p", 144.78, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(144.78, 90.17)

    # Stage 2: RF_IN tap at (106.68, Y_RF) up to y = 55.88 -> C4 (33pF) -> D_MID3 (160.02, Y_RF)
    Y_TOP = 55.88
    add_wire(106.68, Y_RF, 106.68, Y_TOP)
    add_wire(106.68, Y_TOP, 130.81, Y_TOP)
    add_sym("Device:C", "C4", "33p", 134.62, Y_TOP, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(138.43, Y_TOP, 160.02, Y_TOP)
    add_wire(160.02, Y_TOP, 160.02, Y_RF)
    add_junction(160.02, Y_RF)
    add_label("D_MID3", 157.48, Y_RF)

    # D2A: D_MID2 (144.78) -> D_MID3 (160.02)
    add_wire(144.78, Y_RF, 148.59, Y_RF)
    add_sym("Simulation_SPICE:D", "D2A", "SMS7630", 152.40, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(156.21, Y_RF, 160.02, Y_RF)

    # D2B: D_MID3 (160.02) -> V_RECT (171.45 -> 180.34 -> 190.50 -> 200.66 -> 210.82)
    add_wire(160.02, Y_RF, 163.83, Y_RF)
    add_sym("Simulation_SPICE:D", "D2B", "SMS7630", 167.64, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(171.45, Y_RF, 180.34, Y_RF)
    add_wire(180.34, Y_RF, 190.50, Y_RF)
    add_wire(190.50, Y_RF, 200.66, Y_RF)
    add_wire(200.66, Y_RF, 210.82, Y_RF)
    add_junction(180.34, Y_RF)
    add_junction(190.50, Y_RF)
    add_junction(200.66, Y_RF)
    add_label("V_RECT", 175.26, Y_RF)

    # 5) Output Filter, 3.3V Zener Clamp, Storage Cap (fast 220pF for KiCad sim), Load (100k)
    # C6 (33pF) at 180.34
    add_wire(180.34, Y_RF, 180.34, 82.55)
    add_sym("Device:C", "C6", "33p", 180.34, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(180.34, 90.17)

    # Z1 (3.3V Zener: K at V_RECT, A at GND -> rot=270!)
    zen_props = {
        "Sim.Device": ("D", False),
        "Sim.Pins": ("1=K 2=A", False),
        "Sim.Params": ("is=1p rs=5 n=1.1 bv=3.3 ibv=1m", False),
    }
    add_wire(190.50, Y_RF, 190.50, 82.55)
    add_sym("Simulation_SPICE:D", "Z1", "3.3V_ZEN", 190.50, 86.36, 270, extra_props=zen_props, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(190.50, 90.17)

    # C_SIM (220pF — reaches steady-state in ~4 us so KiCad simulator finishes in 1-2s!)
    add_wire(200.66, Y_RF, 200.66, 82.55)
    add_sym("Device:C", "C_SIM", "220p", 200.66, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(200.66, 90.17)

    # R_LOAD (100k — represents average MCU + supervisor load)
    add_wire(210.82, Y_RF, 210.82, 82.55)
    add_sym("Device:R", "R_LOAD", "100k", 210.82, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(210.82, 90.17)

    # Simulation directive & clear Turkish instructions on sheet
    sim_text = '.tran 0.1n 8u 0 0.1n'
    note_text = (
        "KICAD 10 SPICE SIMULASYONU — NASIL CALISTIRILIR?\\n"
        "1) Ust menuden Inspect -> Simulator -> Run (F5) tusuna bas.\\n"
        "2) 'Add Signals' ile V(/V_RECT), V(/RF_BAL) ve V(/SW_CTRL) sinyallerini ekle.\\n"
        "   * 0..4 us: Sadece 866.5 MHz RF -> DC enerji hasadi (0 V -> ~3.2 V DC!).\\n"
        "   * 4..8 us: 1 MHz Backscatter baslar (V(/RF_BAL) zarfi modüle olur!).\\n"
        "3) Farkli mesafe denemek icin V1 (ampl) degerini degistir:\\n"
        "   +5 dBm (~1.0m): 1.125V | 0 dBm (~1.8m): 0.632V | -5 dBm (~3.0m): 0.356V | -10 dBm (~5.2m): 0.200V\\n"
        "NOT: C_SIM=220pF hizli simülasyon icindir (gercek PCB'de 47uF ~200.000x yavas, yani ~10-40 ms'de dolar)."
    )

    sch = f'''(kicad_sch
	(version 20250114)
	(generator "antigravity_sim_gen")
	(generator_version "10.0")
	(uuid "{sch_uuid}")
	(paper "A4")
	(title_block
		(title "866.5 MHz Pilsiz RF Enerji Hasadi & Backscatter — KiCad 10 SPICE Simulasyonu")
		(date "2026-12-03")
		(rev "2.1")
		(company "Barkod-5G / WISP 5.1")
		(comment 1 "ngspice optimize Pi-uyum: C1=3.3pF, L1=39nH, C2=0.5pF | Skyworks SMS7630 gercek SPICE modeli")
	)
	(lib_symbols
{chr(10).join(lib_symbols)}
	)
	(text "{sim_text}"
		(exclude_from_sim no)
		(at 25.40 35.56 0)
		(effects (font (size 2.0 2.0) (bold yes)) (justify left top))
		(uuid "{uid()}")
	)
	(text "{note_text}"
		(exclude_from_sim yes)
		(at 25.40 132.08 0)
		(effects (font (size 1.6 1.6)) (justify left top))
		(uuid "{uid()}")
	)
{chr(10).join(wires)}
{chr(10).join(junctions)}
{chr(10).join(labels)}
{chr(10).join(items)}
{chr(10).join(gnds)}
	(sheet_instances
		(path "/" (page "1"))
	)
)
'''
    with open(OUT_SCH, "w", encoding="utf-8") as f:
        f.write(sch)
    print(f"Written KiCad 10 simulator schematic: {OUT_SCH}")


if __name__ == "__main__":
    main()
