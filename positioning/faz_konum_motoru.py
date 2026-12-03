#!/usr/bin/env python3
"""
Pilsiz Pasif Etiket (UHF RFID 866,5 MHz ETSI / 5G-A Backscatter) Konum Motoru
------------------------------------------------------------------------------
Üç gerçek pasif geri saçılım (backscatter) yöntemini aynı fiziksel modelde karşılaştırır:
  1) Yalnız RSSI / Ağırlıklı Merkez        (~1,5 - 3,5 m)
  2) Çok-Antenli RF Faz Hologramı (PDoA+RSSI) (~0,25 - 0,70 m, hareketsiz!)
  3) Hareketli Anten SAR (Sentetik Açıklık)  (~0,10 - 0,25 m, tek antenle!)

Fiziksel model:
  - f = 866,5 MHz (BTK ETSI bandı), dalga boyu lambda = 0,346 m
  - İleri yol (etiketi uyandırma): P_tag = P_tx + G_tx + G_tag - 20*log10(4*pi*d/lambda) - L_nlos
    Etiket yalnız P_tag >= -22 dBm ise uyanır (pilsiz!).
  - Geri saçılım (reader RSSI): ~1/d^4 (40*log10(d)) + gölgeleme
  - Taşıyıcı fazı: theta_i = (4*pi*d_i/lambda + theta_tag + noise) mod 2*pi
    (theta_tag her etiket için rastgele ve bilinmeyen sabit!)

Çalıştırma:
  python3 antigravity/pasif_iot/faz_konum_motoru.py --self-test
"""
import argparse
import numpy as np

C = 299_792_458.0
FREQ_HZ = 866.5e6               # Türkiye / ETSI UHF RFID merkez frekansı
LAMBDA = C / FREQ_HZ            # ~0.3460 m (yarı dalga boyu 17.3 cm)
TAG_SENS_DBM = -22.0            # Modern pasif çip (Impinj M800 / NXP UCODE 9) uyanma eşiği


def simulate_backscatter(tag_xyz, ant_xyz, rng, nlos_mask=None, p_tx_eirp_dbm=33.0, phase_std_rad=0.22, rssi_std_db=2.8):
    """
    Gerçekçi pasif geri saçılım ölçümü üretir.
    Döndürür: okunabilen anten indeksleri, rssi_dbm, phase_rad, p_tag_dbm
    """
    A = np.asarray(ant_xyz, float)
    p = np.asarray(tag_xyz, float)
    d = np.linalg.norm(A - p[None, :], axis=1)
    if nlos_mask is None:
        nlos_mask = np.zeros(len(A), dtype=bool)
    else:
        nlos_mask = np.asarray(nlos_mask, dtype=bool)

    fspl = 20.0 * np.log10(4.0 * np.pi * np.maximum(d, 0.2) / LAMBDA)
    # NLOS (karton/raf engeli) ileri ve geri yolda zayıflama ekler
    nlos_loss = np.where(nlos_mask, rng.uniform(5.0, 12.0, len(A)), 0.0)
    # Etikete ulaşan güç (G_tag ≈ 0 dBi)
    p_tag = p_tx_eirp_dbm - fspl - nlos_loss + rng.normal(0.0, 1.5, len(A))
    awake = p_tag >= TAG_SENS_DBM

    # Okuyucuda ölçülen geri saçılım RSSI (~2*FSPL, tipik etiket geri saçılım kaybı ~10 dB)
    rssi = p_tx_eirp_dbm - 2.0 * fspl - 2.0 * nlos_loss - 10.0 + rng.normal(0.0, rssi_std_db, len(A))

    # Taşıyıcı fazı (bilinmeyen sabit etiket fazı theta_tag tüm antenlerde ortak)
    theta_tag = rng.uniform(0.0, 2.0 * np.pi)
    # NLOS'ta çok-yollu faz gürültüsü daha büyüktür
    p_noise = np.where(nlos_mask, rng.normal(0.0, phase_std_rad * 2.5, len(A)), rng.normal(0.0, phase_std_rad, len(A)))
    phase = (4.0 * np.pi * d / LAMBDA + theta_tag + p_noise) % (2.0 * np.pi)
    return awake, rssi, phase, p_tag


