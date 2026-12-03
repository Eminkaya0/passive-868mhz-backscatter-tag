#!/usr/bin/env python3
"""
v4.1 DIY — Hand-Solderable Thin (0.6 mm FR-4) Balun-less T-Match 866.5 MHz Backscatter Tag
------------------------------------------------------------------------------------------
Best of BOTH worlds (v3 hand-solderability + v4 balun-less T-Match efficiency & thinness):
  - Substrate : 0.6 mm thin FR-4 (standard $2 JLCPCB price, ~1.4 mm total thickness!)
  - Size      : 72.0 x 22.0 mm finished tag (+ 10.0 mm break-away ICSP tab = 82.0 x 22.0 mm)
  - Packages  : 100% HAND-SOLDERABLE with a regular soldering iron (0603, 0805, SOT-23, SOT-23-6!)
                NO DFN, NO 0402, NO Balun (T1), NO Inductor (L1)!
  - Tuning    : Adjustable T-Match loop (outer a=40 mm permanent + J_TL/J_TR 0R bridges for a=36 mm)
                + optional C_TUNE (0603 DNP) + 1 mm dipole trim scale + 4 large multimeter test pads!
  - MCU       : Microchip PIC10LF322-I/OT (SOT-23-6, 0.95 mm pitch — easy hand solder!)
"""
import json
import os
import uuid

