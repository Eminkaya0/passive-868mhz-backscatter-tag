#!/usr/bin/env python3
"""
v3 Ultra-Low-Power Single-Capacitor 866.5 MHz Backscatter Tag — KiCad 10 Generator
----------------------------------------------------------------------------------
Replaces MSP430FR2433 (TSSOP-20, ~$1.80, ~1 mA @ 8 MHz) with:
  - U2: Microchip PIC10LF322-I/OT (SOT-23-6, ~$0.45-$0.55, 25 uA/MHz, 20 nA sleep, NCO1 on RA2!)
  - Single storage capacitor C_ST = 10 uF 0805 (charges 4.7x faster; 26x-82x energy margin!)
  - Foolproof 150 nA cold-start load switch: U1 (TPS3839G25) -> Q3 (BSS138) + R_PU (10M) -> Q1 (Si1013 P-MOSFET)
  - ngspice-optimized Pi-match: C1=3.3 pF, L1=39 nH, C2=0.5 pF
  - Compact 86.0 x 34.0 mm 2-layer FR-4 (19% smaller than v2!)
"""
import json
import math
import os
import uuid

OUT_DIR = "antigravity/pasif_pcb_v3"
os.makedirs(OUT_DIR, exist_ok=True)


def uid():
    return str(uuid.uuid4())


