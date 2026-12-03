#!/usr/bin/env python3
"""
WISP 5.1 Tabanlı 866.5 MHz (BTK ETSI) Pilsiz RF Enerji Hasatlı Backscatter Etiket — v2 KiCad 10 Üretici
--------------------------------------------------------------------------------------------------------
Mimari (merkez-beslemeli simetrik RF düzeni — 86 x 42 mm, 2-katman FR-4, 1.6 mm):
  - ÜST YARI (y = 0..17.5 mm): %100 TOPRAKSIZ ANTEN BÖLGESİ (B.Cu keep-out!)
      Simetrik 866.5 MHz meandır dipol (sol ANT_P ~58 mm, sağ ANT_N ~58 mm) tam ortada (x=43 mm) buluşur.
  - ALT YARI (y = 18..42 mm): Lokal B.Cu GND düzlemi + via dikişleri + kompakt devre:
      1) T1 (Johanson 0896BM15A0001 1:1 Balun) tam merkezde — ANT_P/ANT_N < 3 mm simetrik giriş!
      2) J1 (Hirose U.FL NanoVNA test portu) + R0 (0 Ohm köprü)
      3) Q2 (Soğuk-başlatma güvenli RF NMOS backscatter şöntü) + C_BLK (100 pF) + R_G (10k) + R_PD (1M)
      4) Pi-Uyum Ağı (C1, L1, C2 — 0603) -> 4-Kademeli Dickson Doğrultucu (D1, D2 SMS7630-005LF + C3..C6 100pF)
      5) Z1 (3.3V Zener koruma) + C_ST (47 uF) + J_SOLAR (opsiyonel iç mekan güneş hücresi) + D_SOL
      6) U1 (TPS3839 voltaj süpervizörü) + Q1 (P-MOSFET soğuk-başlatma yük anahtarı) + R1 (10M)
      7) U2 (TI MSP430FR2433 TSSOP-20) + C7 (100 nF) + J_SBW (4-pin programlama) + 4 test padi.

Üretilen dosyalar (antigravity/pasif_pcb_v2/):
  - pasif_etiket_v2.kicad_pro
  - pasif_etiket_v2.kicad_sch
  - pasif_etiket_v2.kicad_pcb
"""
import json
import math
import os
import uuid