OUT_DIR = "antigravity/pasif_pcb_v4_diy"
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
        "meta": {"filename": "pasif_etiket_v4_diy.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"clearance": 0.16, "name": "Default", "track_width": 0.25, "via_diameter": 0.60, "via_drill": 0.30},
                {"clearance": 0.20, "name": "RF_TMATCH", "track_width": 0.80, "via_diameter": 0.60, "via_drill": 0.30},
            ]
        },
    }
    with open(os.path.join(OUT_DIR, "pasif_etiket_v4_diy.kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)


def write_kicad_pcb():
    W_TAG = 72.0
    W_ALL = 82.0
    H = 22.0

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
        '  (generator "antigravity_v4_diy")',
        '  (generator_version "4.1")',
        '  (general (thickness 0.6) (legacy_teardrops no))',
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

    # Outline + CUT line + clear Turkish/English silkscreen
    L.append(f'  (gr_rect (start 0 0) (end {W_ALL} {H}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid()}"))')
    L.append(f'  (gr_line (start {W_TAG} 0.4) (end {W_TAG} {H-0.4}) (stroke (width 0.16) (type dash)) (layer "F.SilkS") (uuid "{uid()}"))')
    L.append(f'  (gr_text "v4.1 DIY · 0.6mm FR4 · T-MATCH 866.5MHz · PIC10LF322 (0603/SOT23)" (at 36.0 1.0 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.85 0.85) (thickness 0.14))))')
    L.append(f'  (gr_text "KES / CUT" (at 70.6 11.0 90) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))')
    L.append(f'  (gr_text "ICSP" (at 77.0 1.4 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.85 0.85) (thickness 0.14))))')

    # 100% Hand-solderable footprints: 0603, 0805, SOT-23, SOT-23-6!
    def fp_0603(ref, val, x, y, rot, n1, n2):
        return f'''  (footprint "R_0603"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} {rot})
    (property "Reference" "{ref}" (at 0 -1.45 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 1.45 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (pad "1" smd roundrect (at -0.8 0 {rot}) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.8 0 {rot}) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n2)} (uuid "{uid()}"))
  )'''

    def fp_0805(ref, val, x, y, rot, n1, n2):
        return f'''  (footprint "C_0805"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} {rot})
    (property "Reference" "{ref}" (at 0 -1.7 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 1.7 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (pad "1" smd roundrect (at -0.95 0 {rot}) (size 0.9 1.3) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.95 0 {rot}) (size 0.9 1.3) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(n2)} (uuid "{uid()}"))
  )'''

    def fp_sot23(ref, val, x, y, p1, p2, p3):
        return f'''  (footprint "SOT-23"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.3 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.3 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.45 -0.65) (end 1.45 0.65) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95  1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.95  1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at  0.00 -1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
  )'''

    def fp_sot23_6(ref, val, x, y, p1, p2, p3, p4, p5, p6):
        return f'''  (footprint "SOT-23-6"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.6 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.6 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.5 -0.8) (end 1.5 0.8) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (fp_circle (center -1.1 0.45) (end -0.9 0.45) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at  0.00  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at  0.95  1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
    (pad "4" smd roundrect (at  0.95 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p4)} (uuid "{uid()}"))
    (pad "5" smd roundrect (at  0.00 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p5)} (uuid "{uid()}"))
    (pad "6" smd roundrect (at -0.95 -1.25) (size 0.55 0.95) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p6)} (uuid "{uid()}"))
  )'''

    def fp_nettie(ref, x, y):
        return f'''  (footprint "NetTie_RF_TMatch"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (attr smd exclude_from_pos_files exclude_from_bom)
    (net_tie_pad_groups "1,2")
    (property "Reference" "{ref}" (at 0 -1.8 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (property "Value" "T_MATCH_TIE" (at 0 1.8 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.08))))
    (pad "1" smd rect (at -1.2 0) (size 2.5 2.2) (layers "F.Cu") {n("RF_IN")} (uuid "{uid()}"))
    (pad "2" smd rect (at  1.2 0) (size 2.5 2.2) (layers "F.Cu") {n("GND")} (uuid "{uid()}"))
  )'''

    def fp_pad(ref, x, y, net_name, sz=1.4):
        return f'''  (footprint "TP_Pad"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.45 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{net_name}" (at 0 1.45 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.1))))
    (pad "1" smd circle (at 0 0) (size {sz} {sz}) (layers "F.Cu" "F.Mask") {n(net_name)} (uuid "{uid()}"))
  )'''

    def seg(x1, y1, x2, y2, w, net_name, layer="F.Cu"):
        L.append(f'  (segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (width {w:.2f}) (layer "{layer}") (net {net_id[net_name]}) (uuid "{uid()}"))')

    def via(x, y, net_name="GND"):
        L.append(f'  (via (at {x:.3f} {y:.3f}) (size 0.60) (drill 0.30) (layers "F.Cu" "B.Cu") (net {net_id[net_name]}) (uuid "{uid()}"))')

    # ==================================================================
    # 1. ADJUSTABLE BALUN-LESS T-MATCH DIPOLE (866.5 MHz, 0.6 mm FR-4)
    #    Outer T-loop a=40 mm (x=16..56), inner 0R tuning jumpers J_TL(18) & J_TR(54) for a=36 mm!
    #    Main dipole folded into 72 x 22 mm with 1 mm trim ticks on both wing tips!
    # ==================================================================
    L.append(fp_nettie("NT1", 36.0, 3.2))

    # LEFT HALF (RF_IN): x=34.5 -> 4.0 at y=3.2 + end-folded wing (x=4..9, y=3.2..18.5)
    seg(34.5, 3.2, 4.0, 3.2, 2.2, "RF_IN")
    seg(4.0, 3.2, 4.0, 18.5, 2.2, "RF_IN")
    seg(4.0, 18.5, 9.0, 18.5, 2.2, "RF_IN")
    seg(9.0, 18.5, 9.0, 9.5, 2.2, "RF_IN")
    # Outer T-Match post at x=16.0 (a=40 mm default open), horizontal T-bar at y=7.4 -> feed (32.5, 7.4)
    seg(16.0, 3.2, 16.0, 7.4, 0.8, "RF_IN")
    seg(16.0, 7.4, 32.5, 7.4, 0.8, "RF_IN")
    # Optional 0603 0R tuning bridge J_TL at x=18.5 (solder 0R for shorter a=35 mm loop on cardboard/plastic!)
    L.append(fp_0603("J_TL", "0R_TUNE", 19.0, 5.3, 90, "RF_IN", "RF_IN"))
    seg(19.0, 3.2, 19.0, 4.5, 0.6, "RF_IN")
    seg(19.0, 6.1, 19.0, 7.4, 0.6, "RF_IN")

    # RIGHT HALF (GND): exact mirror!
    seg(37.5, 3.2, 68.0, 3.2, 2.2, "GND")
    seg(68.0, 3.2, 68.0, 18.5, 2.2, "GND")
    seg(68.0, 18.5, 63.0, 18.5, 2.2, "GND")
    seg(63.0, 18.5, 63.0, 9.5, 2.2, "GND")
    seg(56.0, 3.2, 56.0, 7.4, 0.8, "GND")
    seg(56.0, 7.4, 39.5, 7.4, 0.8, "GND")
    L.append(fp_0603("J_TR", "0R_TUNE", 53.0, 5.3, 90, "GND", "GND"))
    seg(53.0, 3.2, 53.0, 4.5, 0.6, "GND")
    seg(53.0, 6.1, 53.0, 7.4, 0.6, "GND")
    # Drop GND tie cleanly below y=7.9 keep-out at x=46.0 (3.6 mm clear of RF_IN via at 42.4!)
    seg(46.0, 7.4, 46.0, 8.8, 0.5, "GND")
    via(46.0, 8.8, "GND")

    # ==================================================================
    # 2. HAND-SOLDERABLE CIRCUIT ISLAND (x = 12..60 mm, y = 9.0..18.5 mm)
    #    100% 0603 / 0805 / SOT-23 / SOT-23-6!
    # ==================================================================
    # Optional fine-tune cap C_TUNE (0603 DNP) right at RF_IN feed (32.5, 11.4)
    L.append(fp_0603("C_TUNE", "DNP_pF", 32.5, 11.4, 90, "GND", "RF_IN"))
    seg(32.5, 7.4, 32.5, 10.6, 0.4, "RF_IN")
    via(32.5, 13.4, "GND"); seg(32.5, 12.2, 32.5, 13.4, 0.3, "GND")

    # --- Backscatter Modulator (LEFT of feed): C_BLK + Q2 (SOT-23) + R_PD + R_G ---
    L.append(fp_0603("C_BLK", "100pF", 29.8, 10.6, 0, "SW_RF", "RF_IN"))
    seg(32.5, 10.6, 30.6, 10.6, 0.35, "RF_IN")

    L.append(fp_sot23("Q2", "BF1212", 26.2, 11.7, "SW_GATE", "GND", "SW_RF"))
    seg(29.0, 10.6, 26.2, 10.6, 0.35, "SW_RF")
    via(27.15, 14.0, "GND"); seg(27.15, 12.8, 27.15, 14.0, 0.3, "GND")

    L.append(fp_0603("R_PD", "1M", 22.4, 12.8, 0, "GND", "SW_GATE"))
    seg(23.2, 12.8, 25.25, 12.8, 0.25, "SW_GATE")
    via(20.6, 12.8, "GND"); seg(21.6, 12.8, 20.6, 12.8, 0.3, "GND")

    L.append(fp_0603("R_G", "10k", 25.25, 15.2, 90, "SW_CTRL", "SW_GATE"))
    seg(25.25, 12.8, 25.25, 14.4, 0.25, "SW_GATE")

    # --- MCU: U2 PIC10LF322-I/OT (SOT-23-6, 0.95 mm pitch — easy hand solder!) @ (16.5, 13.5) ---
    #   Pin1(15.55,14.75)=ICSP_DAT, Pin2(16.5,14.75)=GND, Pin3(17.45,14.75)=ICSP_CLK
    #   Pin4(17.45,12.25)=SW_CTRL,  Pin5(16.5,12.25)=VDD_MCU, Pin6(15.55,12.25)=ICSP_MCLR
    L.append(fp_sot23_6("U2", "PIC10LF322", 16.5, 13.5,
                        "ICSP_DAT", "GND", "ICSP_CLK",
                        "SW_CTRL", "VDD_MCU", "ICSP_MCLR"))
    via(16.5, 16.0, "GND"); seg(16.5, 14.75, 16.5, 16.0, 0.3, "GND")

    # C7 (100 nF 0603) @ (12.8, 12.0, rot=90): pad1=GND(12.8,12.8), pad2=VDD_MCU(12.8,11.2)
    L.append(fp_0603("C7", "100nF", 12.8, 12.0, 90, "GND", "VDD_MCU"))
    seg(12.8, 11.2, 16.5, 11.2, 0.3, "VDD_MCU")
    seg(16.5, 11.2, 16.5, 12.25, 0.3, "VDD_MCU")
    via(12.8, 14.0, "GND"); seg(12.8, 12.8, 12.8, 14.0, 0.3, "GND")

    # SW_CTRL from U2 p4 (17.45, 12.25) -> B.Cu lane y=10.2 -> R_G pad1 (25.25, 16.0)
    via(18.6, 12.25, "SW_CTRL"); seg(17.45, 12.25, 18.6, 12.25, 0.25, "SW_CTRL")
    via(23.8, 16.0, "SW_CTRL")
    seg(18.6, 12.25, 18.6, 10.2, 0.25, "SW_CTRL", "B.Cu")
    seg(18.6, 10.2, 23.8, 10.2, 0.25, "SW_CTRL", "B.Cu")
    seg(23.8, 10.2, 23.8, 16.0, 0.25, "SW_CTRL", "B.Cu")
    seg(23.8, 16.0, 25.25, 16.0, 0.25, "SW_CTRL")

    # --- 4-Stage SMS7630 Dickson Rectifier (CENTER-RIGHT: x = 34..53) ---
    L.append(fp_0603("C3", "100pF", 35.6, 10.6, 0, "RF_IN", "D_MID1"))
    seg(32.5, 10.6, 34.8, 10.6, 0.35, "RF_IN")

    L.append(fp_sot23("D1", "SMS7630-005", 38.8, 11.7, "GND", "D_MID2", "D_MID1"))
    seg(36.4, 10.6, 38.8, 10.6, 0.3, "D_MID1")
    via(37.85, 14.0, "GND"); seg(37.85, 12.8, 37.85, 14.0, 0.3, "GND")

    L.append(fp_0603("C5", "100pF", 41.6, 13.6, 90, "GND", "D_MID2"))
    seg(39.75, 12.8, 41.6, 12.8, 0.3, "D_MID2")
    via(41.6, 15.5, "GND"); seg(41.6, 14.4, 41.6, 15.5, 0.3, "GND")

    L.append(fp_0603("C4", "100pF", 43.2, 10.6, 0, "RF_IN", "D_MID3"))
    # Feed RF_IN to C4 via B.Cu along y=9.2 (clears GND via at 43.0, 8.8? Move GND via to 46.5, 8.8! Keep RF_IN at y=9.2!)
    via(32.5, 9.2, "RF_IN")
    via(42.4, 9.2, "RF_IN"); seg(32.5, 9.2, 42.4, 9.2, 0.35, "RF_IN", "B.Cu")
    seg(42.4, 9.2, 42.4, 10.6, 0.3, "RF_IN")

    L.append(fp_sot23("D2", "SMS7630-005", 46.5, 11.7, "D_MID2", "V_RECT", "D_MID3"))
    seg(44.0, 10.6, 46.5, 10.6, 0.3, "D_MID3")
    seg(41.6, 12.8, 45.55, 12.8, 0.3, "D_MID2")

    L.append(fp_0603("C6", "100pF", 49.4, 13.6, 90, "GND", "V_RECT"))
    seg(47.45, 12.8, 49.4, 12.8, 0.3, "V_RECT")
    via(49.4, 15.5, "GND"); seg(49.4, 14.4, 49.4, 15.5, 0.3, "GND")

    L.append(fp_0603("Z1", "3.3V_ZEN", 52.0, 13.6, 90, "GND", "V_RECT"))
    seg(49.4, 12.8, 52.0, 12.8, 0.3, "V_RECT")
    via(52.0, 15.5, "GND"); seg(52.0, 14.4, 52.0, 15.5, 0.3, "GND")

    # SINGLE 10 uF 0805 Storage Capacitor (hand-solderable!) @ (55.2, 13.6, rot=90): pad1=GND(14.55), pad2=V_RECT(12.65)
    L.append(fp_0805("C_ST", "10uF_6V3", 55.2, 13.6, 90, "GND", "V_RECT"))
    seg(52.0, 12.8, 55.2, 12.8, 0.35, "V_RECT")
    seg(55.2, 12.8, 55.2, 12.65, 0.35, "V_RECT")
    via(55.2, 15.8, "GND"); seg(55.2, 14.55, 55.2, 15.8, 0.35, "GND")

    # --- 150 nA Cold-Start Load Switch (U1 -> Q3 + R_PU -> Q1) cleanly placed below/right ---
    # U1 (TPS3839G25 SOT-23) @ (59.5, 11.7): p1=GND(58.55,12.8), p2=SUP_NRST(60.45,12.8), p3=V_RECT(59.5,10.6)
    L.append(fp_sot23("U1", "TPS3839G25", 59.5, 11.7, "GND", "SUP_NRST", "V_RECT"))
    seg(55.2, 12.65, 55.2, 10.6, 0.3, "V_RECT")
    seg(55.2, 10.6, 59.5, 10.6, 0.3, "V_RECT")
    via(58.55, 14.0, "GND"); seg(58.55, 12.8, 58.55, 14.0, 0.3, "GND")

    # Q3 (BSS138 SOT-23) @ (58.8, 16.5): p1=SUP_NRST(57.85,17.6), p2=GND(59.75,17.6), p3=PMOS_G(58.8,15.4)
    L.append(fp_sot23("Q3", "BSS138", 58.8, 16.5, "SUP_NRST", "GND", "PMOS_G"))
    seg(60.45, 12.8, 61.4, 12.8, 0.25, "SUP_NRST")
    seg(61.4, 12.8, 61.4, 18.8, 0.25, "SUP_NRST")
    seg(61.4, 18.8, 57.85, 18.8, 0.25, "SUP_NRST")
    seg(57.85, 18.8, 57.85, 17.6, 0.25, "SUP_NRST")
    via(59.75, 16.5, "GND"); seg(59.75, 17.6, 59.75, 16.5, 0.3, "GND")

    # R_PU (10M 0603) @ (52.5, 17.4, rot=0): pad1=V_RECT(51.7), pad2=PMOS_G(53.3)
    L.append(fp_0603("R_PU", "10M", 52.5, 17.4, 0, "V_RECT", "PMOS_G"))
    via(55.2, 11.4, "V_RECT")
    via(51.7, 16.2, "V_RECT")
    seg(55.2, 11.4, 53.6, 11.4, 0.3, "V_RECT", "B.Cu")
    seg(53.6, 11.4, 53.6, 16.2, 0.3, "V_RECT", "B.Cu")
    seg(53.6, 16.2, 51.7, 16.2, 0.3, "V_RECT", "B.Cu")
    seg(51.7, 16.2, 51.7, 17.4, 0.3, "V_RECT")
    # PMOS_G from Q3 drain (58.8, 15.4) -> (57.0, 15.4) -> (57.0, 17.4) -> R_PU pad2 (53.3, 17.4)
    seg(58.8, 15.4, 57.0, 15.4, 0.25, "PMOS_G")
    seg(57.0, 15.4, 57.0, 17.4, 0.25, "PMOS_G")
    seg(57.0, 17.4, 53.3, 17.4, 0.25, "PMOS_G")

    # Q1 (DMG2305UX P-MOSFET SOT-23) @ (46.8, 16.6): p1=PMOS_G(45.85,17.7), p2=V_RECT(47.75,17.7), p3=VDD_MCU(46.8,15.5)
    L.append(fp_sot23("Q1", "DMG2305", 46.8, 16.6, "PMOS_G", "V_RECT", "VDD_MCU"))
    seg(51.7, 17.4, 47.75, 17.7, 0.3, "V_RECT")
    # Route PMOS_G cleanly on B.Cu at y=18.5 -> leaves F.Cu open below Q1 pad2 for TP_VR!
    via(53.3, 18.5, "PMOS_G"); seg(53.3, 17.4, 53.3, 18.5, 0.25, "PMOS_G")
    via(45.85, 18.8, "PMOS_G"); seg(53.3, 18.5, 45.85, 18.8, 0.25, "PMOS_G", "B.Cu")
    seg(45.85, 18.8, 45.85, 17.7, 0.25, "PMOS_G")

    # --- VDD_MCU B.Cu bus (y = 17.2 B.Cu) -> C7/U2 LEFT at x = 11.4 (ZERO CROSSINGS!) ---
    via(46.8, 15.5, "VDD_MCU")
    via(11.4, 11.2, "VDD_MCU"); seg(11.4, 11.2, 12.8, 11.2, 0.3, "VDD_MCU")
    seg(46.8, 15.5, 46.8, 17.2, 0.3, "VDD_MCU", "B.Cu")
    seg(46.8, 17.2, 11.4, 17.2, 0.3, "VDD_MCU", "B.Cu")
    seg(11.4, 17.2, 11.4, 11.2, 0.3, "VDD_MCU", "B.Cu")

    # ==================================================================
    # 3. 4 LARGE MULTIMETER / OSCILLOSCOPE TEST PADS (y = 19.2 mm)
    # ==================================================================
    L.append(fp_pad("TP_GND", 22.0, 19.0, "GND", 1.35))
    via(22.0, 16.0, "GND"); seg(22.0, 19.0, 22.0, 16.0, 0.3, "GND")
    L.append(fp_pad("TP_SW",  28.5, 19.0, "SW_CTRL", 1.35))
    seg(25.25, 16.0, 28.5, 16.0, 0.25, "SW_CTRL")
    seg(28.5, 16.0, 28.5, 19.0, 0.25, "SW_CTRL")
    L.append(fp_pad("TP_VDD", 36.5, 19.0, "VDD_MCU", 1.35))
    via(36.5, 17.2, "VDD_MCU"); seg(36.5, 17.2, 36.5, 19.0, 0.3, "VDD_MCU")
    L.append(fp_pad("TP_VR",  49.2, 19.2, "V_RECT", 1.35))
    seg(47.75, 17.7, 49.2, 17.7, 0.3, "V_RECT")
    seg(49.2, 17.7, 49.2, 19.2, 0.3, "V_RECT")

    # ==================================================================
    # 4. BREAK-AWAY 10 mm ICSP PROGRAMMING TAB (x = 72..82 mm — SNIP OFF AFTER FLASHING!)
    # ==================================================================
    L.append(fp_pad("MCLR", 78.5, 4.0,  "ICSP_MCLR", 1.45))
    L.append(fp_pad("GND",  75.0, 8.5,  "GND",       1.45))
    L.append(fp_pad("VDD",  75.0, 13.0, "VDD_MCU",   1.45))
    L.append(fp_pad("CLK",  78.5, 13.5, "ICSP_CLK",  1.45))
    L.append(fp_pad("DAT",  78.5, 18.0, "ICSP_DAT",  1.45))

    # GND tab -> right dipole wing (68.0, 8.5)
    seg(68.0, 8.5, 75.0, 8.5, 0.3, "GND")
    # VDD tab (75.0, 13.0) -> B.Cu lane y=17.2 -> (46.8, 17.2)
    via(75.0, 17.2, "VDD_MCU"); seg(75.0, 13.0, 75.0, 17.2, 0.25, "VDD_MCU")
    seg(75.0, 17.2, 46.8, 17.2, 0.25, "VDD_MCU", "B.Cu")
    # ICSP_MCLR (U2 p6: 15.55, 12.25) -> F.Cu down to (14.2, 19.8) -> B.Cu lane y=19.8 -> tab MCLR (78.5, 4.0)
    seg(15.55, 12.25, 14.2, 12.25, 0.2, "ICSP_MCLR")
    seg(14.2, 12.25, 14.2, 19.8, 0.2, "ICSP_MCLR")
    via(14.2, 19.8, "ICSP_MCLR")
    seg(14.2, 19.8, 76.8, 19.8, 0.2, "ICSP_MCLR", "B.Cu")
    seg(76.8, 19.8, 76.8, 4.0, 0.2, "ICSP_MCLR", "B.Cu")
    via(76.8, 4.0, "ICSP_MCLR"); seg(76.8, 4.0, 78.5, 4.0, 0.2, "ICSP_MCLR")
    # ICSP_CLK (U2 p3: 17.45, 14.75) -> INNER F.Cu lane y=20.45 -> tab CLK (78.5, 13.5)
    seg(17.45, 14.75, 17.45, 20.45, 0.2, "ICSP_CLK")
    seg(17.45, 20.45, 76.5, 20.45, 0.2, "ICSP_CLK")
    seg(76.5, 20.45, 76.5, 13.5, 0.2, "ICSP_CLK")
    seg(76.5, 13.5, 78.5, 13.5, 0.2, "ICSP_CLK")
    # ICSP_DAT (U2 p1: 15.55, 14.75) -> OUTER F.Cu lane y=21.15 -> tab DAT (78.5, 18.0)
    seg(15.55, 14.75, 15.55, 21.15, 0.2, "ICSP_DAT")
    seg(15.55, 21.15, 78.5, 21.15, 0.2, "ICSP_DAT")
    seg(78.5, 21.15, 78.5, 18.0, 0.2, "ICSP_DAT")

    # ==================================================================
    # 5. LOCAL B.Cu GND ISLAND (x = 12..61.5, y = 8.4..16.5 ONLY — ANTENNA KEEP-OUT!)
    # ==================================================================
    L.append(f'''  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.2))
    (min_thickness 0.2)
    (fill yes (thermal_gap 0.25) (thermal_bridge_width 0.3))
    (polygon (pts
      (xy 12.0 8.4) (xy 61.5 8.4) (xy 61.5 16.5) (xy 12.0 16.5)
    ))
  )''')

    # Strict Keep-Out under main dipole & T-Match loop (y = 0.4..7.9 mm)
    L.append(f'''  (zone (net 0) (net_name "") (layers "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (polygon (pts
      (xy 0.4 0.4) (xy 71.5 0.4) (xy 71.5 7.9) (xy 0.4 7.9)
    ))
  )''')

    L.append(')')
    pcb_path = os.path.join(OUT_DIR, "pasif_etiket_v4_diy.kicad_pcb")
    with open(pcb_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"KiCad v4.1 DIY PCB written: {pcb_path} ({W_TAG}x{H} mm sticker + 10 mm cut-off tab, 0.6 mm FR-4)")


def write_kicad_sch():
    sch = f'''(kicad_sch
  (version 20231120) (generator "antigravity_v4_diy") (generator_version "4.1") (uuid "{uid()}") (paper "A4")
  (title_block
    (title "v4.1 DIY Hand-Solderable Thin 0.6mm FR-4 — Adjustable T-Match 866.5MHz Tag")
    (date "2026-12-04") (rev "4.1") (company "Barkod-5G / DIY Passive IoT")
    (comment 1 "100% hand-solderable 0603 + 0805 + SOT-23 + SOT-23-6 (PIC10LF322-I/OT)")
    (comment 2 "Balun-less T-Match with J_TL/J_TR 0R tuning jumpers + C_TUNE DNP + 4 test pads + break-away ICSP")
  )
  (lib_symbols)
  (text "v4.1 DIY (ELDE LEHIMLENEBILIR INCE 0.6 mm FR-4 — 72x22x1.4 mm)\\n1) Balunsuz Ayarlanabilir T-Match Dipol: Dis kol a=40 mm | J_TL/J_TR (0R) lehimlenirse a=35 mm + C_TUNE opsiyonel\\n2) 4-Kademe SMS7630-005LF Dickson + Z1 3.3V + TEK 10 uF 0805 depo kondansatoru\\n3) 150 nA Soguk Baslatma: U1 TPS3839G25 -> Q3 BSS138 + R_PU 10M -> Q1 DMG2305UX P-MOSFET\\n4) U2 PIC10LF322-I/OT (SOT-23-6!) -> R_G 10k -> Q2 BF1212 Backscatter (R_PD 1M, C_BLK 100pF)\\n5) 4 Buyuk Test Padi (TP_GND, TP_SW, TP_VDD, TP_VR) + Makasla Kesilebilir 10 mm ICSP Kulakcigi" (exclude_from_sim no) (at 20 35 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
)
'''
    with open(os.path.join(OUT_DIR, "pasif_etiket_v4_diy.kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sch)


if __name__ == "__main__":
    write_kicad_pro()
    write_kicad_sch()
    write_kicad_pcb()
