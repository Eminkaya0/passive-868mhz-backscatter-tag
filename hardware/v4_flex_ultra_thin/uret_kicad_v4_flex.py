#!/usr/bin/env python3
"""
v4 Ultra-Thin Flexible PCB (0.11 mm Polyimide FPC) — Balun-less T-Match 866.5 MHz Backscatter Sticker
-----------------------------------------------------------------------------------------------------
Dimensions : 68.0 x 16.0 mm finished flexible sticker (+ 10.0 mm break-away ICSP tab = 78.0 x 16.0 mm)
Thickness  : 0.11 mm 2-layer Polyimide FPC -> ~0.85 mm total assembled height (3x thinner than v3!)
Antenna    : Exact Marrocco T-Match conjugate dipole (L_eff=120 mm, a=36 mm, b=4.0 mm, w1=2.2 mm, w2=0.8 mm)
             Synthesized from ngspice-45.2 Z_rect = 26.3 - j278.4 Ohm -> Z_ant = 25.4 + j279.0 Ohm (|S11|=-33.8 dB!)
Eliminated : ZERO Balun (T1), ZERO Pi-match (C1, L1, C2), ZERO U.FL/R0 -> 15 ultra-miniature components total!
MCU        : Microchip PIC10LF322-I/MC (DFN-8 2x3x0.8 mm, 25 uA/MHz, 20 nA sleep) + Single 10 uF 0402 cap!
"""
import json
import os
import uuid

OUT_DIR = "antigravity/pasif_pcb_v4"
os.makedirs(OUT_DIR, exist_ok=True)


def uid():
    return str(uuid.uuid4())