OUT_DIR = "antigravity/pasif_pcb_v2"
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
        "meta": {"filename": "pasif_etiket_v2.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"clearance": 0.16, "name": "Default", "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3},
                {"clearance": 0.20, "name": "RF_50R", "track_width": 0.5, "via_diameter": 0.6, "via_drill": 0.3},
            ]
        },
    }
    with open(os.path.join(OUT_DIR, "pasif_etiket_v2.kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)


def build_center_fed_arm(start_x, direction, y_feed=15.0):
    """
    866.5 MHz FR-4 (1.6 mm, eps_eff ~ 2.55) yarım dalga dipol kolu:
    y = 4.5 .. 15.0 mm (üst yarıda), x = start_x'ten dışa doğru.
    Toplam bakır yol boyu ~58 mm / kol (meandır kısalmasıyla 866.5 MHz rezonans!).
    """
    y_hi = 5.5
    y_lo = 15.0
    h = y_lo - y_hi  # 9.5 mm
    pts = [(start_x, y_lo)]
    x = start_x + direction * 4.0
    pts.append((x, y_lo))
    # 2 tam meandır + düz son kol (toplam = 4 + 9.5 + 4.5 + 9.5 + 4.5 + 9.5 + 16.5 = 58.0 mm!)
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
    return segs, length, pts[-1]


def write_kicad_pcb():
    W, H = 86.0, 42.0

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
        (11, "V_STORE"),
        (12, "VDD_MCU"),
        (13, "SUP_OUT"),
        (14, "SW_CTRL"),
        (15, "SW_GATE"),
        (16, "SW_RF"),
        (17, "SOLAR_P"),
        (18, "SBWTDIO"),
        (19, "SBWTCK"),
    ]
    net_id = {name: i for i, name in NETS}

    def n(name):
        return f'(net {net_id[name]} "{name}")'

    left_segs, left_len, left_tip = build_center_fed_arm(41.5, -1)
    right_segs, right_len, right_tip = build_center_fed_arm(44.5, +1)
    print(f"Simetrik merkez-beslemeli 866.5 MHz dipol: sol={left_len:.1f} mm, sag={right_len:.1f} mm (toplam={left_len+right_len:.1f} mm)")

    L = [
        '(kicad_pcb',
        '  (version 20240108)',
        '  (generator "antigravity_wisp_v2")',
        '  (generator_version "2.0")',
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

    # Kart sınırı ve açıklayıcı serigrafi
    L.append(f'  (gr_rect (start 0 0) (end {W} {H}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid()}"))')
    L.append(f'  (gr_line (start 2 17.5) (end 84 17.5) (stroke (width 0.12) (type dash)) (layer "F.SilkS") (uuid "{uid()}"))')
    L.append(f'  (gr_text "866.5MHz ANTEN BOLGESI (ALTTA GND YOK / KEEP-OUT)" (at 43.0 2.3 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 1.0 1.0) (thickness 0.16))))')
    L.append(f'  (gr_text "BARKOD-5G v2 · WISP BACKSCATTER · BTK 865-868MHz" (at 43.0 40.3 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.95 0.95) (thickness 0.15))))')

    # Footprint yardımcıları
    def fp_0603(ref, val, x, y, rot, n1, n2):
        # rot=0: pad1=(x-0.8, y), pad2=(x+0.8, y)
        # rot=90 (CCW): pad1=(x, y+0.8), pad2=(x, y-0.8)  [KiCad y-down: rot=90 turns (-0.8,0) -> (0, 0.8)]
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
        # Pin1=(-0.95, +1.1), Pin2=(+0.95, +1.1), Pin3=(0, -1.1)
        return f'''  (footprint "SOT-23"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -2.35 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 2.35 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_rect (start -1.45 -0.65) (end 1.45 0.65) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (pad "1" smd roundrect (at -0.95 1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p1)} (uuid "{uid()}"))
    (pad "2" smd roundrect (at 0.95 1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p2)} (uuid "{uid()}"))
    (pad "3" smd roundrect (at 0.00 -1.1) (size 0.6 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {n(p3)} (uuid "{uid()}"))
  )'''

    def fp_balun(ref, val, x, y):
        # 6-pin 0805 Johanson 0896BM15A0001 (üst: Bal1=ANT_P, GND, Bal2=ANT_N; alt: Unbal=RF_BAL, GND, GND)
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

    def fp_tssop20(ref, val, x, y, pin_nets):
        pads = []
        for i in range(10):
            py = -2.925 + i * 0.65
            pads.append(f'    (pad "{i+1}" smd roundrect (at -2.9 {py:.3f}) (size 1.3 0.38) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) {n(pin_nets[i])} (uuid "{uid()}"))')
        for i in range(10):
            py = 2.925 - i * 0.65
            pads.append(f'    (pad "{11+i}" smd roundrect (at 2.9 {py:.3f}) (size 1.3 0.38) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) {n(pin_nets[10+i])} (uuid "{uid()}"))')
        return f'''  (footprint "TSSOP-20"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -4.25 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{val}" (at 0 4.25 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.65 0.65) (thickness 0.12))))
    (fp_rect (start -2.0 -3.25) (end 2.0 3.25) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
    (fp_circle (center -1.3 -2.6) (end -1.0 -2.6) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))
''' + "\n".join(pads) + "\n  )"

    def fp_pad(ref, x, y, net_name, sz=1.4):
        return f'''  (footprint "TP_1.4mm"
    (layer "F.Cu") (uuid "{uid()}") (at {x:.2f} {y:.2f} 0)
    (property "Reference" "{ref}" (at 0 -1.45 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.8 0.8) (thickness 0.14))))
    (property "Value" "{net_name}" (at 0 1.45 0) (layer "F.Fab") (uuid "{uid()}") (effects (font (size 0.5 0.5) (thickness 0.1))))
    (pad "1" smd circle (at 0 0) (size {sz} {sz}) (layers "F.Cu" "F.Mask") {n(net_name)} (uuid "{uid()}"))
  )'''

    def seg(x1, y1, x2, y2, w, net_name, layer="F.Cu"):
        L.append(f'  (segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (width {w:.2f}) (layer "{layer}") (net {net_id[net_name]}) (uuid "{uid()}"))')

    def via(x, y, net_name="GND"):
        L.append(f'  (via (at {x:.3f} {y:.3f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {net_id[net_name]}) (uuid "{uid()}"))')

    # ==================================================================
    # 1. ANTEN KOLLARI (y = 5.5..15.0 mm — %100 topraksız alan!)
    # ==================================================================
    for (x1, y1), (x2, y2) in left_segs:
        seg(x1, y1, x2, y2, 1.5, "ANT_P")
    for (x1, y1), (x2, y2) in right_segs:
        seg(x1, y1, x2, y2, 1.5, "ANT_N")

    # ==================================================================
    # 2. T1 BALUN (tam merkez 43.0, 19.6) + J1 U.FL (42.2, 24.5) + R0
    # ==================================================================
    L.append(fp_balun("T1", "0896BM15A0001", 43.0, 19.6))
    # Kısa simetrik diferansiyel giriş (< 3.5 mm!)
    seg(41.5, 15.0, 41.5, 18.75, 0.7, "ANT_P")
    seg(41.5, 18.75, 42.2, 18.75, 0.7, "ANT_P")
    seg(44.5, 15.0, 44.5, 18.75, 0.7, "ANT_N")
    seg(44.5, 18.75, 43.8, 18.75, 0.7, "ANT_N")
    # T1 GND padleri -> B.Cu GND via (T1'in sağ üstünden temiz çıkış)
    seg(43.0, 18.75, 43.0, 20.45, 0.3, "GND")
    seg(43.0, 20.45, 43.8, 20.45, 0.3, "GND")
    via(45.2, 20.45, "GND")
    seg(43.8, 20.45, 45.2, 20.45, 0.3, "GND")

    # J1 U.FL (NanoVNA test portu) @ (42.2, 24.8)
    L.append(fp_ufl("J1", "U.FL_VNA", 42.2, 24.8, "RF_BAL"))
    seg(42.2, 20.45, 42.2, 23.25, 0.45, "RF_BAL")  # T1 Unbal -> U.FL pin1
    via(40.0, 24.8, "GND"); seg(40.7, 24.8, 40.0, 24.8, 0.4, "GND")
    via(44.4, 24.8, "GND"); seg(43.7, 24.8, 44.4, 24.8, 0.4, "GND")

    # ==================================================================
    # 3. SOL BLOK: SOĞUK-BAŞLATMA GÜVENLİ BACKSCATTER MODÜLATÖRÜ (Q2)
    # ==================================================================
    # C_BLK (100pF AC kuplaj) @ (37.0, 22.0): RF_BAL -> SW_RF
    L.append(fp_0603("C_BLK", "100pF", 37.0, 22.0, 0, "SW_RF", "RF_BAL"))
    seg(42.2, 22.0, 37.8, 22.0, 0.45, "RF_BAL")
    # Q2 (RF NMOS / E-pHEMT, SOT-23) @ (32.5, 23.2): pin1=SW_GATE, pin2=GND, pin3=SW_RF
    L.append(fp_sot23("Q2", "BF1212_RF", 32.5, 23.2, "SW_GATE", "GND", "SW_RF"))
    seg(36.2, 22.0, 32.5, 22.0, 0.45, "SW_RF")
    seg(32.5, 22.0, 32.5, 22.1, 0.45, "SW_RF")
    via(33.45, 25.8, "GND"); seg(33.45, 24.3, 33.45, 25.8, 0.3, "GND")
    # R_PD (1M gate pull-down -> soğuk başlatmada Q2 KESİN KAPALI!) @ (28.5, 24.3)
    L.append(fp_0603("R_PD", "1M", 28.5, 24.3, 0, "GND", "SW_GATE"))
    seg(29.3, 24.3, 31.55, 24.3, 0.25, "SW_GATE")
    via(26.8, 24.3, "GND"); seg(27.7, 24.3, 26.8, 24.3, 0.3, "GND")
    # R_G (10k seri gate direnci — RF kaçağını keser) @ (31.55, 28.2)
    L.append(fp_0603("R_G", "10k", 31.55, 28.2, 90, "SW_CTRL", "SW_GATE"))
    seg(31.55, 24.3, 31.55, 27.4, 0.25, "SW_GATE")

    # ==================================================================
    # 4. SAĞ-ÜST BLOK: R0 (0R) + Pi-UYUM (C1-L1-C2) + 4-KADEMELİ DICKSON (D1, D2)
    # ==================================================================
    # R0 (0R VNA izolasyon köprüsü) @ (47.0, 22.0): RF_BAL -> RF_PI1 (T1'in altından temiz geçer!)
    L.append(fp_0603("R0", "0R_VNA", 47.0, 22.0, 0, "RF_BAL", "RF_PI1"))
    seg(42.2, 22.0, 46.2, 22.0, 0.45, "RF_BAL")
    # C1 (Pi şönt 1, 3.3pF) @ (49.8, 24.2)
    L.append(fp_0603("C1", "3.3pF", 49.8, 24.2, 90, "GND", "RF_PI1"))
    seg(47.8, 22.0, 49.8, 22.0, 0.45, "RF_PI1")
    seg(49.8, 22.0, 49.8, 23.4, 0.45, "RF_PI1")
    via(49.8, 26.0, "GND"); seg(49.8, 25.0, 49.8, 26.0, 0.3, "GND")
    # L1 (Pi seri bobin 39nH — ngspice optimize!) @ (52.6, 22.0): RF_PI1 -> RF_IN
    L.append(fp_0603("L1", "39nH", 52.6, 22.0, 0, "RF_PI1", "RF_IN"))
    seg(49.8, 22.0, 51.8, 22.0, 0.45, "RF_PI1")
    # C2 (Pi şönt 2, 0.5pF — ngspice optimize!) @ (55.4, 24.2)
    L.append(fp_0603("C2", "0.5pF", 55.4, 24.2, 90, "GND", "RF_IN"))
    seg(53.4, 22.0, 55.4, 22.0, 0.45, "RF_IN")
    seg(55.4, 22.0, 55.4, 23.4, 0.45, "RF_IN")
    via(55.4, 26.0, "GND"); seg(55.4, 25.0, 55.4, 26.0, 0.3, "GND")

    # 4-Kademeli Dickson Doğrultucu (2x SMS7630-005LF çift seri diyot SOT-23 + C3, C4, C5, C6)
    L.append(fp_0603("C3", "100pF", 58.4, 20.5, 0, "RF_IN", "D_MID1"))
    seg(55.4, 22.0, 55.4, 20.5, 0.4, "RF_IN")
    seg(55.4, 20.5, 57.6, 20.5, 0.4, "RF_IN")
    L.append(fp_sot23("D1", "SMS7630-005", 61.5, 22.4, "GND", "D_MID2", "D_MID1"))
    seg(59.2, 20.5, 61.5, 20.5, 0.35, "D_MID1")
    seg(61.5, 20.5, 61.5, 21.3, 0.35, "D_MID1")
    via(60.55, 25.0, "GND"); seg(60.55, 23.5, 60.55, 25.0, 0.3, "GND")
    L.append(fp_0603("C5", "100pF", 64.5, 24.3, 90, "GND", "D_MID2"))
    seg(62.45, 23.5, 64.5, 23.5, 0.35, "D_MID2")
    via(64.5, 26.2, "GND"); seg(64.5, 25.1, 64.5, 26.2, 0.3, "GND")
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
    via(73.2, 26.2, "GND"); seg(73.2, 25.1, 73.2, 26.2, 0.3, "GND")
    L.append(fp_0603("Z1", "3.3V_ZEN", 76.2, 24.3, 90, "GND", "V_RECT"))
    seg(73.2, 23.5, 76.2, 23.5, 0.35, "V_RECT")
    via(76.2, 26.2, "GND"); seg(76.2, 25.1, 76.2, 26.2, 0.3, "GND")

    # ==================================================================
    # 5. GÜÇ YÖNETİMİ: C_ST (47uF) + U1 (TPS3839) + Q1 (P-MOSFET) + J_SOLAR
    # ==================================================================
    # C_ST (47 uF 0805) @ (72.5, 29.8): pad1=(71.55,29.8)=V_RECT, pad2=(73.45,29.8)=GND
    L.append(fp_0805("C_ST", "47uF_LOWLKG", 72.5, 29.8, 0, "V_RECT", "GND"))
    seg(73.2, 23.5, 71.55, 23.5, 0.35, "V_RECT")
    seg(71.55, 23.5, 71.55, 29.8, 0.35, "V_RECT")
    # C_ST GND via'sı aşağıda (D_SOL'dan bol mesafeli!)
    via(73.45, 32.0, "GND"); seg(73.45, 29.8, 73.45, 32.0, 0.35, "GND")

    # Opsiyonel Indoor Solar hibrit girişi (D_SOL @ 77.2, 29.8 -> SOL_P @ 80.5)
    L.append(fp_pad("SOL_P", 80.5, 29.8, "SOLAR_P", 1.4))
    L.append(fp_pad("SOL_G", 80.5, 33.2, "GND", 1.4))
    via(80.5, 35.2, "GND"); seg(80.5, 33.2, 80.5, 35.2, 0.35, "GND")
    L.append(fp_0603("D_SOL", "BAT54", 77.2, 29.8, 0, "V_RECT", "SOLAR_P"))
    seg(78.0, 29.8, 80.5, 29.8, 0.35, "SOLAR_P")
    seg(76.4, 29.8, 76.4, 27.6, 0.35, "V_RECT")
    seg(76.4, 27.6, 71.55, 27.6, 0.35, "V_RECT")

    # U1 (TPS3839 SOT-23): pin1(63.05,32.1)=GND, pin2(64.95,32.1)=SUP_OUT, pin3(64.0,29.9)=V_RECT
    L.append(fp_sot23("U1", "TPS3839", 64.0, 31.0, "GND", "SUP_OUT", "V_RECT"))
    seg(71.55, 29.8, 64.0, 29.8, 0.35, "V_RECT")
    seg(64.0, 29.8, 64.0, 29.9, 0.35, "V_RECT")
    via(62.2, 32.1, "GND"); seg(63.05, 32.1, 62.2, 32.1, 0.3, "GND")

    # Q1 (Si1013 P-MOSFET): pin1(55.55,32.1)=SUP_OUT, pin2(57.45,32.1)=V_RECT, pin3(56.5,29.9)=VDD_MCU
    L.append(fp_sot23("Q1", "Si1013_PMOS", 56.5, 31.0, "SUP_OUT", "V_RECT", "VDD_MCU"))
    # SUP_OUT alttan temiz dolaşır (y=34.4 -> hiç çapraz yok!)
    seg(64.95, 32.1, 64.95, 34.4, 0.25, "SUP_OUT")
    seg(64.95, 34.4, 55.55, 34.4, 0.25, "SUP_OUT")
    seg(55.55, 34.4, 55.55, 32.1, 0.25, "SUP_OUT")
    # V_RECT -> Q1 Source (57.45, 32.1): üstten sağdan temiz iniş (x=59.2 -> 57.45)
    seg(64.0, 29.8, 59.2, 29.8, 0.35, "V_RECT")
    seg(59.2, 29.8, 59.2, 32.1, 0.35, "V_RECT")
    seg(59.2, 32.1, 57.45, 32.1, 0.35, "V_RECT")

    # ==================================================================
    # 6. MCU: U2 (TI MSP430FR2433 TSSOP-20) + C7 (100nF) + J_SBW + TEST PADLERİ
    # ==================================================================
    mcu_pins = [
        "SBWTDIO", "SBWTCK", "", "VDD_MCU", "GND",
        "", "", "SW_CTRL", "", "",
        "", "", "", "", "",
        "", "", "", "", ""
    ]
    L.append(fp_tssop20("U2", "MSP430FR2433", 45.5, 32.2, mcu_pins))
    # VDD_MCU -> C7 (52.0, 30.8) & U2 pin4 (42.6, 31.225)
    L.append(fp_0603("C7", "100nF", 52.0, 30.8, 90, "GND", "VDD_MCU"))
    seg(56.5, 29.9, 52.0, 29.9, 0.35, "VDD_MCU")
    seg(52.0, 29.9, 52.0, 30.0, 0.35, "VDD_MCU")
    via(52.0, 32.8, "GND"); seg(52.0, 31.6, 52.0, 32.8, 0.3, "GND")
    via(52.0, 28.5, "VDD_MCU"); seg(52.0, 29.9, 52.0, 28.5, 0.35, "VDD_MCU")
    via(40.5, 31.225, "VDD_MCU")
    seg(52.0, 28.5, 40.5, 28.5, 0.35, "VDD_MCU", "B.Cu")
    seg(40.5, 28.5, 40.5, 31.225, 0.35, "VDD_MCU", "B.Cu")
    seg(40.5, 31.225, 42.6, 31.225, 0.3, "VDD_MCU")

    via(40.5, 32.6, "GND"); seg(42.6, 31.875, 40.5, 31.875, 0.3, "GND"); seg(40.5, 31.875, 40.5, 32.6, 0.3, "GND")

    # U2 pin8 SW_CTRL (42.6, 33.825) -> R_G pin1 (31.55, 29.0)
    seg(42.6, 33.825, 31.55, 33.825, 0.25, "SW_CTRL")
    seg(31.55, 33.825, 31.55, 29.0, 0.25, "SW_CTRL")

    # SBW programlama padleri (temiz serigrafi aralıklı)
    L.append(f'  (gr_text "J_SBW" (at 16.2 25.4 0) (layer "F.SilkS") (uuid "{uid()}") (effects (font (size 0.85 0.85) (thickness 0.14))))')
    L.append(fp_pad("DIO", 19.0, 29.3, "SBWTDIO", 1.3))
    L.append(fp_pad("TCK", 19.0, 33.2, "SBWTCK", 1.3))
    L.append(fp_pad("VCC", 13.5, 29.3, "VDD_MCU", 1.3))
    L.append(fp_pad("GND", 13.5, 33.2, "GND", 1.3))
    via(13.5, 35.2, "GND"); seg(13.5, 33.2, 13.5, 35.2, 0.3, "GND")
    via(21.5, 29.3, "SBWTDIO"); seg(19.0, 29.3, 21.5, 29.3, 0.25, "SBWTDIO")
    via(39.0, 29.275, "SBWTDIO"); seg(21.5, 29.3, 39.0, 29.275, 0.25, "SBWTDIO", "B.Cu")
    seg(39.0, 29.275, 42.6, 29.275, 0.25, "SBWTDIO")
    via(21.5, 33.2, "SBWTCK"); seg(19.0, 33.2, 21.5, 33.2, 0.25, "SBWTCK")
    via(39.0, 30.2, "SBWTCK"); seg(21.5, 33.2, 39.0, 30.2, 0.25, "SBWTCK", "B.Cu")
    seg(39.0, 30.2, 42.6, 29.925, 0.25, "SBWTCK")
    via(13.5, 27.2, "VDD_MCU"); seg(13.5, 29.3, 13.5, 27.2, 0.25, "VDD_MCU")
    seg(13.5, 27.2, 40.5, 27.2, 0.25, "VDD_MCU", "B.Cu")
    seg(40.5, 27.2, 40.5, 28.5, 0.25, "VDD_MCU", "B.Cu")

    # 4 Osiloskop Test Padi (alt kenar — sıfır kesişim!)
    L.append(fp_pad("TP_VRECT", 69.0, 36.8, "V_RECT", 1.4))
    seg(71.55, 29.8, 71.55, 36.8, 0.3, "V_RECT")
    seg(71.55, 36.8, 69.0, 36.8, 0.3, "V_RECT")
    L.append(fp_pad("TP_VDD", 53.5, 36.8, "VDD_MCU", 1.4))
    seg(53.5, 29.9, 53.5, 36.8, 0.3, "VDD_MCU")
    L.append(fp_pad("TP_SW", 31.55, 36.8, "SW_CTRL", 1.4))
    seg(31.55, 33.825, 31.55, 36.8, 0.25, "SW_CTRL")
    L.append(fp_pad("TP_GND", 24.5, 36.8, "GND", 1.4))
    via(24.5, 34.8, "GND"); seg(24.5, 36.8, 24.5, 34.8, 0.3, "GND")

    # ==================================================================
    # 7. LOKAL B.Cu GND DÜZLEMİ (YALNIZCA y = 18.2..39.5 mm — ANTEN ALTI %100 BOŞ!)
    # ==================================================================
    # RF via dikişleri (via stitching)
    for vx in [20.0, 26.0, 35.0, 47.0, 58.0, 68.0, 78.0]:
        via(vx, 19.2, "GND")
    for vx in [12.0, 28.0, 48.0, 65.0, 81.0]:
        via(vx, 38.2, "GND")

    L.append(f'''  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.2))
    (min_thickness 0.2)
    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.35))
    (polygon (pts
      (xy 10.0 18.2) (xy 82.0 18.2) (xy 82.0 39.2) (xy 10.0 39.2)
    ))
  )''')

    # Anten Keep-Out kural bölgesi (y = 0.5..17.5 mm)
    L.append(f'''  (zone (net 0) (net_name "") (layers "B.Cu") (uuid "{uid()}")
    (hatch edge 0.5)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (polygon (pts
      (xy 0.5 0.5) (xy 85.5 0.5) (xy 85.5 17.5) (xy 0.5 17.5)
    ))
  )''')

    L.append(')')
    pcb_path = os.path.join(OUT_DIR, "pasif_etiket_v2.kicad_pcb")
    with open(pcb_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"KiCad PCB yazildi: {pcb_path} ({W}x{H} mm)")


# ==============================================================================
# 3) .kicad_sch (Temiz, KiCad 8/9/10 uyumlu blok-bağlantılı şema belgesi)
# ==============================================================================
def write_kicad_sch():
    sch = f'''(kicad_sch
  (version 20231120)
  (generator "antigravity_wisp_v2")
  (generator_version "2.0")
  (uuid "{uid()}")
  (paper "A4")
  (title_block
    (title "866.5 MHz Pilsiz RF Enerji Hasatli Backscatter Etiket (WISP 5.1 v2)")
    (date "2026-12-03")
    (rev "2.0")
    (company "Barkod-5G / Pasif IoT")
    (comment 1 "BTK 865-868 MHz ETSI Muafiyetli Bant")
    (comment 2 "T1 Balun + J1 U.FL NanoVNA + Pi-Match + 4-Kademe SMS7630 + TPS3839/Q1 + MSP430FR2433 + Q2 RF NMOS")
  )
  (lib_symbols)
  (text "1) ANTEN & BALUN\\nANT_P / ANT_N (58 mm/kol meandir dipol)\\n-> T1 Johanson 0896BM15A0001 (1:1 Balun)\\n-> RF_BAL (50 Ohm tek-uclu)\\n-> J1 U.FL (NanoVNA S11 test portu)" (exclude_from_sim no) (at 25 35 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "2) BACKSCATTER MODULATORU (Soguk-Baslatma Guvenli)\\nRF_BAL -> C_BLK (100 pF) -> Q2 (BF1212 RF NMOS Drain)\\nQ2 Source -> GND\\nQ2 Gate <- R_G (10k) <- U2 P1.2 (SW_CTRL)\\nQ2 Gate -> R_PD (1M) -> GND (VDD=0V iken KESIN KAPALI!)" (exclude_from_sim no) (at 25 82 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "3) PI-UYUM & 4-KADEMELI DICKSON DOGRULTUCU\\nRF_BAL -> R0 (0R) -> C1 (3.3pF->GND) -> L1 (39nH) -> C2 (0.5pF->GND) -> RF_IN\\nRF_IN -> C3 (100pF) -> D1 (SMS7630-005LF) -> D_MID2 (C5 100pF->GND)\\nRF_IN -> C4 (100pF) -> D2 (SMS7630-005LF) -> V_RECT (C6 100pF + Z1 3.3V->GND)" (exclude_from_sim no) (at 130 35 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
  (text "4) ENERJI DEPOSU, SOGUK BASLATMA & MCU\\nV_RECT (+ opsiyonel J_SOLAR -> D_SOL BAT54) -> C_ST (47 uF -> GND)\\nV_RECT -> U1 (TPS3839G25) -> SUP_OUT -> Q1 (Si1013 P-MOSFET Gate)\\nV_RECT -> Q1 Source | Q1 Drain -> VDD_MCU (2.2V acilir, 1.8V kesilir)\\nVDD_MCU -> U2 (TI MSP430FR2433 TSSOP-20) + C7 (100 nF) + J_SBW" (exclude_from_sim no) (at 130 82 0) (effects (font (size 2.0 2.0)) (justify left top)) (uuid "{uid()}"))
)
'''
    with open(os.path.join(OUT_DIR, "pasif_etiket_v2.kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sch)


if __name__ == "__main__":
    write_kicad_pro()
    write_kicad_sch()
    write_kicad_pcb()