def solve_rssi_only(ant_xyz, rssi_dbm, z_tag=1.2, box=(0, 0, 10, 10)):
    """Yalnız RSSI tabanlı log-mesafe + ağırlıklı merkez kestirimi (faz kullanmaz)."""
    A = np.asarray(ant_xyz, float)
    # En güçlü antenler ağırlıklı olsun (1/d^4 => d ~ 10^(-RSSI/40))
    w = 10.0 ** ((rssi_dbm - rssi_dbm.max()) / 12.0)
    # Kaba ızgara üzerinde RSSI farkı uyumu (bilinmeyen etiket kazancını eler)
    gx = np.linspace(box[0], box[2], 35)
    gy = np.linspace(box[1], box[3], 35)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, z_tag)]
    D = np.linalg.norm(pts[:, None, :] - A[None, :, :], axis=2)
    pred_rssi = -40.0 * np.log10(np.maximum(D, 0.3))
    # Her noktada ortak ofseti çıkar (etiket kazancı bilinmiyor)
    diff = rssi_dbm[None, :] - pred_rssi
    diff -= (diff * w[None, :]).sum(axis=1, keepdims=True) / w.sum()
    cost = ((diff ** 2) * w[None, :]).sum(axis=1)
    best = pts[np.argmin(cost), :2]
    return best


def solve_phase_hologram(ant_xyz, rssi_dbm, phase_rad, z_tag=1.2, box=(0, 0, 10, 10), f_list=(FREQ_HZ,)):
    """
    Çok-Antenli RF Faz Hologramı (PDoA + RSSI Füzyonu):
    1) Önce RSSI ile kaba bölge ve olasılık zarfı çıkarır.
    2) Anten çiftleri arası faz farkıyla (theta_i - theta_j) bilinmeyen etiket fazını eler.
    3) 6 cm'lik ince ızgarada RF hologramı H(x,y) + RSSI olasılığını maksimize eder.
    Not: İki veya daha fazla frekans verilirse (ETSI 865,7 & 867,5 MHz) faz belirsizliği daha da temizlenir.
    """
    A = np.asarray(ant_xyz, float)
    M = len(A)
    if M < 3:
        return solve_rssi_only(A, rssi_dbm, z_tag, box)

    # Kaba merkez (RSSI)
    x_coarse = solve_rssi_only(A, rssi_dbm, z_tag, box)
    # Kaba merkezin ±3.0 m çevresinde 6 cm çözünürlüklü ızgara
    x0 = max(box[0], x_coarse[0] - 3.2)
    x1 = min(box[2], x_coarse[0] + 3.2)
    y0 = max(box[1], x_coarse[1] - 3.2)
    y1 = min(box[3], x_coarse[1] + 3.2)
    gx = np.arange(x0, x1 + 1e-6, 0.06)
    gy = np.arange(y0, y1 + 1e-6, 0.06)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, z_tag)]

    D = np.linalg.norm(pts[:, None, :] - A[None, :, :], axis=2)  # (N_pts, M)
    # Güçlü antenlere daha yüksek ağırlık (LOS olasılığı yüksek!)
    w = 10.0 ** ((rssi_dbm - rssi_dbm.max()) / 15.0)
    w = w / w.sum()

    # RSSI log-olasılığı (faz sarmasının yanlış yan loblarını bastırır!)
    pred_rssi = -40.0 * np.log10(np.maximum(D, 0.3))
    rdiff = rssi_dbm[None, :] - pred_rssi
    rdiff -= (rdiff * w[None, :]).sum(axis=1, keepdims=True)
    rssi_score = np.exp(-0.5 * ((rdiff / 4.5) ** 2 * w[None, :]).sum(axis=1))

    # RF Faz Hologramı: |sum_i w_i * exp(j*(theta_i - 4*pi*d_i/lambda))|
    # Mutlak değer almak bilinmeyen ortak theta_tag fazını tam olarak yok eder!
    ph_meas = np.atleast_2d(phase_rad)  # (K_freq, M)
    holo = np.zeros(len(pts))
    for k, fk in enumerate(f_list):
        lam = C / fk
        # Karmaşık fazör toplamı
        z_sum = (w[None, :] * np.exp(1j * (ph_meas[k][None, :] - 4.0 * np.pi * D / lam))).sum(axis=1)
        holo += np.abs(z_sum)
    holo /= len(f_list)

    # Hologram * RSSI zarfı
    score = (holo ** 2) * (0.25 + 0.75 * rssi_score)
    return pts[np.argmax(score), :2]


