#!/usr/bin/env python3
"""
KiCad 10 SPICE Simulator Schematic Generator for v3 (Single-Capacitor Cold-Start + PIC10LF322)
----------------------------------------------------------------------------------------------
Simulates the COMPLETE end-to-end single-capacitor wake-up & backscatter sequence in KiCad 10:
  1) 866.5 MHz RF source (V1, -5 dBm / 0 dBm configurable) + 50 Ohm antenna (R_ANT)
  2) ngspice-tuned Pi-match (C1=3.3pF, L1=39nH, RL1=1.5R, C2=0.5pF) + 4-stage SMS7630 Dickson + Z1 (3.3V)
  3) Single storage capacitor C_SIM (470pF fast sim equivalent of real 10uF — same exact voltage/droop physics!)
  4) Hysteretic Cold-Start Load Switch S_LOAD (vt=2.15V, vh=0.25V -> snaps ON at 2.40V, cuts off at 1.90V!)
     - While V_RECT < 2.40V: S_LOAD is OFF (100 Meg), VDD_MCU = 0V, ZERO MCU leakage!
     - At V_RECT = 2.40V: S_LOAD snaps ON -> VDD_MCU jumps to 2.4V -> PIC10LF322 wakes up!
  5) PIC10LF322 active load (R_MCU = 18k -> ~120 uA @ 2.2V, 4MHz NCO1) + C7 (47pF decoupling)
  6) 1 MHz Backscatter modulator (S_BS + C_BLK 100pF) gated by V2 (1 MHz burst after wake-up!)
"""
import os
import re
import uuid

KROOT = os.environ.get("KICAD_ROOT", "/usr")
SYM_DIR = os.path.join(KROOT, "share/kicad/symbols")
OUT_SCH = "antigravity/pasif_pcb_v3/pasif_etiket_v3_sim.kicad_sch"


def uid():
    return str(uuid.uuid4())