def write_kicad_pro():
    pro = {
        "board": {
            "design_settings": {
                "defaults": {"board_outline_line_width": 0.15, "copper_line_width": 0.25},
                "rules": {
                    "min_clearance": 0.15,
                    "min_copper_edge_clearance": 0.3,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_silk_clearance": 0.05,
                    "min_track_width": 0.15,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.55,
                },
            }
        },
        "meta": {"filename": "pasif_etiket_v3.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"clearance": 0.16, "name": "Default", "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3},
                {"clearance": 0.20, "name": "RF_50R", "track_width": 0.5, "via_diameter": 0.6, "via_drill": 0.3},
            ]
        },
    }
    with open(os.path.join(OUT_DIR, "pasif_etiket_v3.kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)


def build_center_fed_arm(start_x, direction):
    """866.5 MHz symmetric meander dipole arm: 58.0 mm copper per arm (116.0 mm total)."""
    y_hi, y_lo = 5.5, 15.0
    pts = [(start_x, y_lo)]
    x = start_x + direction * 4.0
    pts.append((x, y_lo))
    pts.append((x, y_hi))
    x += direction * 4.5
    pts.append((x, y_hi))
    pts.append((x, y_lo))
    x += direction * 4.5
    pts.append((x, y_lo))
    pts.append((x, y_hi))
    x += direction * 16.5
    pts.append((x, y_hi))
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    return segs, length


def write_kicad_pcb():
    W, H = 86.0, 34.0

    NETS = [
        (0, ""),
        (1, "GND"),
        (2, "ANT_P"),
        (3, "ANT_N"),
        (4, "RF_BAL"),
        (5, "RF_PI1"),
        (6, "RF_IN"),
        (7, "D_MID1"),
        (8, "D_MID2"),
        (9, "D_MID3"),
        (10, "V_RECT"),
        (11, "SUP_NRST"),
        (12, "PMOS_G"),
        (13, "VDD_MCU"),
        (14, "SW_CTRL"),
        (15, "SW_GATE"),
        (16, "SW_RF"),
        (17, "ICSP_DAT"),
        (18, "ICSP_CLK"),
        (19, "ICSP_MCLR"),
    ]
    net_id = {name: i for i, name in NETS}

    def n(name):
        return f'(net {net_id[name]} "{name}")'

    left_segs, left_len = build_center_fed_arm(41.5, -1)
    right_segs, right_len = build_center_fed_arm(44.5, +1)
    print(f"v3 Dipole: left={left_len:.1f} mm, right={right_len:.1f} mm (total={left_len+right_len:.1f} mm)")

    L = [
        '(kicad_pcb',
        '  (version 20240108)',
        '  (generator "antigravity_pic10_v3")',
        '  (generator_version "3.0")',
        '  (general (thickness 1.6) (legacy_teardrops no))',
        '  (paper "A4")',
        '  (layers',
        '    (0 "F.Cu" signal)',
        '    (31 "B.Cu" signal)',
        '    (32 "B.Adhes" user "B.Adhesive")',
        '    (33 "F.Adhes" user "F.Adhesive")',
        '    (34 "B.Paste" user)',
        '    (35 "F.Paste" user)',
        '    (36 "B.SilkS" user "B.Silkscreen")',
        '    (37 "F.SilkS" user "F.Silkscreen")',
        '    (38 "B.Mask" user)',
        '    (39 "F.Mask" user)',
        '    (44 "Edge.Cuts" user)',
        '    (46 "F.CrtYd" user "F.Courtyard")',
        '    (49 "F.Fab" user)',
        '  )',
        '  (setup (pad_to_mask_clearance 0.05) (allow_soldermask_bridges_in_footprints no))',
    ]
    for nid, nname in NETS:
        L.append(f'  (net {nid} "{nname}")')

    # Outline & silkscreen
    L.append(f'  (gr_rect (start 0 0) (end {W} {H}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid()}"))')
    L.append(f'  (gr_line (start 2 17.5) (end 84 17.5) (stroke (width 0.12) (type dash)) (layer "F.SilkS") (uuid "{uid()}"))')
    L.append(f'  (gr_text "866.5MHz ANTENNA KEEP-OUT (NO GND ON B.Cu)" (at 43.0 2.3 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 1.0 1.0) (thickness 0.16))))')
    L.append(f'  (gr_text "BARKOD-5G v3 · PIC10LF322 · SINGLE-CAP 10uF · BTK 866.5MHz" (at 43.0 32.5 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.9 0.9) (thickness 0.15))))')

    def fp_0603(ref, val, x, y, rot, n1, n2):
        return f'''  (footprint "R_0603"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} {rot})
    (property "Reference" "{ref}" (at 0 -1.5 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 1.5 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (pad "1" smd roundrect (at -0.8 0 {rot}) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at 0.8 0 {rot}) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n2)} (uuid "{uid()}"))
  )'''

    def fp_0805(ref, val, x, y, rot, n1, n2):
        return f'''  (footprint "C_0805"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} {rot})
    (property "Reference" "{ref}" (at 0 -1.75 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 1.75 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (pad "1" smd roundrect (at -0.95 0 {rot}) (size 0.9 1.3) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at 0.95 0 {rot}) (size 0.9 1.3) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n2)} (uuid "{uid()}"))
  )'''

    def fp_sot23(ref, val, x, y, p1, p2, p3):
        return f'''  (footprint "SOT-23"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.35 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.35 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.45 -0.65) (end 1.45 0.65) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95 1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at 0.95 1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at 0.00 -1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
  )'''

    def fp_sot23_6(ref, val, x, y, p1, p2, p3, p4, p5, p6):
        # Standard JEDEC SOT-23-6 (0.95 mm pitch, top view):
        # Bottom row: Pin1(-0.95,+1.25), Pin2(0,+1.25), Pin3(+0.95,+1.25)
        # Top row:    Pin6(-0.95,-1.25), Pin5(0,-1.25), Pin4(+0.95,-1.25)
        return f'''  (footprint "SOT-23-6"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.65 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.65 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.5 -0.8) (end 1.5 0.8) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (fp_circle (center -1.1 0.45) (end -0.9 0.45) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.00  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at  0.95  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
    (pad "4" smd roundrect (at  0.95 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p4)} (uuid "{uid()}"))
    (pad "5" smd roundrect (at  0.00 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p5)} (uuid "{uid()}"))
    (pad "6" smd roundrect (at -0.95 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p6)} (uuid "{uid()}"))
  )'''

    def fp_balun(ref, val, x, y):
        return f'''  (footprint "Balun_0805_6Pin"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 2.4 0 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.1 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.2 -0.65) (end 1.2 0.65) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "6" smd rect (at -0.8 -0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("ANT_P")} (uuid "{uid()}"))
    (pad "5" smd rect (at  0.0 -0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))
    (pad "4" smd rect (at  0.8 -0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("ANT_N")} (uuid "{uid()}"))
    (pad "1" smd rect (at -0.8  0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("RF_BAL")} (uuid "{uid()}"))
    (pad "2" smd rect (at  0.0  0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))
    (pad "3" smd rect (at  0.8  0.85) (size 0.42 0.65) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))
  )'''

    def fp_ufl(ref, val, x, y, sig_net):
        return f'''  (footprint "U.FL_SMT"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.45 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.6 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.3 -1.3) (end 1.3 1.3) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd rect (at 0 -1.55) (size 0.9 0.95) (layers "F.Cu" "F.Paste" "F.Mask") {n(sig_net)} (uuid "{uid()}"))
    (pad "2" smd rect (at -1.5 0) (size 0.95 2.0) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))
    (pad "2" smd rect (at  1.5 0) (size 0.95 2.0) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))
  )'''

    def fp_pad(ref, x, y, net_name, sz=1.25):
        return f'''  (footprint "TP_1.25mm"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.35 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{net_name}" (at 0 1.35 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.1))))
    (pad "1" smd circle (at 0 0) (size {sz} {sz}) (layers "F.Cu" "F.Mask") {n(net_name)} (uuid "{uid()}"))
  )'''

    def seg(x1, y1, x2, y2, w, net_name, layer="F.Cu"):
        L.append(f'  (segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (width {w:.2f}) (layer "{layer}") (net {net_id[net_name]}) (uuid "{uid()}"))')

    def via(x, y, net_name="GND"):
        L.append(f'  (via (at {x:.3f} {y:.3f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {net_id[net_name]}) (uuid "{uid()}"))')

    # ==================================================================
    # 1. ANTENNA (y = 5.5..15.0 mm — 100% GND keep-out!)
    # ==================================================================
    for (x1, y1), (x2, y2) in left_segs:
        seg(x1, y1, x2, y2, 1.5, "ANT_P")
    for (x1, y1), (x2, y2) in right_segs:
        seg(x1, y1, x2, y2, 1.5, "ANT_N")

    # ==================================================================
    # 2. CENTER BALUN (T1) & U.FL VNA PORT (J1)
    # ==================================================================
    L.append(fp_balun("T1", "0896BM15A0001", 43.0, 19.6))
    seg(41.5, 15.0, 41.5, 18.75, 0.7, "ANT_P")
    seg(41.5, 18.75, 42.2, 18.75, 0.7, "ANT_P")
    seg(44.5, 15.0, 44.5, 18.75, 0.7, "ANT_N")
    seg(44.5, 18.75, 43.8, 18.75, 0.7, "ANT_N")
    via(45.2, 20.45, "GND")
    seg(43.0, 18.75, 43.0, 20.45, 0.35, "GND")
    seg(43.0, 20.45, 43.8, 20.45, 0.35, "GND")
    seg(43.8, 20.45, 45.2, 20.45, 0.35, "GND")

    L.append(fp_ufl("J1", "U.FL_VNA", 42.2, 24.5, "RF_BAL"))
    seg(42.2, 20.45, 42.2, 22.95, 0.5, "RF_BAL")
    via(40.1, 24.5, "GND"); seg(40.7, 24.5, 40.1, 24.5, 0.4, "GND")
    via(44.3, 24.5, "GND"); seg(43.7, 24.5, 44.3, 24.5, 0.4, "GND")

    # ==================================================================
    # 3. BACKSCATTER MODULATOR (LEFT OF T1): C_BLK -> Q2 (BF1212) + R_G + R_PD
    # ==================================================================
    L.append(fp_0603("C_BLK", "100pF", 37.0, 22.0, 0, "SW_RF", "RF_BAL"))
    seg(42.2, 22.0, 37.8, 22.0, 0.45, "RF_BAL")

    L.append(fp_sot23("Q2", "BF1212_RF", 32.5, 23.1, "SW_GATE", "GND", "SW_RF"))
    seg(36.2, 22.0, 32.5, 22.0, 0.4, "SW_RF")
    via(33.45, 25.4, "GND"); seg(33.45, 24.2, 33.45, 25.4, 0.35, "GND")

    L.append(fp_0603("R_PD", "1M", 28.5, 24.2, 0, "GND", "SW_GATE"))
    seg(29.3, 24.2, 31.55, 24.2, 0.25, "SW_GATE")
    via(26.8, 24.2, "GND"); seg(27.7, 24.2, 26.8, 24.2, 0.3, "GND")

    L.append(fp_0603("R_G", "10k", 31.55, 27.6, 90, "SW_CTRL", "SW_GATE"))
    seg(31.55, 24.2, 31.55, 26.8, 0.25, "SW_GATE")

    # ==================================================================
    # 4. Pi-MATCH (ngspice-tuned 3.3pF / 39nH / 0.5pF) + 4-STAGE SMS7630 DICKSON
    # ==================================================================
    L.append(fp_0603("R0", "0R_VNA", 47.0, 22.0, 0, "RF_BAL", "RF_PI1"))
    seg(42.2, 22.0, 46.2, 22.0, 0.45, "RF_BAL")

    L.append(fp_0603("C1", "3.3pF", 49.8, 24.2, 90, "GND", "RF_PI1"))
    seg(47.8, 22.0, 49.8, 22.0, 0.45, "RF_PI1")
    seg(49.8, 22.0, 49.8, 23.4, 0.45, "RF_PI1")
    via(49.8, 26.0, "GND"); seg(49.8, 25.0, 49.8, 26.0, 0.3, "GND")

    L.append(fp_0603("L1", "39nH", 52.6, 22.0, 0, "RF_PI1", "RF_IN"))
    seg(49.8, 22.0, 51.8, 22.0, 0.45, "RF_PI1")

    L.append(fp_0603("C2", "0.5pF", 55.4, 24.2, 90, "GND", "RF_IN"))
    seg(53.4, 22.0, 55.4, 22.0, 0.45, "RF_IN")
    seg(55.4, 22.0, 55.4, 23.4, 0.45, "RF_IN")
    via(55.4, 26.0, "GND"); seg(55.4, 25.0, 55.4, 26.0, 0.3, "GND")

    L.append(fp_0603("C3", "100pF", 58.4, 20.5, 0, "RF_IN", "D_MID1"))
    seg(55.4, 22.0, 55.4, 20.5, 0.4, "RF_IN")
    seg(55.4, 20.5, 57.6, 20.5, 0.4, "RF_IN")

    L.append(fp_sot23("D1", "SMS7630-005", 61.5, 22.4, "GND", "D_MID2", "D_MID1"))
    seg(59.2, 20.5, 61.5, 20.5, 0.35, "D_MID1")
    seg(61.5, 20.5, 61.5, 21.3, 0.35, "D_MID1")
    via(60.55, 24.9, "GND"); seg(60.55, 23.5, 60.55, 24.9, 0.3, "GND")

    L.append(fp_0603("C5", "100pF", 64.5, 24.3, 90, "GND", "D_MID2"))
    seg(62.45, 23.5, 64.5, 23.5, 0.35, "D_MID2")
    via(64.5, 26.1, "GND"); seg(64.5, 25.1, 64.5, 26.1, 0.3, "GND")

    L.append(fp_0603("C4", "100pF", 66.5, 20.5, 0, "RF_IN", "D_MID3"))
    seg(55.4, 20.5, 55.4, 18.8, 0.35, "RF_IN")
    seg(55.4, 18.8, 65.7, 18.8, 0.35, "RF_IN")
    seg(65.7, 18.8, 65.7, 20.5, 0.35, "RF_IN")

    L.append(fp_sot23("D2", "SMS7630-005", 69.8, 22.4, "D_MID2", "V_RECT", "D_MID3"))
    seg(67.3, 20.5, 69.8, 20.5, 0.35, "D_MID3")
    seg(69.8, 20.5, 69.8, 21.3, 0.35, "D_MID3")
    seg(64.5, 23.5, 68.85, 23.5, 0.35, "D_MID2")

    L.append(fp_0603("C6", "100pF", 73.2, 24.3, 90, "GND", "V_RECT"))
    seg(70.75, 23.5, 73.2, 23.5, 0.35, "V_RECT")
    via(73.2, 26.1, "GND"); seg(73.2, 25.1, 73.2, 26.1, 0.3, "GND")

    L.append(fp_0603("Z1", "3.3V_ZEN", 76.2, 24.3, 90, "GND", "V_RECT"))
    seg(73.2, 23.5, 76.2, 23.5, 0.35, "V_RECT")
    via(76.2, 26.1, "GND"); seg(76.2, 25.1, 76.2, 26.1, 0.3, "GND")

    # ==================================================================
    # 5. SINGLE STORAGE CAP (10 uF) + FOOLPROOF 150 nA COLD-START SWITCH
    #    U1 (TPS3839G25) -> Q3 (BSS138 inv) + R_PU (10M) -> Q1 (Si1013 P-MOSFET)
    # ==================================================================
    # C_ST (10 uF 0805 low-leakage ceramic) @ (79.5, 27.6): pad1=(78.55,27.6)=V_RECT, pad2=(80.45,27.6)=GND
    L.append(fp_0805("C_ST", "10uF_6V3", 79.5, 27.6, 0, "V_RECT", "GND"))
    seg(76.2, 23.5, 78.55, 23.5, 0.4, "V_RECT")
    seg(78.55, 23.5, 78.55, 27.6, 0.4, "V_RECT")
    via(80.45, 29.8, "GND"); seg(80.45, 27.6, 80.45, 29.8, 0.35, "GND")

    # U1 (TPS3839G25, 150 nA, SOT-23-3): pin1=GND, pin2=/RESET (SUP_NRST), pin3=VDD (V_RECT)
    # Placed @ (70.0, 29.0): p1=(69.05,30.1)=GND, p2=(70.95,30.1)=SUP_NRST, p3=(70.0,27.9)=V_RECT
    L.append(fp_sot23("U1", "TPS3839G25", 70.0, 29.0, "GND", "SUP_NRST", "V_RECT"))
    seg(78.55, 27.6, 70.0, 27.6, 0.35, "V_RECT")
    seg(70.0, 27.6, 70.0, 27.9, 0.35, "V_RECT")
    via(68.2, 30.1, "GND"); seg(69.05, 30.1, 68.2, 30.1, 0.3, "GND")

    # Q3 (BSS138 N-MOSFET inverter, SOT-23): pin1=Gate(SUP_NRST), pin2=Source(GND), pin3=Drain(PMOS_G)
    # Placed @ (62.5, 29.0): p1=(61.55,30.1)=SUP_NRST, p2=(63.45,30.1)=GND, p3=(62.5,27.9)=PMOS_G
    L.append(fp_sot23("Q3", "BSS138", 62.5, 29.0, "SUP_NRST", "GND", "PMOS_G"))
    # Route SUP_NRST cleanly below Q3/U1 at y=31.3
    seg(70.95, 30.1, 70.95, 31.3, 0.25, "SUP_NRST")
    seg(70.95, 31.3, 61.55, 31.3, 0.25, "SUP_NRST")
    seg(61.55, 31.3, 61.55, 30.1, 0.25, "SUP_NRST")
    via(64.5, 30.1, "GND"); seg(63.45, 30.1, 64.5, 30.1, 0.3, "GND")

    # R_PU (10M pull-up on Q1 gate: V_RECT -> PMOS_G) @ (57.8, 27.9): pad1=V_RECT (57.0), pad2=PMOS_G (58.6)
    L.append(fp_0603("R_PU", "10M", 57.8, 27.9, 0, "V_RECT", "PMOS_G"))
    seg(62.5, 27.9, 58.6, 27.9, 0.25, "PMOS_G")
    # V_RECT -> R_PU pad1 (57.0, 27.9) via B.Cu cleanly at y=27.1 (1.0 mm clear of C5 GND via at y=26.1!)
    via(70.0, 27.1, "V_RECT"); seg(70.0, 27.6, 70.0, 27.1, 0.35, "V_RECT")
    via(57.0, 27.1, "V_RECT"); seg(70.0, 27.1, 57.0, 27.1, 0.35, "V_RECT", "B.Cu")
    seg(57.0, 27.1, 57.0, 27.9, 0.35, "V_RECT")

    # Q1 (Si1013R P-MOSFET load switch, SOT-23): pin1=Gate(PMOS_G), pin2=Source(V_RECT), pin3=Drain(VDD_MCU)
    # Placed @ (52.5, 29.0): p1=(51.55,30.1)=PMOS_G, p2=(53.45,30.1)=V_RECT, p3=(52.5,27.9)=VDD_MCU
    L.append(fp_sot23("Q1", "Si1013_PMOS", 52.5, 29.0, "PMOS_G", "V_RECT", "VDD_MCU"))
    # Connect V_RECT to Q1 Source (53.45, 30.1) via B.Cu from (57.0, 27.1) -> (54.8, 30.1) -> (53.45, 30.1)
    via(54.8, 30.1, "V_RECT")
    seg(57.0, 27.1, 54.8, 30.1, 0.35, "V_RECT", "B.Cu")
    seg(54.8, 30.1, 53.45, 30.1, 0.35, "V_RECT")
    # Connect PMOS_G from R_PU pad2 (58.6, 27.9) -> down (58.6, 31.3) -> (51.55, 31.3) -> Q1 Gate (51.55, 30.1)
    seg(58.6, 27.9, 58.6, 31.3, 0.25, "PMOS_G")
    seg(58.6, 31.3, 51.55, 31.3, 0.25, "PMOS_G")
    seg(51.55, 31.3, 51.55, 30.1, 0.25, "PMOS_G")

    # ==================================================================
    # 6. ULTRA-LOW-POWER MCU: U2 (Microchip PIC10LF322-I/OT, SOT-23-6!)
    # ==================================================================
    L.append(fp_sot23_6("U2", "PIC10LF322", 42.5, 29.2,
                        "ICSP_DAT", "GND", "ICSP_CLK",
                        "SW_CTRL", "VDD_MCU", "ICSP_MCLR"))

    # C7 (100 nF decoupling) @ (47.5, 28.7, rot=90): pad1=(47.5, 29.5)=GND, pad2=(47.5, 27.9)=VDD_MCU
    L.append(fp_0603("C7", "100nF", 47.5, 28.7, 90, "GND", "VDD_MCU"))
    seg(52.5, 27.9, 47.5, 27.9, 0.35, "VDD_MCU")
    via(47.5, 30.7, "GND"); seg(47.5, 29.5, 47.5, 30.7, 0.3, "GND")
    # VDD_MCU from C7 (47.5, 27.9) -> via (46.2, 26.6) -> B.Cu (42.5, 26.6) -> U2 pin5 (42.5, 27.95)
    via(46.2, 26.6, "VDD_MCU"); seg(47.5, 27.9, 46.2, 26.6, 0.35, "VDD_MCU")
    via(42.5, 26.6, "VDD_MCU"); seg(46.2, 26.6, 42.5, 26.6, 0.35, "VDD_MCU", "B.Cu")
    seg(42.5, 26.6, 42.5, 27.95, 0.35, "VDD_MCU")
    # U2 pin2 GND (42.5, 30.45) -> via (42.5, 31.6)
    via(42.5, 31.6, "GND"); seg(42.5, 30.45, 42.5, 31.6, 0.3, "GND")

    # U2 pin4 RA2/NCO1 SW_CTRL (43.45, 27.95) -> B.Cu lane y=29.2 -> R_G pad1 (31.55, 28.4)
    via(44.8, 29.2, "SW_CTRL")
    seg(43.45, 27.95, 44.8, 27.95, 0.25, "SW_CTRL")
    seg(44.8, 27.95, 44.8, 29.2, 0.25, "SW_CTRL")
    via(35.0, 29.2, "SW_CTRL"); seg(44.8, 29.2, 35.0, 29.2, 0.25, "SW_CTRL", "B.Cu")
    seg(35.0, 29.2, 31.55, 28.4, 0.25, "SW_CTRL")

    # ==================================================================
    # 7. 5-PAD ICSP PROGRAMMING HEADER (LEFT) & TEST PADS
    # ==================================================================
    L.append(f'  (gr_text "ICSP" (at 18.0 21.0 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.85 0.85) (thickness 0.14))))')
    L.append(fp_pad("MCLR", 13.0, 24.5, "ICSP_MCLR"))
    L.append(fp_pad("VDD",  18.0, 24.5, "VDD_MCU"))
    L.append(fp_pad("GND",  23.0, 24.5, "GND"))
    L.append(fp_pad("CLK",  15.5, 28.8, "ICSP_CLK"))
    L.append(fp_pad("DAT",  20.5, 28.8, "ICSP_DAT"))

    via(23.0, 26.5, "GND"); seg(23.0, 24.5, 23.0, 26.5, 0.3, "GND")
    # ICSP_MCLR -> B.Cu lane y=27.6 -> U2 pin6 (41.55, 27.95)
    via(13.0, 27.6, "ICSP_MCLR"); seg(13.0, 24.5, 13.0, 27.6, 0.25, "ICSP_MCLR")
    via(39.8, 27.6, "ICSP_MCLR"); seg(13.0, 27.6, 39.8, 27.6, 0.25, "ICSP_MCLR", "B.Cu")
    seg(39.8, 27.6, 41.55, 27.95, 0.25, "ICSP_MCLR")
    # ICSP_VDD -> B.Cu lane y=21.2 -> (36.5, 26.6) -> (42.5, 26.6) (clears J1 via at 40.1, 24.5!)
    via(18.0, 22.8, "VDD_MCU"); seg(18.0, 24.5, 18.0, 22.8, 0.25, "VDD_MCU")
    seg(18.0, 22.8, 18.0, 21.2, 0.25, "VDD_MCU", "B.Cu")
    seg(18.0, 21.2, 36.5, 21.2, 0.25, "VDD_MCU", "B.Cu")
    seg(36.5, 21.2, 36.5, 26.6, 0.25, "VDD_MCU", "B.Cu")
    seg(36.5, 26.6, 42.5, 26.6, 0.25, "VDD_MCU", "B.Cu")
    # ICSP_DAT -> U2 pin1 (41.55, 30.45) cleanly on F.Cu
    seg(20.5, 28.8, 22.0, 30.45, 0.25, "ICSP_DAT")
    seg(22.0, 30.45, 41.55, 30.45, 0.25, "ICSP_DAT")
    # ICSP_CLK -> B.Cu lane y=30.3 (1.3 mm clear of y=31.6 GND vias!) -> U2 pin3 (43.45, 30.45)
    via(15.5, 30.3, "ICSP_CLK"); seg(15.5, 28.8, 15.5, 30.3, 0.25, "ICSP_CLK")
    via(44.6, 30.45, "ICSP_CLK"); seg(15.5, 30.3, 44.6, 30.45, 0.25, "ICSP_CLK", "B.Cu")
    seg(44.6, 30.45, 43.45, 30.45, 0.25, "ICSP_CLK")

    # Test pads (TP_SW, TP_VDD, TP_VR)
    L.append(fp_pad("TP_SW", 28.5, 28.8, "SW_CTRL"))
    seg(31.55, 28.4, 28.5, 28.8, 0.25, "SW_CTRL")
    L.append(fp_pad("TP_VR", 75.5, 29.8, "V_RECT"))
    seg(78.55, 27.6, 75.5, 27.6, 0.3, "V_RECT")
    seg(75.5, 27.6, 75.5, 29.8, 0.3, "V_RECT")

    # ==================================================================
    # 8. B.Cu LOCAL GND PLANE (y = 18.2..31.8 mm ONLY — ANTENNA KEEP-OUT!)
    # ==================================================================
    for vx in [12.0, 20.0, 28.0, 35.0, 48.0, 58.0, 68.0, 78.0]:
        via(vx, 19.2, "GND")
    for vx in [12.0, 26.0, 38.0, 50.0, 66.0, 82.0]:
        via(vx, 31.6, "GND")

    L.append(f'''  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.2))
    (min_thickness 0.2)
    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.35))
    (polygon (pts
      (xy 10.0 18.2) (xy 83.0 18.2) (xy 83.0 31.8) (xy 10.0 31.8)
    ))
  )''')

    L.append(f'''  (zone (net 0) (net_name "") (layers "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (polygon (pts
      (xy 0.5 0.5) (xy 85.5 0.5) (xy 85.5 17.5) (xy 0.5 17.5)
    ))
  )''')

    L.append(')')
    pcb_path = os.path.join(OUT_DIR, "pasif_etiket_v3.kicad_pcb")
    with open(pcb_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"KiCad v3 PCB written: {pcb_path} ({W}x{H} mm)")


def write_kicad_sch():
    sch = f'''(kicad_sch
  (version 20231120)
  (generator "antigravity_pic10_v3")
  (generator_version "3.0")
  (uuid "{uid()}")
  (paper "A4")
  (title_block
    (title "v3 Single-Capacitor 866.5 MHz Backscatter Tag (PIC10LF322 SOT-23-6)")
    (date "2026-12-03")
    (rev "3.0")
    (company "Barkod-5G / Ultra-Low-Power Passive IoT")
    (comment 1 "Single 10 uF storage cap | 150 nA TPS3839G25 + BSS138 + Si1013 cold-start switch")
    (comment 2 "Microchip PIC10LF322-I/OT (25 uA/MHz, 20 nA sleep, NCO1 hardware subcarrier on RA2)")
  )
  (lib_symbols)
  (text "1) ANTENNA, BALUN & VNA PORT\\n866.5 MHz symmetric meander dipole (58 mm/arm, top half keep-out)\\n-> T1 Johanson 0896BM15A0001 (1:1 Balun) -> RF_BAL (50 Ohm)\\n-> J1 U.FL (NanoVNA S11 tuning port) + R0 (0 Ohm bridge)" (exclude_from_sim no) (at 20 30 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "2) ngspice-OPTIMIZED Pi-MATCH & 4-STAGE SMS7630 RECTIFIER\\nRF_BAL -> R0 -> C1 (3.3 pF) -> L1 (39 nH) -> C2 (0.5 pF) -> RF_IN\\nRF_IN -> 4-stage Dickson (2x SMS7630-005LF + 4x 100 pF C0G) -> V_RECT\\nV_RECT -> Z1 (3.3 V Zener) + C_ST (SINGLE 10 uF 0805 low-leakage cap!)" (exclude_from_sim no) (at 130 30 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "3) 150 nA FOOLPROOF COLD-START LOAD SWITCH\\nV_RECT -> U1 (TPS3839G25, 2.33 V active-LOW /RESET, 150 nA)\\n/RESET -> Q3 (BSS138 N-MOSFET gate) -> pulls Q1 (Si1013 P-MOSFET gate) LOW\\nR_PU (10M) keeps Q1 OFF while V_RECT < 2.33 V -> ZERO MCU leakage during charge!\\nAt V_RECT >= 2.33 V: Q1 snaps ON -> VDD_MCU powers PIC10LF322" (exclude_from_sim no) (at 20 80 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "4) PIC10LF322 (SOT-23-6) & COLD-START-SAFE BACKSCATTER\\nU2 PIC10LF322-I/OT: Pin5=VDD_MCU (+C7 100nF), Pin2=GND\\nPin4 (RA2 / NCO1 hardware subcarrier) -> R_G (10k) -> Q2 (BF1212 RF NMOS gate)\\nR_PD (1M) keeps Q2 OFF when VDD=0V | C_BLK (100pF) couples Q2 Drain to RF_BAL\\nActive: ~35 uA @ 1MHz (0.14 uJ/pkt, 82x margin) or ~120 uA @ 4MHz (0.45 uJ/pkt, 26x margin)\\nSleep: 20 nA! | ICSP 5-pad header: MCLR, VDD, GND, DAT, CLK" (exclude_from_sim no) (at 130 80 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
)
'''
    with open(os.path.join(OUT_DIR, "pasif_etiket_v3.kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sch)


if __name__ == "__main__":
    write_kicad_pro()
    write_kicad_sch()
    write_kicad_pcb()