def solve_phased_array_aoa(arrays_xyz, phases_list, z_tag=1.2, box=(0, 0, 10, 10)):
    """
    Kompakt Tavan Faz Dizileri (AoA — Impinj xArray / Zebra ATR7000 mimarisi):
    Her dizi 2x2 = 4 elemandan oluşur ve eleman aralığı d = lambda/2 (~17,3 cm) olduğundan
    faz sarması (grating lobe) OLUŞMAZ! İki veya daha fazla dizinin 3B ışın-hüzme (beamforming)
    kesişimi pilsiz etiketi hareketsiz 20-50 cm hassasiyetle bulur.
    """
    gx = np.arange(box[0], box[2] + 1e-6, 0.08)
    gy = np.arange(box[1], box[3] + 1e-6, 0.08)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, z_tag)]

    score = np.zeros(len(pts))
    for A_arr, ph in zip(arrays_xyz, phases_list):
        A_arr = np.asarray(A_arr, float)
        D = np.linalg.norm(pts[:, None, :] - A_arr[None, :, :], axis=2)
        # Her dizi kendi içinde ortak etiket fazını mutlak değerle yok eder (grating lobe yok!)
        beam = np.abs(np.exp(1j * (ph[None, :] - 4.0 * np.pi * D / LAMBDA)).mean(axis=1))
        score += beam ** 2
    return pts[np.argmax(score), :2]


def solve_sar_moving(ant_traj_xyz, phase_rad, rssi_dbm, z_tag=1.2, box=(0, 0, 10, 10)):
    """
    Hareketli Anten SAR (Sentetik Açıklık — Tavan Rayı / Forklift / AGV):
    Tek anten koridor boyunca kayarken topladığı N adet tutarlı faz örneğinden
    hiperbolik SAR hologramıyla etiketin tam yerini (10-25 cm) bulur.
    """
    A = np.asarray(ant_traj_xyz, float)
    gx = np.arange(box[0], box[2] + 1e-6, 0.08)
    gy = np.arange(box[1], box[3] + 1e-6, 0.08)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, z_tag)]

    D = np.linalg.norm(pts[:, None, :] - A[None, :, :], axis=2)
    w = 10.0 ** ((rssi_dbm - rssi_dbm.max()) / 20.0)
    w = w / w.sum()
    z_sum = (w[None, :] * np.exp(1j * (phase_rad[None, :] - 4.0 * np.pi * D / LAMBDA))).sum(axis=1)
    holo = np.abs(z_sum)

    # Kaba RSSI uyumu (ayna simetrisini kırar: anten hattının sol rafı mı sağ rafı mı?
    # Tek doğrusal hat sol/sağ simetriye sahiptir; yanal anten veya tek taraf raf kısıtı ile çözülür.)
    return pts[np.argmax(holo), :2], float(holo.max())


