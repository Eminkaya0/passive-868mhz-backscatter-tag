#!/usr/bin/env python3
"""
KiCad 10 (ngspice-45.2) SPICE Simülasyon Çalıştırıcı ve Grafik Üretici
----------------------------------------------------------------------
KiCad 10'dan dışa aktarılan `pasif_etiket_v2_sim.cir` dosyasını doğrudan
KiCad'in kendi `libngspice.so.0` motorunda koşturur ve 3 panelli analiz
grafiği (`spice_sonuclari.png`) ile sayısal rapor üretir.
"""
import ctypes
import math
import os
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LIB_PATH = os.environ.get("NGSPICE_LIB", "libngspice.so.0")
PROJ = "antigravity/pasif_pcb_v2"
CIR_PATH = os.path.join(PROJ, "pasif_etiket_v2_sim.cir")
PNG_PATH = os.path.join(PROJ, "spice_sonuclari.png")

lib = ctypes.CDLL(LIB_PATH)


class VecInfo(ctypes.Structure):
    _fields_ = [
        ("v_name", ctypes.c_char_p),
        ("v_type", ctypes.c_int),
        ("v_flags", ctypes.c_short),
        ("v_realdata", ctypes.POINTER(ctypes.c_double)),
        ("v_compdata", ctypes.c_void_p),
        ("v_length", ctypes.c_int),
    ]


lib.ngGet_Vec_Info.restype = ctypes.POINTER(VecInfo)
lib.ngGet_Vec_Info.argtypes = [ctypes.c_char_p]
lib.ngSpice_Circ.argtypes = [ctypes.POINTER(ctypes.c_char_p)]

SENDCHAR = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
SENDSTAT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
CONTROLLEDEXIT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)


@SENDCHAR
def cb_char(s, id_, ud):
    return 0


@SENDSTAT
def cb_stat(s, id_, ud):
    return 0


@CONTROLLEDEXIT
def cb_exit(status, imm, q, id_, ud):
    return 0


lib.ngSpice_Init(cb_char, cb_stat, cb_exit, None, None, None, None)


def run_cir(cir_text):
    lib.ngSpice_Command(b"destroy all")
    lib.ngSpice_Command(b"remcirc")
    lines = cir_text.splitlines()
    arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
    lib.ngSpice_Circ(arr)
    lib.ngSpice_Command(b"run")


def get_vec(name):
    vi = lib.ngGet_Vec_Info(name.encode())
    if not vi or vi.contents.v_length == 0:
        return None
    return np.ctypeslib.as_array(vi.contents.v_realdata, shape=(vi.contents.v_length,)).copy()


def with_params(base_cir, P_dBm, tstop_us=8.0, td_us=4.0, rload="100k", step_ns=0.1):
    P_W = 10 ** ((P_dBm - 30) / 10)
    V_oc = math.sqrt(8 * 50.0 * P_W)
    s = re.sub(
        r"V1 /RF_SRC 0 .*",
        f"V1 /RF_SRC 0 DC 0 SIN( 0 {V_oc:.6f} 866.5Meg 0 0 0 ) AC 1",
        base_cir,
    )
    s = re.sub(
        r"V2 /SW_CTRL 0 .*",
        f"V2 /SW_CTRL 0 PULSE( 0 2.5 {td_us}u 5n 5n 495n 1u )",
        s,
    )
    s = re.sub(r"R_LOAD /V_RECT 0 .*", f"R_LOAD /V_RECT 0 {rload}", s)
    s = re.sub(r"\.tran .*", f".tran {step_ns}n {tstop_us}u 0 {step_ns}n", s)
    return s


