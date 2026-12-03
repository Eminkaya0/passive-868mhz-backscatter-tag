#!/usr/bin/env python3
"""
KiCad 10 SPICE Simulator Schematic for v4 Balun-less T-Match Flex Tag
---------------------------------------------------------------------
Models the synthesized T-Match conjugate dipole directly as its exact 866.5 MHz Thevenin
equivalent (R_ANT = 25.4 Ohm, L_TMATCH = 51.2 nH -> Z_ant = 25.4 + j279 Ohm) feeding the
4-stage SMS7630 rectifier, single storage cap, hysteretic cold-start switch, PIC10LF322 load,
and 1 MHz backscatter modulator — with ZERO balun and ZERO discrete matching network!
Test at P = -8 dBm (~4.1 m): V_oc_pk = sqrt(8 * 25.4 * 158.5 uW) = 0.1795 V!
"""
import os
import re
import uuid

KROOT = os.environ.get(
    "KICAD_ROOT",
    "/usr",
)
SYM_DIR = os.path.join(KROOT, "share/kicad/symbols")
OUT_SCH = "antigravity/pasif_pcb_v4/pasif_etiket_v4_sim.kicad_sch"


def uid():
    return str(uuid.uuid4())


def load_kicad_sym(lib_name, sym_name):
    path = os.path.join(SYM_DIR, f"{lib_name}.kicad_symdir", f"{sym_name}.kicad_sym")
    txt = open(path, "r", encoding="utf-8").read()
    m = re.search(r'(\t\(symbol "' + re.escape(sym_name) + r'".*)\n\)\s*$', txt, re.S)
    block = m.group(1).replace(f'\t(symbol "{sym_name}"', f'\t\t(symbol "{lib_name}:{sym_name}"', 1)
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
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4: return
        wires.append(f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid "{uid()}"))')

    def add_junction(x, y):
        junctions.append(f'\t(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')

    def add_label(name, x, y, rot=0):
        labels.append(f'\t(label "{name}" (at {x:.2f} {y:.2f} {rot}) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))')

    gnd_idx = [1]
    def add_gnd(x, y):
        ref = f"#GND{gnd_idx[0]:02d}"; gnd_idx[0] += 1
        gnds.append(f'''\t(symbol
		(lib_id "Simulation_SPICE:0") (at {x:.2f} {y:.2f} 0) (unit 1)
		(exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "{uid()}")
		(property "Reference" "{ref}" (at {x:.2f} {y+5.08:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Value" "0" (at {x:.2f} {y+2.54:.2f} 0) (effects (font (size 1.27 1.27))))
		(pin "1" (uuid "{uid()}"))
		(instances (project "pasif_etiket_v4_flex" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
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
		(lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit 1)
		(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}")
{chr(10).join(p_lines)}
{pins_s}
		(instances (project "pasif_etiket_v4_flex" (path "/{sch_uuid}" (reference "{ref}") (unit 1))))
	)''')

    Y_RF = 76.20

    # 1) Balun-less T-Match Conjugate Dipole Thevenin Model @ -8 dBm (~4.1 m! Works far weaker than v3!)
    #    R_ANT = 25.4 Ohm, L_TMATCH = 51.2 nH (Z_ant = 25.4 + j279 Ohm) -> V_oc = sqrt(8 * 25.4 * 158.5uW) = 0.1795 V
    add_sym(
        "Simulation_SPICE:VSIN", "V1", "T_MATCH_-8dBm", 25.40, 86.36, 0,
        extra_props={
            "Sim.Device": ("V", False), "Sim.Type": ("SIN", False), "Sim.Pins": ("1=+ 2=-", False),
            "Sim.Params": ("dc=0 ampl=0.1795 f=866.5Meg ac=1", True),
        },
        ref_off=(-6.35, -2.54), val_off=(-6.35, 0.0),
    )
    add_wire(25.40, 81.28, 25.40, Y_RF); add_wire(25.40, Y_RF, 33.02, Y_RF); add_gnd(25.40, 91.44)
    add_label("ANT_EMF", 25.40, Y_RF)

    add_sym("Device:R", "R_ANT", "25.4", 36.83, Y_RF, 90, ref_off=(0, -3.0), val_off=(0, 3.0))
    add_wire(40.64, Y_RF, 48.26, Y_RF)
    add_sym("Device:L", "L_TMATCH", "51.2n", 52.07, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(55.88, Y_RF, 68.58, Y_RF)
    add_wire(68.58, Y_RF, 78.74, Y_RF)
    add_wire(78.74, Y_RF, 86.36, Y_RF)
    add_junction(68.58, Y_RF); add_junction(78.74, Y_RF)
    add_label("RF_IN", 60.96, Y_RF)

    # Backscatter Shunt directly at RF_IN (x=68.58)
    add_wire(68.58, Y_RF, 68.58, 82.55)
    add_sym("Device:C", "C_BLK", "100p", 68.58, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_wire(68.58, 90.17, 68.58, 96.52)
    add_sym(
        "Simulation_SPICE:SWITCH", "S_BS", "Q2_BF1212", 68.58, 101.60, 0,
        extra_props={"Sim.Device": ("SW", False), "Sim.Type": ("V", False), "Sim.Pins": ("1=no+ 2=no- 3=ctrl+ 4=ctrl-", False), "Sim.Params": ("thr=1.0 ron=4 roff=1Meg", False)},
        n_pins=4, ref_off=(3.8, -2.0), val_off=(3.8, 1.0),
    )
    add_gnd(68.58, 106.68); add_gnd(63.50, 106.68)

    add_sym(
        "Simulation_SPICE:VPULSE", "V2", "NCO1_500kHz", 48.26, 114.30, 0,
        extra_props={"Sim.Device": ("V", False), "Sim.Type": ("PULSE", False), "Sim.Pins": ("1=+ 2=-", False), "Sim.Params": ("y1=0 y2=2.2 td=12u tr=5n tf=5n tw=995n per=2u", True)},
        ref_off=(-5.0, -2.5), val_off=(-5.0, 0.0),
    )
    add_gnd(48.26, 119.38)
    add_wire(48.26, 109.22, 48.26, 96.52); add_wire(48.26, 96.52, 63.50, 96.52)
    add_label("SW_CTRL", 53.34, 96.52)

    # Realistic PCB pad parasitic capacitance C_PAD (0.25 pF)
    add_wire(78.74, Y_RF, 78.74, 82.55)
    add_sym("Device:C", "C_PAD", "0.25p", 78.74, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(78.74, 90.17)

    # 2) 4-Stage SMS7630 Dickson Rectifier
    sms_props = {"Sim.Device": ("D", False), "Sim.Pins": ("1=K 2=A", False), "Sim.Params": ("is=5u rs=20 n=1.05 tt=10p cjo=0.14p vj=0.34 mj=0.40 eg=0.69 xti=2 bv=2.5 ibv=100u", False)}
    add_junction(86.36, Y_RF); add_wire(86.36, Y_RF, 90.17, Y_RF)
    add_sym("Device:C", "C3", "33p", 93.98, Y_RF, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(97.79, Y_RF, 104.14, Y_RF); add_junction(104.14, Y_RF); add_wire(104.14, Y_RF, 104.14, 82.55)
    add_sym("Simulation_SPICE:D", "D1A", "SMS7630", 104.14, 86.36, 270, extra_props=sms_props, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(104.14, 90.17)

    add_wire(104.14, Y_RF, 110.49, Y_RF)
    add_sym("Simulation_SPICE:D", "D1B", "SMS7630", 114.30, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(118.11, Y_RF, 124.46, Y_RF); add_junction(124.46, Y_RF); add_wire(124.46, Y_RF, 124.46, 82.55)
    add_sym("Device:C", "C5", "33p", 124.46, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
    add_gnd(124.46, 90.17)

    Y_TOP = 55.88
    add_wire(86.36, Y_RF, 86.36, Y_TOP); add_wire(86.36, Y_TOP, 110.49, Y_TOP)
    add_sym("Device:C", "C4", "33p", 114.30, Y_TOP, 90, ref_off=(0, -3.5), val_off=(0, 3.0))
    add_wire(118.11, Y_TOP, 139.70, Y_TOP); add_wire(139.70, Y_TOP, 139.70, Y_RF); add_junction(139.70, Y_RF)

    add_wire(124.46, Y_RF, 128.27, Y_RF)
    add_sym("Simulation_SPICE:D", "D2A", "SMS7630", 132.08, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))
    add_wire(135.89, Y_RF, 139.70, Y_RF); add_wire(139.70, Y_RF, 143.51, Y_RF)
    add_sym("Simulation_SPICE:D", "D2B", "SMS7630", 147.32, Y_RF, 180, extra_props=sms_props, ref_off=(0, -3.5), val_off=(0, 3.2))

    # 3) V_RECT: C6 + Z1 + Single C_ST (220p fast sim) + R_SUP + Cold-Start Switch -> PIC10LF322
    add_wire(151.13, Y_RF, 160.02, Y_RF); add_wire(160.02, Y_RF, 170.18, Y_RF)
    add_wire(170.18, Y_RF, 180.34, Y_RF); add_wire(180.34, Y_RF, 190.50, Y_RF); add_wire(190.50, Y_RF, 200.66, Y_RF)
    for jx in [160.02, 170.18, 180.34, 190.50]: add_junction(jx, Y_RF)
    add_label("V_RECT", 154.94, Y_RF)

    add_wire(160.02, Y_RF, 160.02, 82.55); add_sym("Device:C", "C6", "33p", 160.02, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(160.02, 90.17)
    zen_props = {"Sim.Device": ("D", False), "Sim.Pins": ("1=K 2=A", False), "Sim.Params": ("is=1p rs=5 n=1.1 bv=3.3 ibv=1m", False)}
    add_wire(170.18, Y_RF, 170.18, 82.55); add_sym("Simulation_SPICE:D", "Z1", "3.3V_ZEN", 170.18, 86.36, 270, extra_props=zen_props, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(170.18, 90.17)
    add_wire(180.34, Y_RF, 180.34, 82.55); add_sym("Device:C", "C_ST", "220p", 180.34, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(180.34, 90.17)
    add_wire(190.50, Y_RF, 190.50, 82.55); add_sym("Device:R", "R_SUP", "15Meg", 190.50, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(190.50, 90.17)

    add_wire(200.66, Y_RF, 205.74, Y_RF); add_junction(200.66, Y_RF)
    add_wire(200.66, Y_RF, 200.66, 81.28); add_wire(200.66, 81.28, 205.74, 81.28); add_gnd(215.90, 81.28)
    add_sym("Simulation_SPICE:SWITCH", "S_LOAD", "SW_COLD", 210.82, Y_RF, 90, extra_props={"Sim.Device": ("SW", False), "Sim.Pins": ("1=no+ 2=no- 3=ctrl+ 4=ctrl-", False), "Sim.Params": ("", False)}, n_pins=4, ref_off=(0, -5.0), val_off=(0, -3.0))

    add_wire(215.90, Y_RF, 226.06, Y_RF); add_wire(226.06, Y_RF, 236.22, Y_RF); add_junction(226.06, Y_RF)
    add_label("VDD_MCU", 218.44, Y_RF)
    add_wire(226.06, Y_RF, 226.06, 82.55); add_sym("Device:C", "C7", "22p", 226.06, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(226.06, 90.17)
    add_wire(236.22, Y_RF, 236.22, 82.55); add_sym("Device:R", "R_PIC10", "18k", 236.22, 86.36, 0, ref_off=(3.2, -1.5), val_off=(3.2, 1.5)); add_gnd(236.22, 90.17)

    sim_text = ".tran 0.15n 20u 0 0.15n\\n.model SW_COLD SW(vt=2.15 vh=0.20 ron=2 roff=100Meg)"
    note_text = (
        "v4 BALUN-LESS T-MATCH FLEX TAG — KiCad 10 SPICE SIM (@ -8 dBm / ~4.1 m!)\\n"
        "ZERO Balun (T1), ZERO Pi-Match (C1/L1/C2)! T-Match loop provides exact 25.4 + j279 Ohm conjugate match.\\n"
        "Inspect -> Simulator -> Run (F5), plot V(/V_RECT), V(/VDD_MCU), V(/RF_IN), V(/SW_CTRL)."
    )

    sch = f'''(kicad_sch
	(version 20250114) (generator "antigravity_sim_v4") (generator_version "10.0") (uuid "{sch_uuid}") (paper "A4")
	(title_block (title "v4 Balun-less T-Match Flex Tag — KiCad 10 SPICE Sim") (date "2026-12-04") (rev "4.0"))
	(lib_symbols
{chr(10).join(lib_symbols)}
	)
	(text "{sim_text}" (exclude_from_sim no) (at 25.40 35.56 0) (effects (font (size 2.0 2.0) (bold yes)) (justify left top)) (uuid "{uid()}"))
	(text "{note_text}" (exclude_from_sim yes) (at 25.40 132.08 0) (effects (font (size 1.6 1.6)) (justify left top)) (uuid "{uid()}"))
{chr(10).join(wires)}
{chr(10).join(junctions)}
{chr(10).join(labels)}
{chr(10).join(items)}
{chr(10).join(gnds)}
	(sheet_instances (path "/" (page "1")))
)
'''
    with open(OUT_SCH, "w", encoding="utf-8") as f:
        f.write(sch)
    print(f"Written KiCad 10 v4 simulator schematic: {OUT_SCH}")


if __name__ == "__main__":
    main()