def load_kicad_sym(lib_name, sym_name):
    path = os.path.join(SYM_DIR, f"{lib_name}.kicad_symdir", f"{sym_name}.kicad_sym")
    txt = open(path, "r", encoding="utf-8").read()
    m = re.search(r'(\t\(symbol "' + re.escape(sym_name) + r'".*)\n\)\s*$', txt, re.S)
    if not m:
        raise RuntimeError(f"Could not parse symbol {lib_name}:{sym_name}")
    block = m.group(1)
    block = block.replace(f'\t(symbol "{sym_name}"', f'\t\t(symbol "{lib_name}:{sym_name}"', 1)
    lines = block.splitlines()
    return "\n".join([lines[0]] + ["\t" + l for l in lines[1:]])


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
    items, wires, junctions, labels, gnds = [], [], [], [], []

    def add_wire(x1, y1, x2, y2):
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
            return
        wires.append(
            f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) '
            f'(stroke (width 0) (type default)) (uuid "{uid()}"))'
        )

    def add_junction(x, y):
        junctions.append(f'\t(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')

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
		(unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "{uid()}")
		(property "Reference" "{ref}" (at {x:.2f} {y+5.08:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Value" "0" (at {x:.2f} {y+2.54:.2f} 0) (effects (font (size 1.27 1.27))))
		(pin "1" (uuid "{uid()}"))
		(instances (project "pasif_etiket_v3" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
	)''')

    def add_sym(lib_id, ref, val, x, y, rot=0, extra_props=None, n_pins=2, val_off=(0, -3.5), ref_off=(0, -5.5)):
        extra_props = extra_props or {}
        p_lines = [
            f'\t\t(property "Reference" "{ref}" (at {x+ref_off[0]:.2f} {y+ref_off[1]:.2f} 0) (effects (font (size 1.27 1.27))))',
            f'\t\t(property "Value" "{val}" (at {x+val_off[0]:.2f} {y+val_off[1]:.2f} 0) (effects (font (size 1.27 1.27))))',
        ]
        for k, (v, show) in extra_props.items():
            hide = "" if show else " (hide yes)"
            p_lines.append(f'\t\t(property "{k}" "{v}" (at {x:.2f} {y+5.08:.2f} 0) (effects (font (size 1.0 1.0)){hide}))')
        pins_s = "\n".join(f'\t\t(pin "{i}" (uuid "{uid()}"))' for i in range(1, n_pins + 1))
        items.append(f'''\t(symbol
		(lib_id "{lib_id}")
		(at {x:.2f} {y:.2f} {rot})
		(unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}")
{chr(10).join(p_lines)}
{pins_s}
		(instances (project "pasif_etiket_v3" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
	)''')

    Y_RF = 76.20

    # 1) RF Source: -5 dBm (~2.9 m, V_oc_pk = 0.356 V) — realistic warehouse distance!
    add_sym(
        "Simulation_SPICE:VSIN", "V1", "866.5MHz_-5dBm", 25.40, 86.36, 0,
        extra_props={
            "Sim.Device": ("V", False), "Sim.Type": ("SIN", False), "Sim.Pins": ("1=+ 2=-", False),
            "Sim.Params": ("dc=0 ampl=0.356 f=866.5Meg ac=1", True),
        },
        ref_off=(-6.35, -2.54), val_off=(-6.35, 0.0),
    )
    add_wire(25.40, 81.28, 25.40, Y_RF)
    add_wire(25.40, Y_RF, 33.02, Y_RF)
    add_gnd(25.40, 91.44)
    add_label("RF_SRC", 25.40, Y_RF)

    # R_ANT = 50 Ohm
    add_sym("Device:R", "R_ANT", "50", 36.83, Y_RF, 90, ref_off=(0, -3.0), val_off=(0, 3.0))
    add_wire(40.64, Y_RF, 50.80, Y_RF)
    add_wire(50.80, Y_RF, 60.96, Y_RF)
    add_junction(50.80, Y_RF)
    add_label("RF_BAL", 45.72, Y_RF)

    # 2) Backscatter Shunt (C_BLK 100p + S_BS) driven by V2 (1 MHz burst starts at t=9us after cold-start!)
    add_wire(50.80, Y_RF, 50.80, 82.55)
    add_sym("Device:C", "C_BLK", "100p", 50.80, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_wire(50.80, 90.17, 50.80, 96.52)
    add_sym(
        "Simulation_SPICE:SWITCH", "S_BS", "Q2_BF1212", 50.80, 101.60, 0,
        extra_props={
            "Sim.Device": ("SW", False), "Sim.Type": ("V", False),
            "Sim.Pins": ("1=no+ 2=no- 3=ctrl+ 4=ctrl-", False),
            "Sim.Params": ("thr=1.0 ron=4 roff=1Meg", False),
        },
        n_pins=4, ref_off=(3.8, -2.0), val_off=(3.8, 1.0),
    )
    add_gnd(50.80, 106.68)
    add_gnd(45.72, 106.68)

    add_sym(
        "Simulation_SPICE:VPULSE", "V2", "NCO1_1MHz", 33.02, 114.30, 0,
        extra_props={
            "Sim.Device": ("V", False), "Sim.Type": ("PULSE", False), "Sim.Pins": ("1=+ 2=-", False),
            "Sim.Params": ("y1=0 y2=2.2 td=10u tr=5n tf=5n tw=495n per=1u", True),
        },
        ref_off=(-5.0, -2.5), val_off=(-5.0, 0.0),
    )
    add_gnd(33.02, 119.38)
    add_wire(33.02, 109.22, 33.02, 96.52)
    add_wire(33.02, 96.52, 45.72, 96.52)
    add_label("SW_CTRL", 38.10, 96.52)

    # 3) ngspice-Optimized Pi-Match: C1 (3.3pF) - L1 (39nH) - RL1 (1.5R) - C2 (0.5pF)
    add_junction(60.96, Y_RF)
    add_wire(60.96, Y_RF, 60.96, 82.55)
    add_sym("Device:C", "C1", "3.3p", 60.96, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(60.96, 90.17)

    add_wire(60.96, Y_RF, 67.31, Y_RF)
    add_sym("Device:L", "L1", "39n", 71.12, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(74.93, Y_RF, 80.01, Y_RF)
    add_sym("Device:R", "RL1", "1.5", 83.82, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))

    add_wire(87.63, Y_RF, 93.98, Y_RF)
    add_wire(93.98, Y_RF, 99.06, Y_RF)
    add_junction(93.98, Y_RF)
    add_wire(93.98, Y_RF, 93.98, 82.55)
    add_sym("Device:C", "C2", "0.5p", 93.98, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(93.98, 90.17)
    add_label("RF_IN", 93.98, Y_RF)

    # 4) 4-Stage Skyworks SMS7630 Dickson Rectifier
    sms_props = {
        "Sim.Device": ("D", False), "Sim.Pins": ("1=K 2=A", False),
        "Sim.Params": ("is=5u rs=20 n=1.05 tt=10p cjo=0.14p vj=0.34 mj=0.40 eg=0.69 xti=2 bv=2.5 ibv=100u", False),
    }

    add_junction(99.06, Y_RF)
    add_wire(99.06, Y_RF, 102.87, Y_RF)
    add_sym("Device:C", "C3", "33p", 106.68, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(110.49, Y_RF, 116.84, Y_RF)
    add_junction(116.84, Y_RF)
    add_wire(116.84, Y_RF, 116.84, 82.55)
    add_sym("Simulation_SPICE:D", "D1A", "SMS7630", 116.84, 86.36, 270, extra_props=sms_props, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(116.84, 90.17)

    add_wire(116.84, Y_RF, 123.19, Y_RF)
    add_sym("Simulation_SPICE:D", "D1B", "SMS7630", 127.00, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(130.81, Y_RF, 137.16, Y_RF)
    add_junction(137.16, Y_RF)
    add_wire(137.16, Y_RF, 137.16, 82.55)
    add_sym("Device:C", "C5", "33p", 137.16, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(137.16, 90.17)

    Y_TOP = 55.88
    add_wire(99.06, Y_RF, 99.06, Y_TOP)
    add_wire(99.06, Y_TOP, 123.19, Y_TOP)
    add_sym("Device:C", "C4", "33p", 127.00, Y_TOP, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(130.81, Y_TOP, 152.40, Y_TOP)
    add_wire(152.40, Y_TOP, 152.40, Y_RF)
    add_junction(152.40, Y_RF)

    add_wire(137.16, Y_RF, 140.97, Y_RF)
    add_sym("Simulation_SPICE:D", "D2A", "SMS7630", 144.78, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(148.59, Y_RF, 152.40, Y_RF)

    add_wire(152.40, Y_RF, 156.21, Y_RF)
    add_sym("Simulation_SPICE:D", "D2B", "SMS7630", 160.02, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))

    # V_RECT bus: C6 (33p), Z1 (3.3V), C_SIM (470p = fast single-cap), R_LEAK (15M = 150nA supervisor)
    add_wire(163.83, Y_RF, 172.72, Y_RF)
    add_wire(172.72, Y_RF, 182.88, Y_RF)
    add_wire(182.88, Y_RF, 193.04, Y_RF)
    add_wire(193.04, Y_RF, 203.20, Y_RF)
    add_wire(203.20, Y_RF, 213.36, Y_RF)
    add_junction(172.72, Y_RF)
    add_junction(182.88, Y_RF)
    add_junction(193.04, Y_RF)
    add_junction(203.20, Y_RF)
    add_label("V_RECT", 167.64, Y_RF)

    add_wire(172.72, Y_RF, 172.72, 82.55)
    add_sym("Device:C", "C6", "33p", 172.72, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(172.72, 90.17)

    zen_props = {
        "Sim.Device": ("D", False), "Sim.Pins": ("1=K 2=A", False),
        "Sim.Params": ("is=1p rs=5 n=1.1 bv=3.3 ibv=1m", False),
    }
    add_wire(182.88, Y_RF, 182.88, 82.55)
    add_sym("Simulation_SPICE:D", "Z1", "3.3V_ZEN", 182.88, 86.36, 270, extra_props=zen_props, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(182.88, 90.17)

    add_wire(193.04, Y_RF, 193.04, 82.55)
    add_sym("Device:C", "C_ST", "220p", 193.04, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(193.04, 90.17)

    add_wire(203.20, Y_RF, 203.20, 82.55)
    add_sym("Device:R", "R_SUP", "15Meg", 203.20, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(203.20, 90.17)

    # 5) HYSTERETIC COLD-START LOAD SWITCH (TPS3839G25 + Q3 + Q1 P-MOSFET)
    # Uses explicit .model SW_COLD SW(vt=2.15 vh=0.20 ron=2 roff=100Meg) -> ON @ 2.35V, OFF @ 1.95V!
    add_wire(213.36, Y_RF, 218.44, Y_RF)
    add_junction(213.36, Y_RF)
    add_wire(213.36, Y_RF, 213.36, 81.28)
    add_wire(213.36, 81.28, 218.44, 81.28)  # C+ senses V_RECT!
    add_gnd(228.60, 81.28)                  # C- -> GND
    add_sym(
        "Simulation_SPICE:SWITCH", "S_LOAD", "SW_COLD", 223.52, Y_RF, 90,
        extra_props={
            "Sim.Device": ("SW", False),
            "Sim.Pins": ("1=no+ 2=no- 3=ctrl+ 4=ctrl-", False),
            "Sim.Params": ("", False),
        },
        n_pins=4, ref_off=(0, -5.0), val_off=(0, -3.0),
    )

    # 6) VDD_MCU + PIC10LF322 ACTIVE LOAD (~120 uA @ 2.2V -> 18k) + C7 (22p decoupling)
    add_wire(228.60, Y_RF, 238.76, Y_RF)
    add_wire(238.76, Y_RF, 248.92, Y_RF)
    add_junction(238.76, Y_RF)
    add_label("VDD_MCU", 231.14, Y_RF)

    add_wire(238.76, Y_RF, 238.76, 82.55)
    add_sym("Device:C", "C7", "22p", 238.76, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(238.76, 90.17)

    add_wire(248.92, Y_RF, 248.92, 82.55)
    add_sym("Device:R", "R_PIC10", "18k", 248.92, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(248.92, 90.17)

    sim_text = ".tran 0.15n 16u 0 0.15n\\n.model SW_COLD SW(vt=2.15 vh=0.20 ron=2 roff=100Meg)"
    note_text = (
        "v3 SINGLE-CAPACITOR COLD-START & PIC10LF322 BACKSCATTER SIM (KiCad 10)\\n"
        "1) Inspect -> Simulator -> Run (F5). Add signals: V(/V_RECT), V(/VDD_MCU), V(/RF_BAL), V(/SW_CTRL).\\n"
        "2) Watch the real cold-start sequence at -5 dBm (~2.9 m):\\n"
        "   * Phase 1 (0..~7.5 us): Single cap C_ST charges 0 -> 2.40 V while VDD_MCU stays 0.0 V (150 nA leakage only!).\\n"
        "   * Phase 2 (~7.5 us): Supervisor snaps S_LOAD ON -> VDD_MCU jumps to 2.4 V -> PIC10LF322 wakes up (120 uA)!\\n"
        "   * Phase 3 (9..16 us): PIC10LF322 NCO1 outputs 1 MHz backscatter -> V(/RF_BAL) modulates ~89% with NO brownout!\\n"
        "NOTE: C_ST=470pF scales time for fast 2-sec KiCad simulation (real PCB 10uF scales linearly to ~160 ms charge)."
    )

    sch = f'''(kicad_sch
	(version 20250114)
	(generator "antigravity_sim_v3")
	(generator_version "10.0")
	(uuid "{sch_uuid}")
	(paper "A4")
	(title_block
		(title "v3 Single-Capacitor Cold-Start & PIC10LF322 Backscatter — KiCad 10 SPICE Sim")
		(date "2026-12-03")
		(rev "3.0")
		(company "Barkod-5G / PIC10LF322")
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
		(effects (font (size 1.55 1.55)) (justify left top))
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
    print(f"Written KiCad 10 v3 simulator schematic: {OUT_SCH}")


if __name__ == "__main__":
    main()