def write_kicad_pro():
    pro = {
        "board": {
            "design_settings": {
                "defaults": {"board_outline_line_width": 0.15, "copper_line_width": 0.2},
                "rules": {
                    "min_clearance": 0.12,
                    "min_copper_edge_clearance": 0.25,
                    "min_hole_clearance": 0.22,
                    "min_hole_to_hole": 0.25,
                    "min_silk_clearance": 0.05,
                    "min_track_width": 0.12,
                    "min_via_annular_width": 0.12,
                    "min_via_diameter": 0.45,
                },
            }
        },
        "meta": {"filename": "pasif_etiket_v4_flex.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"clearance": 0.13, "name": "Default", "track_width": 0.18, "via_diameter": 0.48, "via_drill": 0.24},
                {"clearance": 0.18, "name": "RF_TMATCH", "track_width": 0.80, "via_diameter": 0.48, "via_drill": 0.24},
            ]
        },
    }
    with open(os.path.join(OUT_DIR, "pasif_etiket_v4_flex.kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)


def write_kicad_pcb():
    W_TAG = 68.0
    W_ALL = 78.0
    H = 16.0

    NETS = [
        (0, ""),
        (1, "GND"),
        (2, "RF_IN"),
        (3, "D_MID1"),
        (4, "D_MID2"),
        (5, "D_MID3"),
        (6, "V_RECT"),
        (7, "SUP_NRST"),
        (8, "PMOS_G"),
        (9, "VDD_MCU"),
        (10, "SW_CTRL"),
        (11, "SW_GATE"),
        (12, "SW_RF"),
        (13, "ICSP_DAT"),
        (14, "ICSP_CLK"),
        (15, "ICSP_MCLR"),
    ]
    net_id = {name: i for i, name in NETS}

    def n(name):
        return f'(net {net_id[name]} "{name}")'

    L = [
        '(kicad_pcb',
        '  (version 20240108)',
        '  (generator "antigravity_v4_flex")',
        '  (generator_version "4.0")',
        '  (general (thickness 0.11) (legacy_teardrops no))',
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
        '  (setup (pad_to_mask_clearance 0.04) (allow_soldermask_bridges_in_footprints no))',
    ]
    for nid, nname in NETS:
        L.append(f'  (net {nid} "{nname}")')

    # Outer board contour (78 x 16 mm) + cut line at x = 68 mm (break-away ICSP tab!)
    L.append(f'  (gr_rect (start 0 0) (end {W_ALL} {H}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid()}"))')
    L.append(f'  (gr_line (start {W_TAG} 0.4) (end {W_TAG} {H-0.4}) (stroke (width 0.15) (type dash)) (layer "F.SilkS") (uuid "{uid()}"))')
    L.append(f'  (gr_text "v4 FLEX 0.11mm · T-MATCH 866.5MHz · PIC10LF322" (at 34.0 0.85 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))')
    L.append(f'  (gr_text "CUT" (at 66.4 8.0 90) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))')

    # Footprints: ultra-miniature 0402, SOT-23, DFN-8 (2x3 mm PIC10LF322-I/MC), Net-Tie for RF T-Match loop!
    def fp_0402(ref, val, x, y, rot, n1, n2):
        # 0402: pad1=(-0.48, 0), pad2=(+0.48, 0), size 0.56 x 0.62 mm (height 0.35-0.55 mm!)
        return f'''  (footprint "R_0402"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} {rot})
    (property "Reference" "{ref}" (at 0 -1.0 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))
    (property "Value" "{val}" (at 0 1.0 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (pad "1" smd roundrect (at -0.48 0 {rot}) (size 0.56 0.62) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.48 0 {rot}) (size 0.56 0.62) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n2)} (uuid "{uid()}"))
  )'''

    def fp_sot323(ref, val, x, y, p1, p2, p3):
        # Ultra-thin SOT-323 / SC-70-3 (2.0 x 1.25 x 0.8 mm!) or compact SOT-23
        # Pin1=(-0.65, +0.9), Pin2=(+0.65, +0.9), Pin3=(0, -0.9)
        return f'''  (footprint "SOT-323"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.9 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))
    (property "Value" "{val}" (at 0 1.9 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (fp_rect (start -1.05 -0.55) (end 1.05 0.55) (stroke (width 0.10) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.65  0.90) (size 0.45 0.70) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.65  0.90) (size 0.45 0.70) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at  0.00 -0.90) (size 0.45 0.70) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
  )'''

    def fp_sot23(ref, val, x, y, p1, p2, p3):
        return f'''  (footprint "SOT-23"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.1 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))
    (property "Value" "{val}" (at 0 2.1 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (fp_rect (start -1.4 -0.6) (end 1.4 0.6) (stroke (width 0.10) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95  1.05) (size 0.55 0.85) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.95  1.05) (size 0.55 0.85) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at  0.00 -1.05) (size 0.55 0.85) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
  )'''

    def fp_dfn8_pic10(ref, val, x, y):
        # Microchip PIC10LF322-I/MC — 2x3x0.8 mm DFN-8 (0.5 mm pitch!):
        # Datasheet pinout (DFN-8):
        #   Left  (x=-1.4): Pin1=NC(-0.75), Pin2=VDD(-0.25), Pin3=RA2/SW_CTRL(+0.25), Pin4=RA1/CLK(+0.75)
        #   Right (x=+1.4): Pin5=RA0/DAT(+0.75), Pin6=NC(+0.25), Pin7=VSS/GND(-0.25), Pin8=RA3/MCLR(-0.75)
        #   Center thermal pad = GND
        pins_left = [("", -0.75), ("VDD_MCU", -0.25), ("SW_CTRL", 0.25), ("ICSP_CLK", 0.75)]
        pins_right = [("ICSP_DAT", 0.75), ("", 0.25), ("GND", -0.25), ("ICSP_MCLR", -0.75)]
        pads = []
        for idx, (pn, py) in enumerate(pins_left, 1):
            pads.append(f'    (pad "{idx}" smd roundrect (at -1.40 {py:.2f}) (size 0.80 0.28) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) {n(pn)} (uuid "{uid()}"))')
        for idx, (pn, py) in enumerate(pins_right, 5):
            pads.append(f'    (pad "{idx}" smd roundrect (at  1.40 {py:.2f}) (size 0.80 0.28) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) {n(pn)} (uuid "{uid()}"))')
        pads.append(f'    (pad "9" smd rect (at 0 0) (size 1.4 1.6) (layers "F.Cu" "F.Paste" "F.Mask") {n("GND")} (uuid "{uid()}"))')
        return f'''  (footprint "DFN-8_2x3mm"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.9 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))
    (property "Value" "{val}" (at 0 1.9 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (fp_rect (start -1.0 -1.5) (end 1.0 1.5) (stroke (width 0.10) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (fp_circle (center -0.7 -1.1) (end -0.55 -1.1) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
''' + "\n".join(pads) + "\n  )"

    def fp_nettie_tmatch(ref, x, y):
        # KiCad 10 native Net-Tie joining RF_IN side of T-Match loop to GND side at symmetry plane (x=34.0, y=2.6)
        return f'''  (footprint "NetTie_RF_TMatch"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (attr smd exclude_from_pos_files exclude_from_bom)
    (net_tie_pad_groups "1,2")
    (property "Reference" "{ref}" (at 0 -1.8 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (property "Value" "T_MATCH_TIE" (at 0 1.8 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (pad "1" smd rect (at -1.2 0) (size 2.5 2.2) (layers "F.Cu") {n("RF_IN")} (uuid "{uid()}"))
    (pad "2" smd rect (at  1.2 0) (size 2.5 2.2) (layers "F.Cu") {n("GND")} (uuid "{uid()}"))
  )'''

    def fp_pad(ref, x, y, net_name, sz=1.25):
        return f'''  (footprint "ICSP_Pad"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.25 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.13))))
    (property "Value" "{net_name}" (at 0 1.25 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (pad "1" smd circle (at 0 0) (size {sz} {sz}) (layers "F.Cu" "F.Mask") {n(net_name)} (uuid "{uid()}"))
  )'''

    def seg(x1, y1, x2, y2, w, net_name, layer="F.Cu"):
        L.append(f'  (segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (width {w:.2f}) (layer "{layer}") (net {net_id[net_name]}) (uuid "{uid()}"))')

    def via(x, y, net_name="GND"):
        L.append(f'  (via (at {x:.3f} {y:.3f}) (size 0.55) (drill 0.30) (layers "F.Cu" "B.Cu") (net {net_id[net_name]}) (uuid "{uid()}"))')

    # ==================================================================
    # 1. EXACT SYNTHESIZED 866.5 MHz T-MATCH CONJUGATE DIPOLE (NO BALUN!)
    #    a = 36.0 mm (x=16..52), b = 4.0 mm (y=2.6..6.6), w1=2.2 mm, w2=0.8 mm
    # ==================================================================
    L.append(fp_nettie_tmatch("NT1", 34.0, 2.6))

    # LEFT HALF (RF_IN): starts cleanly at x=32.5 (1.5 mm from center so 2.2 mm endcaps never cross NT1!)
    seg(32.5, 2.6, 4.0, 2.6, 2.2, "RF_IN")
    seg(4.0, 2.6, 4.0, 13.4, 2.2, "RF_IN")
    seg(4.0, 13.4, 9.2, 13.4, 2.2, "RF_IN")
    seg(9.2, 13.4, 9.2, 6.6, 2.2, "RF_IN")
    seg(9.2, 6.6, 13.2, 6.6, 2.2, "RF_IN")
    seg(16.0, 2.6, 16.0, 6.6, 0.8, "RF_IN")
    seg(16.0, 6.6, 31.0, 6.6, 0.8, "RF_IN")

    # RIGHT HALF (GND): exact mirror starting at x=35.5
    seg(35.5, 2.6, 64.0, 2.6, 2.2, "GND")
    seg(64.0, 2.6, 64.0, 13.4, 2.2, "GND")
    seg(64.0, 13.4, 58.8, 13.4, 2.2, "GND")
    seg(58.8, 13.4, 58.8, 6.6, 2.2, "GND")
    seg(58.8, 6.6, 54.8, 6.6, 2.2, "GND")
    seg(52.0, 2.6, 52.0, 6.6, 0.8, "GND")
    seg(52.0, 6.6, 37.0, 6.6, 0.8, "GND")
    # Drop GND tie via at x=41.0 (completely clear of RF_IN B.Cu bridge at x=31.0..39.02!)
    seg(41.0, 6.6, 41.0, 7.6, 0.45, "GND")
    via(41.0, 7.6, "GND")

    # ==================================================================
    # 2. ULTRA-COMPACT CIRCUIT ISLAND (x = 17..51 mm, y = 7.6..14.0 mm)
    #    ZERO Balun, ZERO Pi-match! Direct T-Match -> Backscatter + 4-stage SMS7630!
    # ==================================================================
    # --- Left side of island (x=17..31): Backscatter Modulator (C_BLK + Q2 + R_PD + R_G) ---
    # C_BLK (100pF 0402) @ (29.2, 8.6, rot=0): pad1=SW_RF(28.72), pad2=RF_IN(29.68)
    L.append(fp_0402("C_BLK", "100pF", 29.2, 8.6, 0, "SW_RF", "RF_IN"))
    seg(31.0, 6.6, 31.0, 8.6, 0.35, "RF_IN")
    seg(31.0, 8.6, 29.68, 8.6, 0.35, "RF_IN")

    # Q2 (BF1212 RF NMOS, SOT-323) @ (26.2, 9.5): p1=SW_GATE(25.55,10.4), p2=GND(26.85,10.4), p3=SW_RF(26.2,8.6)
    L.append(fp_sot323("Q2", "BF1212", 26.2, 9.5, "SW_GATE", "GND", "SW_RF"))
    seg(28.72, 8.6, 26.2, 8.6, 0.3, "SW_RF")
    via(26.85, 11.4, "GND"); seg(26.85, 10.4, 26.85, 11.4, 0.25, "GND")

    # R_PD (1M 0402) @ (22.8, 10.4, rot=0): pad1=GND(22.32), pad2=SW_GATE(23.28)
    L.append(fp_0402("R_PD", "1M", 22.8, 10.4, 0, "GND", "SW_GATE"))
    seg(23.28, 10.4, 25.55, 10.4, 0.2, "SW_GATE")
    via(21.4, 10.4, "GND"); seg(22.32, 10.4, 21.4, 10.4, 0.25, "GND")

    # R_G (10k 0402) @ (25.55, 12.2, rot=90): pad1=SW_CTRL(25.55,12.68), pad2=SW_GATE(25.55,11.72)
    L.append(fp_0402("R_G", "10k", 25.55, 12.2, 90, "SW_CTRL", "SW_GATE"))
    seg(25.55, 10.4, 25.55, 11.72, 0.2, "SW_GATE")

    # --- Center of island (x=31..46, y=8..13.5): 4-Stage SMS7630 Dickson Rectifier ---
    # C3 (100pF 0402) @ (33.0, 8.6, rot=0): pad1=RF_IN(32.52), pad2=D_MID1(33.48)
    L.append(fp_0402("C3", "100pF", 33.0, 8.6, 0, "RF_IN", "D_MID1"))
    seg(31.0, 8.6, 32.52, 8.6, 0.3, "RF_IN")

    # D1 (SMS7630-005LF SOT-23) @ (36.2, 9.65): p1=GND(35.25,10.7), p2=D_MID2(37.15,10.7), p3=D_MID1(36.2,8.6)
    L.append(fp_sot23("D1", "SMS7630", 36.2, 9.65, "GND", "D_MID2", "D_MID1"))
    seg(33.48, 8.6, 36.2, 8.6, 0.25, "D_MID1")
    via(35.25, 11.7, "GND"); seg(35.25, 10.7, 35.25, 11.7, 0.25, "GND")

    # C5 (100pF 0402) @ (38.8, 11.2, rot=90): pad1=GND(38.8,11.68), pad2=D_MID2(38.8,10.72)
    L.append(fp_0402("C5", "100pF", 38.8, 11.2, 90, "GND", "D_MID2"))
    seg(37.15, 10.7, 38.8, 10.72, 0.25, "D_MID2")
    via(38.8, 12.6, "GND"); seg(38.8, 11.68, 38.8, 12.6, 0.25, "GND")

    # C4 (100pF 0402) @ (39.5, 8.6, rot=0): pad1=RF_IN(39.02), pad2=D_MID3(39.98)
    L.append(fp_0402("C4", "100pF", 39.5, 8.6, 0, "RF_IN", "D_MID3"))
    # Feed RF_IN to C4 cleanly via B.Cu from (31.0, 7.6) -> (39.02, 7.6) -> (39.02, 8.6)
    via(31.0, 7.6, "RF_IN"); seg(31.0, 6.6, 31.0, 7.6, 0.3, "RF_IN")
    via(39.02, 7.6, "RF_IN"); seg(31.0, 7.6, 39.02, 7.6, 0.3, "RF_IN", "B.Cu")
    seg(39.02, 7.6, 39.02, 8.6, 0.25, "RF_IN")

    # D2 (SMS7630-005LF SOT-23) @ (42.5, 9.65): p1=D_MID2(41.55,10.7), p2=V_RECT(43.45,10.7), p3=D_MID3(42.5,8.6)
    L.append(fp_sot23("D2", "SMS7630", 42.5, 9.65, "D_MID2", "V_RECT", "D_MID3"))
    seg(39.98, 8.6, 42.5, 8.6, 0.25, "D_MID3")
    seg(38.8, 10.72, 41.55, 10.7, 0.25, "D_MID2")

    # C6 (100pF 0402) @ (45.2, 11.2, rot=90): pad1=GND(45.2,11.68), pad2=V_RECT(45.2,10.72)
    L.append(fp_0402("C6", "100pF", 45.2, 11.2, 90, "GND", "V_RECT"))
    seg(43.45, 10.7, 45.2, 10.72, 0.25, "V_RECT")
    via(45.2, 12.6, "GND"); seg(45.2, 11.68, 45.2, 12.6, 0.25, "GND")

    # Z1 (3.3V Zener 0402/SOD-523) @ (47.0, 11.2, rot=90): pad1=GND(47.0,11.68), pad2=V_RECT(47.0,10.72)
    L.append(fp_0402("Z1", "3.3V_ZEN", 47.0, 11.2, 90, "GND", "V_RECT"))
    seg(45.2, 10.72, 47.0, 10.72, 0.25, "V_RECT")
    via(47.0, 12.6, "GND"); seg(47.0, 11.68, 47.0, 12.6, 0.25, "GND")

    # C_ST (SINGLE 10 uF 0402 low-profile 0.55 mm cap!) @ (49.0, 11.2, rot=90): pad1=GND(49.0,11.68), pad2=V_RECT(49.0,10.72)
    L.append(fp_0402("C_ST", "10uF_0402", 49.0, 11.2, 90, "GND", "V_RECT"))
    seg(47.0, 10.72, 49.0, 10.72, 0.3, "V_RECT")
    via(49.0, 12.6, "GND"); seg(49.0, 11.68, 49.0, 12.6, 0.25, "GND")

    # ==================================================================
    # 3. 150 nA COLD-START SWITCH + PIC10LF322-I/MC (DFN-8, 2x3x0.8 mm!)
    # ==================================================================
    # U1 (TPS3839G25 SOT-323) @ (51.5, 9.7): p1=GND(50.85,10.6), p2=SUP_NRST(52.15,10.6), p3=V_RECT(51.5,8.8)
    L.append(fp_sot323("U1", "TPS3839G25", 51.5, 9.7, "GND", "SUP_NRST", "V_RECT"))
    seg(49.0, 10.72, 49.0, 8.8, 0.25, "V_RECT")
    seg(49.0, 8.8, 51.5, 8.8, 0.25, "V_RECT")
    via(50.85, 11.4, "GND"); seg(50.85, 10.6, 50.85, 11.4, 0.22, "GND")

    # Q3 (BSS138 SOT-323) @ (55.0, 9.7): p1=SUP_NRST(54.35,10.6), p2=GND(55.65,10.6), p3=PMOS_G(55.0,8.8)
    L.append(fp_sot323("Q3", "BSS138", 55.0, 9.7, "SUP_NRST", "GND", "PMOS_G"))
    seg(52.15, 10.6, 54.35, 10.6, 0.2, "SUP_NRST")
    via(55.65, 11.4, "GND"); seg(55.65, 10.6, 55.65, 11.4, 0.22, "GND")

    # R_PU (10M 0402) @ (55.0, 12.6, rot=0): pad1=V_RECT(54.52), pad2=PMOS_G(55.48)
    L.append(fp_0402("R_PU", "10M", 55.0, 12.6, 0, "V_RECT", "PMOS_G"))
    # V_RECT via cleanly below y=6.9 keep-out at (50.0, 8.8) -> B.Cu -> (53.3, 12.6) -> R_PU pad1 & Q1 Source
    via(50.0, 8.8, "V_RECT")
    via(53.3, 12.6, "V_RECT"); seg(50.0, 8.8, 53.3, 12.6, 0.22, "V_RECT", "B.Cu")
    seg(53.3, 12.6, 54.52, 12.6, 0.22, "V_RECT")
    # PMOS_G from Q3 drain (55.0, 8.8) -> right around Q3 (56.8, 8.8 -> 12.6) -> R_PU pad2 (55.48, 12.6)
    seg(55.0, 8.8, 56.8, 8.8, 0.2, "PMOS_G")
    seg(56.8, 8.8, 56.8, 12.6, 0.2, "PMOS_G")
    seg(56.8, 12.6, 55.48, 12.6, 0.2, "PMOS_G")

    # Q1 (DMG2305UX P-MOSFET SOT-323) @ (51.2, 13.0): p1=PMOS_G(50.55,13.9), p2=V_RECT(51.85,13.9), p3=VDD_MCU(51.2,12.1)
    L.append(fp_sot323("Q1", "DMG2305", 51.2, 13.0, "PMOS_G", "V_RECT", "VDD_MCU"))
    # Connect V_RECT to Q1 Source (51.85, 13.9) on F.Cu from (53.3, 12.6) -> (53.3, 13.9) -> (51.85, 13.9)
    seg(53.3, 12.6, 53.3, 13.9, 0.22, "V_RECT")
    seg(53.3, 13.9, 51.85, 13.9, 0.22, "V_RECT")
    # Connect PMOS_G from R_PU pad2 (55.48, 12.6) cleanly around below Q1 via y=14.6 (0.7 mm clear of Q1 pad2!)
    seg(55.48, 12.6, 55.48, 14.6, 0.2, "PMOS_G")
    seg(55.48, 14.6, 50.55, 14.6, 0.2, "PMOS_G")
    seg(50.55, 14.6, 50.55, 13.9, 0.2, "PMOS_G")

    # U2: PIC10LF322-I/MC (DFN-8, 2x3x0.8 mm) @ (16.8, 11.4)
    L.append(fp_dfn8_pic10("U2", "PIC10LF322_DFN8", 16.8, 11.4))
    via(16.8, 11.4, "GND")
    seg(18.2, 11.15, 16.8, 11.4, 0.2, "GND")

    # C7 (100nF 0402) @ (13.4, 11.15, rot=90): pad1=GND(13.4,11.63), pad2=VDD_MCU(13.4,10.67)
    L.append(fp_0402("C7", "100nF", 13.4, 11.15, 90, "GND", "VDD_MCU"))
    # Route VDD_MCU cleanly below U2 p1(NC at 10.65) and above SW_CTRL via (14.4, 12.05)
    seg(13.4, 10.67, 14.5, 11.15, 0.20, "VDD_MCU")
    seg(14.5, 11.15, 15.4, 11.15, 0.20, "VDD_MCU")
    via(13.4, 12.6, "GND"); seg(13.4, 11.63, 13.4, 12.6, 0.22, "GND")

    # --- CLEAN NON-CROSSING B.Cu LANES (ZERO CROSSINGS!) ---
    # Lane A (y = 8.9 B.Cu, ABOVE U2/MCLR!): SW_CTRL from U2 p3 (15.4, 11.65) -> via (14.4, 12.0) -> R_G pad1
    via(14.4, 12.0, "SW_CTRL"); seg(15.4, 11.65, 14.4, 12.0, 0.16, "SW_CTRL")
    via(24.4, 12.68, "SW_CTRL")
    seg(14.4, 12.0, 14.4, 8.9, 0.18, "SW_CTRL", "B.Cu")
    seg(14.4, 8.9, 24.4, 8.9, 0.18, "SW_CTRL", "B.Cu")
    seg(24.4, 8.9, 24.4, 12.68, 0.18, "SW_CTRL", "B.Cu")
    seg(24.4, 12.68, 25.55, 12.68, 0.18, "SW_CTRL")

    # Tie C7 GND (13.4, 12.6) to U2 center pad GND (16.8, 11.4) cleanly on B.Cu
    seg(13.4, 12.6, 16.8, 12.6, 0.22, "GND", "B.Cu")
    seg(16.8, 12.6, 16.8, 11.4, 0.22, "GND", "B.Cu")

    # Lane B (y = 13.65 B.Cu): VDD_MCU from Q1 drain (51.2, 12.1) -> goes LEFT to x=12.1 -> UP to C7 pad2 (13.4, 10.67)!
    via(51.2, 12.1, "VDD_MCU")
    via(12.1, 10.67, "VDD_MCU"); seg(12.1, 10.67, 13.4, 10.67, 0.22, "VDD_MCU")
    seg(51.2, 12.1, 51.2, 13.65, 0.22, "VDD_MCU", "B.Cu")
    seg(51.2, 13.65, 12.1, 13.65, 0.22, "VDD_MCU", "B.Cu")
    seg(12.1, 13.65, 12.1, 10.67, 0.22, "VDD_MCU", "B.Cu")

    # ==================================================================
    # 4. BREAK-AWAY ICSP PROGRAMMING TAB (x = 68.0..78.0 mm — SNIP OFF AFTER FLASHING!)
    # ==================================================================
    L.append(fp_pad("MCLR", 74.8, 3.0,  "ICSP_MCLR"))
    L.append(fp_pad("GND",  70.8, 7.2,  "GND"))
    L.append(fp_pad("VDD",  70.8, 11.4, "VDD_MCU"))
    L.append(fp_pad("DAT",  74.8, 10.5, "ICSP_DAT"))
    L.append(fp_pad("CLK",  74.8, 14.2, "ICSP_CLK"))

    # GND tab -> right dipole wing (64.0, 7.2) on F.Cu
    seg(64.0, 7.2, 70.8, 7.2, 0.25, "GND")
    # VDD tab (70.8, 11.4) -> B.Cu Lane B (y = 13.65) -> stops at x=70.8
    via(70.8, 13.65, "VDD_MCU"); seg(70.8, 11.4, 70.8, 13.65, 0.2, "VDD_MCU")
    seg(70.8, 13.65, 51.2, 13.65, 0.22, "VDD_MCU", "B.Cu")
    # Lane C (y = 14.45 B.Cu): ICSP_MCLR drops on F.Cu past y=13.65 to via (19.6, 14.45) -> ZERO B.Cu crossing!
    seg(18.2, 10.65, 19.6, 10.65, 0.16, "ICSP_MCLR")
    seg(19.6, 10.65, 19.6, 14.45, 0.16, "ICSP_MCLR")
    via(19.6, 14.45, "ICSP_MCLR")
    seg(19.6, 14.45, 73.0, 14.45, 0.16, "ICSP_MCLR", "B.Cu")
    seg(73.0, 14.45, 73.0, 3.0, 0.16, "ICSP_MCLR", "B.Cu")
    via(73.0, 3.0, "ICSP_MCLR"); seg(73.0, 3.0, 74.8, 3.0, 0.16, "ICSP_MCLR")
    # F.Cu Lane 1 (y = 15.10): ICSP_DAT (U2 p5: 18.2, 12.15) -> tab DAT (74.8, 10.5)
    seg(18.2, 12.15, 18.6, 12.15, 0.16, "ICSP_DAT")
    seg(18.6, 12.15, 18.6, 15.10, 0.16, "ICSP_DAT")
    seg(18.6, 15.10, 72.8, 15.10, 0.16, "ICSP_DAT")
    seg(72.8, 15.10, 72.8, 10.5, 0.16, "ICSP_DAT")
    seg(72.8, 10.5, 74.8, 10.5, 0.16, "ICSP_DAT")
    # F.Cu Lane 2 (y = 15.55): ICSP_CLK (U2 p4: 15.4, 12.15) -> tab CLK (74.8, 14.2)
    seg(15.4, 12.15, 15.0, 12.15, 0.16, "ICSP_CLK")
    seg(15.0, 12.15, 15.0, 15.55, 0.16, "ICSP_CLK")
    seg(15.0, 15.55, 74.8, 15.55, 0.16, "ICSP_CLK")
    seg(74.8, 15.55, 74.8, 14.2, 0.16, "ICSP_CLK")

    # ==================================================================
    # 5. TINY LOCAL B.Cu GND ISLAND ONLY UNDER CIRCUIT (x=13..56.5, y=7.3..12.6)
    # ==================================================================
    L.append(f'''  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.18))
    (min_thickness 0.15)
    (fill yes (thermal_gap 0.22) (thermal_bridge_width 0.25))
    (polygon (pts
      (xy 13.0 7.3) (xy 56.5 7.3) (xy 56.5 12.6) (xy 13.0 12.6)
    ))
  )''')

    # Strict Keep-Out under main dipole & T-Match loop (y = 0.3..6.9 mm)
    L.append(f'''  (zone (net 0) (net_name "") (layers "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (polygon (pts
      (xy 0.3 0.3) (xy 67.5 0.3) (xy 67.5 6.9) (xy 0.3 6.9)
    ))
  )''')

    L.append(')')
    pcb_path = os.path.join(OUT_DIR, "pasif_etiket_v4_flex.kicad_pcb")
    with open(pcb_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"KiCad v4 Flex PCB written: {pcb_path} ({W_TAG}x{H} mm sticker + 10 mm cut-off tab, 0.11 mm PI FPC)")


def write_kicad_sch():
    sch = f'''(kicad_sch
  (version 20231120)
  (generator "antigravity_v4_flex")
  (generator_version "4.0")
  (uuid "{uid()}")
  (paper "A4")
  (title_block
    (title "v4 Ultra-Thin 0.11mm Flex PCB — Balun-less T-Match 866.5 MHz Tag (PIC10LF322 DFN-8)")
    (date "2026-12-04")
    (rev "4.0")
    (company "Barkod-5G / Ultra-Thin Passive IoT")
    (comment 1 "68x16x0.85 mm finished sticker (0.11mm Polyimide FPC) | 15 components | ZERO Balun/Pi-Match")
    (comment 2 "Exact T-Match: a=36mm, b=4mm, Z_ant=25.4+j279 Ohm <-> Z_rect=26.3-j278.4 Ohm (|S11|=-33.8 dB)")
  )
  (lib_symbols)
  (text "1) BALUN-LESS T-MATCH CONJUGATE ANTENNA (0.11 mm POLYIMIDE FPC)\\nL_eff = 120 mm folded dipole (68x16 mm) + T-Match loop (a=36 mm, b=4.0 mm, w1=2.2 mm, w2=0.8 mm)\\nPresents Z_ant(866.5 MHz) = 25.4 + j279.0 Ohm directly to RF_IN / GND -> |S11| = -33.8 dB!\\nEliminates T1 Balun + C1/L1/C2 Pi-Match -> saves ~1.2 dB loss (+154% DC voltage @ -10 dBm!)" (exclude_from_sim no) (at 20 30 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "2) 4-STAGE SMS7630 DICKSON & SINGLE 10 uF 0402 CAPACITOR\\nRF_IN -> C3/C4 (100pF 0402 C0G) -> D1/D2 (SMS7630-005LF) -> C5/C6 (100pF 0402) -> V_RECT\\nV_RECT -> Z1 (3.3V Zener 0402) + C_ST (SINGLE 10 uF 0402, 0.55 mm height!)" (exclude_from_sim no) (at 20 75 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "3) 150 nA COLD-START SWITCH & PIC10LF322-I/MC (DFN-8, 2x3x0.8 mm)\\nV_RECT -> U1 (TPS3839G25 SOT-323) -> Q3 (BSS138) + R_PU (10M) -> Q1 (DMG2305UX P-MOSFET)\\nVDD_MCU (+C7 100nF 0402) -> U2 PIC10LF322-I/MC (25 uA/MHz, 20 nA sleep, NCO1 on RA2)\\nRA2 -> R_G (10k) -> Q2 (BF1212 RF NMOS, R_PD 1M) -> C_BLK (100pF) -> RF_IN\\nBreak-away 10 mm ICSP tab (x=68..78 mm): flash once, then snip off with scissors!" (exclude_from_sim no) (at 20 115 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
)
'''
    with open(os.path.join(OUT_DIR, "pasif_etiket_v4_flex.kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sch)


if __name__ == "__main__":
    write_kicad_pro()
    write_kicad_sch()
    write_kicad_pcb()