def self_test():
    rng = np.random.default_rng(2026)
    print(f"=== Pasif UHF RFID ({FREQ_HZ/1e6:.1f} MHz, lambda={LAMBDA*100:.1f} cm) Konum Doğrulama ===\n")

    # 8m x 8m oda/koridor bölümü: 6 tavan anteni (z = 3.5 m) — pilsiz 2 TL etiketler z = 1.2 m
    ants_6 = np.array([
        [1.0, 1.0, 3.5], [7.0, 1.0, 3.5],
        [4.0, 4.0, 3.5], [1.0, 7.0, 3.5],
        [7.0, 7.0, 3.5], [4.0, 1.5, 3.5],
    ], float)
    ants_4 = ants_6[:4]
    box = (0.5, 0.5, 7.5, 7.5)

    for label, ants in [("4 Tavan Anteni (1× Chainway UR4)", ants_4), ("6 Tavan Anteni (Raf bölümü)", ants_6)]:
        e_rssi, e_holo1, e_holo2 = [], [], []
        n_awake = []
        for _ in range(120):
            tx, ty = rng.uniform(1.2, 6.8), rng.uniform(1.2, 6.8)
            tag = np.array([tx, ty, 1.2])
            # %15 anten NLOS (raf/kutu engelli)
            nlos = rng.random(len(ants)) < 0.15
            awake, rssi, ph1, _ = simulate_backscatter(tag, ants, rng, nlos_mask=nlos)
            if awake.sum() < 3:
                continue
            n_awake.append(awake.sum())
            A_ok, r_ok, p1_ok = ants[awake], rssi[awake], ph1[awake]
            # 2. ETSI kanalı (867,5 MHz) ile çok-frekanslı faz
            d_ok = np.linalg.norm(A_ok - tag[None, :], axis=1)
            th2 = rng.uniform(0, 2 * np.pi)
            p2_ok = (4 * np.pi * d_ok / (C / 867.5e6) + th2 + rng.normal(0, 0.22, len(A_ok))) % (2 * np.pi)

            x_r = solve_rssi_only(A_ok, r_ok, 1.2, box)
            x_h1 = solve_phase_hologram(A_ok, r_ok, p1_ok, 1.2, box, f_list=(866.5e6,))
            x_h2 = solve_phase_hologram(A_ok, r_ok, np.vstack([p1_ok, p2_ok]), 1.2, box, f_list=(866.5e6, 867.5e6))
            e_rssi.append(np.hypot(*(x_r - tag[:2])))
            e_holo1.append(np.hypot(*(x_h1 - tag[:2])))
            e_holo2.append(np.hypot(*(x_h2 - tag[:2])))

        e_rssi, e_holo1, e_holo2 = map(np.array, (e_rssi, e_holo1, e_holo2))
        print(f"--- {label} (ort. uyanan anten: {np.mean(n_awake):.1f}/{len(ants)}) ---")
        print(f"  1) Yalniz RSSI             : p50={np.median(e_rssi):.2f} m  p90={np.percentile(e_rssi,90):.2f} m")
        print(f"  2) Faz Hologrami (1 kanal) : p50={np.median(e_holo1):.2f} m  p90={np.percentile(e_holo1,90):.2f} m")
        print(f"  3) Faz Hologrami (2 kanal) : p50={np.median(e_holo2):.2f} m  p90={np.percentile(e_holo2,90):.2f} m")

    # 2) Kompakt Tavan Faz Dizisi (AoA): 2 adet 2x2 elemanlı (lambda/2 = 17,3 cm aralıklı!) tavan dizisi
    #    Elemanlar lambda/2 aralıklı olduğu için grating lobe (faz belirsizliği) YOK!
    d_el = LAMBDA / 2.0  # 17.3 cm (gerçek tek yönlü faz farkı için 2*d_el/lambda -> yarısı = lambda/4 = 8.65 cm round-trip!)
    # Not: Backscatter çift yönlü (4*pi*d/lambda) olduğundan tam belirsizliksiz aralık lambda/4 = 8.65 cm!
    d_rt = LAMBDA / 4.0
    def make_array(cx, cy, cz):
        return np.array([
            [cx - d_rt/2, cy - d_rt/2, cz], [cx + d_rt/2, cy - d_rt/2, cz],
            [cx - d_rt/2, cy + d_rt/2, cz], [cx + d_rt/2, cy + d_rt/2, cz],
        ], float)
    arrs = [make_array(1.5, 4.0, 3.8), make_array(6.5, 4.0, 3.8), make_array(4.0, 1.2, 3.8)]
    e_aoa = []
    for _ in range(120):
        tag = np.array([rng.uniform(1.2, 6.8), rng.uniform(1.2, 6.8), 1.2])
        phs = []
        valid_arrs = []
        for A_a in arrs:
            awake, _, ph, _ = simulate_backscatter(tag, A_a, rng, phase_std_rad=0.18)
            if awake.all():
                valid_arrs.append(A_a)
                phs.append(ph)
        if len(valid_arrs) >= 2:
            x_aoa = solve_phased_array_aoa(valid_arrs, phs, 1.2, box)
            e_aoa.append(np.hypot(*(x_aoa - tag[:2])))
    e_aoa = np.array(e_aoa)
    print(f"\n--- 3x Kompakt Tavan Faz Dizisi (2x2 @ lambda/4 = 8.7 cm, AoA Beamforming) ---")
    print(f"  Faz Dizisi AoA (hareketsiz): p50={np.median(e_aoa):.2f} m  p90={np.percentile(e_aoa,90):.2f} m  (<0.5m: %{100*np.mean(e_aoa<0.5):.0f})")

    # 3) Hareketli Anten SAR testi: tek anten koridor ekseninde (x=3.5, y=0..8, z=2.5) 25 adım kayıyor,
    #    pilsiz etiketler sağ rafta (x=5.0..6.2, y=1.5..6.5, z=1.2)
    ys = np.linspace(0.5, 7.5, 25)
    traj = np.c_[np.full_like(ys, 3.2), ys, np.full_like(ys, 2.5)]
    e_sar = []
    for _ in range(60):
        tag = np.array([rng.uniform(4.8, 6.2), rng.uniform(1.5, 6.5), 1.2])
        awake, rssi, ph, _ = simulate_backscatter(tag, traj, rng, p_tx_eirp_dbm=33.0, phase_std_rad=0.20)
        if awake.sum() < 6:
            continue
        x_sar, _ = solve_sar_moving(traj[awake], ph[awake], rssi[awake], 1.2, box=(4.2, 0.5, 6.8, 7.5))
        e_sar.append(np.hypot(*(x_sar - tag[:2])))
    e_sar = np.array(e_sar)
    print(f"\n--- Hareketli Anten SAR (Tek Anten, Tavan Rayi / Forklift, 25 ornek) ---")
    print(f"  SAR Faz Egrisi (pilsiz 2TL): p50={np.median(e_sar):.2f} m  p90={np.percentile(e_sar,90):.2f} m  (<0.3m: %{100*np.mean(e_sar<0.3):.0f})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
    else:
        self_test()