def main():
    base_cir = open(CIR_PATH, "r", encoding="utf-8").read()

    # 1) Power sweep (no backscatter during 0..16 us -> pure RF-to-DC charge curves!)
    powers = [
        (-13, "~7.3 m", "#94a3b8"),
        (-10, "~5.2 m", "#f59e0b"),
        (-7,  "~3.7 m", "#38bdf8"),
        (-5,  "~2.9 m", "#34d399"),
        (0,   "~1.6 m", "#a78bfa"),
    ]
    curves = {}
    print("=== 1) RF -> DC ENERJI HASADI (KiCad ngspice-45.2, R_LOAD=100k, C1=3.3pF/L1=39nH/C2=0.5pF) ===")
    for P_dBm, dist, col in powers:
        run_cir(with_params(base_cir, P_dBm, tstop_us=16.0, td_us=99.0, rload="100k", step_ns=0.15))
        t = get_vec("time") * 1e6
        v = get_vec("/v_rect")
        curves[P_dBm] = (t, v, dist, col)
        # Also check open-circuit (cold-start before Q1 opens: R_LOAD = 1M)
        run_cir(with_params(base_cir, P_dBm, tstop_us=20.0, td_us=99.0, rload="1Meg", step_ns=0.15))
        v_open = get_vec("/v_rect")[-1]
        P_uW = 10 ** (P_dBm / 10) * 1000
        P_dc = (v[-1] ** 2 / 100e3) * 1e6
        # Real 47 uF charge time estimate to 2.2 V (scaling from 253 pF total output C)
        idx22 = np.where(v >= 2.2)[0]
        if len(idx22) > 0:
            t_sim_22 = t[idx22[0]]
            t_real_ms = t_sim_22 * (47e-6 / 253e-12) * 1e-3
            t_str = f"~{t_real_ms:.0f} ms"
        else:
            t_str = "2.2V altinda (100k yukte)"
        print(f"  P={P_dBm:+3d} dBm ({dist:6s}, {P_uW:6.1f} uW) -> V_open(1M)={v_open:.2f} V | V(100k)={v[-1]:.2f} V ({P_dc:5.1f} uW, eff={P_dc/P_uW*100:4.1f}%) | 47uF->2.2V: {t_str}")

    # 2) Backscatter modulation & FFT at P = 0 dBm (exact KiCad schematic default!)
    # Run 0..24 us: 0..4 us harvest, 4..24 us 1 MHz backscatter (20 full 1 MHz cycles -> 50 kHz FFT resolution!)
    run_cir(with_params(base_cir, 0, tstop_us=24.0, td_us=4.0, rload="100k", step_ns=0.08))
    t_bs = get_vec("time")
    v_rf = get_vec("/rf_bal")
    v_src = get_vec("/rf_src")
    v_sw = get_vec("/sw_ctrl")
    v_dc = get_vec("/v_rect")

    # Reflected wave back to antenna: V_ref = V_bal - 0.5 * V_src (exact 50 Ohm directional coupler formula!)
    v_ref = v_rf - 0.5 * v_src

    m_on = (t_bs >= 4.08e-6) & (t_bs <= 4.45e-6)
    m_off = (t_bs >= 4.58e-6) & (t_bs <= 4.95e-6)
    vpp_on = v_rf[m_on].max() - v_rf[m_on].min()
    vpp_off = v_rf[m_off].max() - v_rf[m_off].min()
    ref_on = (v_ref[m_on].max() - v_ref[m_on].min()) / 2
    ref_off = (v_ref[m_off].max() - v_ref[m_off].min()) / 2
    print("\n=== 2) 1 MHz BACKSCATTER MODULASYONU (P = 0 dBm, 866.5 MHz) ===")
    print(f"  V_RECT (harvest @ 3.9 us) = {v_dc[np.argmin(np.abs(t_bs-3.9e-6))]:.3f} V | (during 1MHz BS @ 24 us) = {v_dc[-1]:.3f} V")
    print(f"  RF_BAL genlik (Vpp): Q2_OFF = {vpp_off*1e3:.1f} mV | Q2_ON = {vpp_on*1e3:.1f} mV (degisim: {(vpp_off-vpp_on)/vpp_off*100:.1f}%)")
    print(f"  Yansiyan dalga V_ref (Vpk): Q2_OFF = {ref_off*1e3:.1f} mV | Q2_ON = {ref_on*1e3:.1f} mV")

    # Resample uniform grid over 4..24 us (20 us window, fs = 10 GHz -> 200,000 samples) for exact FFT
    t0, t1 = 4.0e-6, 24.0e-6
    fs = 10e9
    N = int((t1 - t0) * fs)
    tu = np.linspace(t0, t1, N, endpoint=False)
    vref_u = np.interp(tu, t_bs, v_ref)
    win = np.hanning(N)
    spec = np.fft.rfft(vref_u * win)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs) / 1e6  # MHz
    # Power into 50 Ohm in dBm (Hanning coherent gain = 0.5)
    v_pk_spec = (2.0 * np.abs(spec) / (N * 0.5))
    p_dbm = 10 * np.log10((v_pk_spec ** 2 / (2 * 50.0)) * 1000.0 + 1e-18)

    def peak_near(f_mhz):
        m = (freqs >= f_mhz - 0.15) & (freqs <= f_mhz + 0.15)
        return freqs[m][np.argmax(p_dbm[m])], p_dbm[m].max()

    fc, pc = peak_near(866.5)
    fl, pl = peak_near(865.5)
    fu, pu = peak_near(867.5)
    print(f"  FFT Spektrum -> Tasiyici ({fc:.2f} MHz): {pc:+.1f} dBm | Alt Yan Bant ({fl:.2f} MHz): {pl:+.1f} dBm | Ust Yan Bant ({fu:.2f} MHz): {pu:+.1f} dBm")

    # 3) Plot 3-panel high-res engineering chart
    plt.rcParams.update({
        "figure.facecolor": "#0b1120",
        "axes.facecolor": "#111827",
        "axes.edgecolor": "#334155",
        "axes.labelcolor": "#e2e8f0",
        "text.color": "#e2e8f0",
        "xtick.color": "#94a3b8",
        "ytick.color": "#94a3b8",
        "grid.color": "#1e293b",
        "grid.linestyle": "--",
        "font.size": 10,
    })

    fig = plt.figure(figsize=(14, 8.6), dpi=160)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.32, wspace=0.22)

    # Panel 1 (Top full width): RF -> DC Harvesting Curves
    ax1 = fig.add_subplot(gs[0, :])
    for P_dBm, dist, col in powers:
        t, v, _, _ = curves[P_dBm]
        ax1.plot(t, v, color=col, lw=2.2, label=f"{P_dBm:+d} dBm ({dist}, {10**(P_dBm/10)*1000:.0f} µW) → {v[-1]:.2f} V")
    ax1.axhline(2.2, color="#f43f5e", ls=":", lw=1.6, label="2.2 V Soğuk Başlatma Eşiği (U1 → Q1 → MSP430 Uyanış)")
    ax1.axhline(3.3, color="#22d3ee", ls="--", lw=1.2, alpha=0.8, label="3.3 V Zener Koruma Sınırı (Z1)")
    ax1.set_title("1) 866,5 MHz RF → DC Enerji Hasadı (KiCad 10 / ngspice-45.2 · Skyworks SMS7630 · C1=3,3pF, L1=39nH, C2=0,5pF)", fontsize=12, fontweight="bold", pad=10)
    ax1.set_xlabel("Simülasyon Zamanı (µs)  [C_SIM = 220 pF hızlı simülasyon; gerçek PCB 47 µF ≈ 10–40 ms]")
    ax1.set_ylabel("Doğrultucu Çıkışı V_RECT (V)")
    ax1.set_xlim(0, 16)
    ax1.set_ylim(0, 3.65)
    ax1.grid(True, alpha=0.7)
    ax1.legend(loc="lower right", ncol=2, frameon=True, facecolor="#0f172a", edgecolor="#334155", fontsize=9)

    # Panel 2 (Bottom-left): Time-domain 1 MHz Backscatter Modulation
    ax2 = fig.add_subplot(gs[1, 0])
    mw = (t_bs >= 3.5e-6) & (t_bs <= 7.5e-6)
    ax2.plot(t_bs[mw] * 1e6, v_rf[mw] * 1e3, color="#38bdf8", lw=0.7, alpha=0.9, label="V(/RF_BAL) 866,5 MHz RF Zarfı (mV)")
    ax2_r = ax2.twinx()
    ax2_r.plot(t_bs[mw] * 1e6, v_sw[mw], color="#f59e0b", lw=1.8, label="V(/SW_CTRL) 1 MHz MCU Sinyali (V)")
    ax2_r.set_ylabel("Q2 Kapı Sinyali SW_CTRL (V)", color="#f59e0b")
    ax2_r.tick_params(axis="y", colors="#f59e0b")
    ax2_r.set_ylim(-0.3, 3.2)
    ax2.set_title(f"2) 1 MHz Backscatter Modülasyonu (RF Zarf Değişimi: {(vpp_off-vpp_on)/vpp_off*100:.1f}%)", fontsize=11, fontweight="bold", pad=8)
    ax2.set_xlabel("Zaman (µs) — t=4,0 µs'de Backscatter Başlar")
    ax2.set_ylabel("Anten/Balun RF Gerilimi V_RF_BAL (mV)", color="#38bdf8")
    ax2.set_xlim(3.5, 7.5)
    ax2.grid(True, alpha=0.6)
    ax2.legend(loc="upper left", frameon=True, facecolor="#0f172a", edgecolor="#334155", fontsize=8.5)

    # Panel 3 (Bottom-right): FFT Backscatter Sidebands (RTL-SDR view!)
    ax3 = fig.add_subplot(gs[1, 1])
    mf = (freqs >= 862.5) & (freqs <= 870.5)
    ax3.plot(freqs[mf], p_dbm[mf], color="#34d399", lw=1.6)
    ax3.fill_between(freqs[mf], -85, p_dbm[mf], color="#34d399", alpha=0.15)
    ax3.annotate(f"Taşıyıcı\n{fc:.1f} MHz\n({pc:+.1f} dBm)", xy=(fc, pc), xytext=(fc + 0.55, pc - 6),
                 arrowprops=dict(arrowstyle="->", color="#e2e8f0"), fontsize=8.5, color="#e2e8f0")
    ax3.annotate(f"Alt Yan Bant\n{fl:.1f} MHz\n({pl:+.1f} dBm)", xy=(fl, pl), xytext=(863.0, pl + 6),
                 arrowprops=dict(arrowstyle="->", color="#f59e0b"), fontsize=8.5, fontweight="bold", color="#f59e0b")
    ax3.annotate(f"Üst Yan Bant (RTL-SDR!)\n{fu:.1f} MHz ({pu:+.1f} dBm)", xy=(fu, pu), xytext=(867.6, pu + 8),
                 arrowprops=dict(arrowstyle="->", color="#f43f5e"), fontsize=8.5, fontweight="bold", color="#f43f5e")
    ax3.set_title("3) Yansıyan Sinyal FFT Spektrumu (RTL-SDR Ekranı — ±1 MHz Yan Bantlar)", fontsize=11, fontweight="bold", pad=8)
    ax3.set_xlabel("Frekans (MHz)")
    ax3.set_ylabel("Yansıyan Güç (dBm @ 50 Ω)")
    ax3.set_xlim(862.5, 870.5)
    ax3.set_ylim(-85, 5)
    ax3.grid(True, alpha=0.6)

    fig.suptitle("Barkod-5G Pasif Etiket v2 — KiCad 10 (ngspice-45.2) Gerçek Devre Simülasyonu", fontsize=14, fontweight="bold", y=0.98)
    plt.savefig(PNG_PATH, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"\nGrafik kaydedildi: {PNG_PATH}")


if __name__ == "__main__":
    main()
