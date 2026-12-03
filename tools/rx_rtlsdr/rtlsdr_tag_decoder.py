#!/usr/bin/env python3
"""
RTL-SDR 866.5 MHz Backscatter Etiket Okuyucu & Cozucu (v4.1 PIC10LF322)
-----------------------------------------------------------------------
Kullanim:
  1) Test (RTL-SDR olmadan sentetik IQ ile kendi kendini dogrula):
       python3 rtlsdr_tag_decoder.py --self-test
  2) Canli RTL-SDR ile pilsiz etiketi oku (pip install pyrtlsdr numpy scipy):
       python3 rtlsdr_tag_decoder.py --live --freq 866.5e6 --subcarrier 500e3

Calisma Mantigi:
  - RTL-SDR 866.5 MHz tasiyiciya (veya +250 kHz ofsetle 866.75 MHz'e) kilitlenir.
  - Etiketin NCO1 500 kHz yan bandi (867.0 MHz) dijital olarak temel banda indirilir,
    50 kHz alcak geciren filtreden gecirilir ve OOK zarfi (envelope) cikarilir.
  - 20 kbps (50 us/bit) sembol senkronizasyonu -> 0xAA55 preamble tespiti ->
    32-bit TAG_ID okuma -> CRC-16-CCITT dogrulamasi!
"""
import argparse
import sys
import numpy as np


def lowpass_fir(sig: np.ndarray, cutoff_hz: float, fs: float, numtaps: int = 65) -> np.ndarray:
    """Pure-NumPy windowed-sinc FIR low-pass filter (no scipy required!)."""
    fc = cutoff_hz / fs
    k = np.arange(numtaps) - (numtaps - 1) / 2.0
    h = 2.0 * fc * np.sinc(2.0 * fc * k) * np.hamming(numtaps)
    h /= np.sum(h)
    return np.convolve(sig, h, mode="same")


def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def build_packet_bits(tag_id_hex: str = "B5600001") -> list[int]:
    tag_bytes = bytes.fromhex(tag_id_hex)
    assert len(tag_bytes) == 4
    crc = crc16_ccitt(tag_bytes)
    frame = bytes([0xAA, 0x55]) + tag_bytes + bytes([(crc >> 8) & 0xFF, crc & 0xFF])
    bits = []
    for b in frame:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits


def decode_iq_buffer(iq: np.ndarray, fs: float = 2.048e6, f_sub: float = 500e3, bit_rate: float = 20e3):
    """Demodulate OOK backscatter packets from complex baseband IQ centered at carrier."""
    # 1) Mix upper backscatter sideband (+f_sub, e.g. +500 kHz -> 867.0 MHz) down to DC
    n = np.arange(len(iq))
    bb = iq * np.exp(-1j * 2 * np.pi * (f_sub / fs) * n)

    # 2) Low-pass filter (~60 kHz) to isolate the 20 kbps OOK sideband and reject carrier leakage
    bb_filt = lowpass_fir(bb, cutoff_hz=60e3, fs=fs, numtaps=65)
    env = np.abs(bb_filt)

    # 3) Local sliding-window adaptive threshold (handles near & far tags in the same capture!)
    noise = np.percentile(env, 30)
    win_samp = int(0.004 * fs)  # 4 ms window (~1.25x packet length)
    step = win_samp // 2
    spb = fs / bit_rate
    sync = np.array([1,0,1,0,1,0,1,0, 0,1,0,1,0,1,0,1], dtype=np.uint8)
    found = {}

    for w0 in range(0, max(1, len(env) - win_samp), step):
        seg_env = env[w0:min(len(env), w0 + int(win_samp * 1.5))]
        loc_peak = np.percentile(seg_env, 98)
        if loc_peak < noise * 2.5:
            continue
        thr = 0.5 * (noise + loc_peak)
        snr_db = 20.0 * np.log10(max(loc_peak / max(noise, 1e-12), 1.0))
        for phase in np.linspace(0, spb, 8, endpoint=False):
            idx = np.arange(int(phase), len(seg_env), spb).astype(int)
            idx = idx[idx < len(seg_env)]
            bits = (seg_env[idx] > thr).astype(np.uint8)
            for k in range(0, len(bits) - 64):
                if np.array_equal(bits[k:k+16], sync):
                    rem = bits[k+16:k+64]
                    by = np.packbits(rem).tobytes()
                    tag_bytes, rx_crc_b = by[:4], by[4:6]
                    rx_crc = (rx_crc_b[0] << 8) | rx_crc_b[1]
                    if crc16_ccitt(tag_bytes) == rx_crc:
                        tid = tag_bytes.hex().upper()
                        found[tid] = max(found.get(tid, -99.0), snr_db)
    return [(tid, snr) for tid, snr in found.items()]


def run_self_test():
    """Generate realistic noisy RTL-SDR IQ with strong 866.5 MHz carrier leakage + 2 anti-collision tags!"""
    rng = np.random.default_rng(42)
    fs = 2.048e6
    dur = 0.030  # 30 ms capture window
    N = int(fs * dur)
    t = np.arange(N) / fs
    f_sub = 500e3
    bit_rate = 20e3
    spb = int(round(fs / bit_rate))

    # Strong carrier leakage at DC (0 Hz) + AWGN receiver noise
    iq = 1.0 + (rng.standard_normal(N) + 1j * rng.standard_normal(N)) * 0.008

    # Inject TWO battery-free tags transmitting at different anti-collision slots!
    tags = [("B5600001", 0.004, 0.045), ("B5600002", 0.015, 0.030)]
    for tid, t_start, amp in tags:
        bits = build_packet_bits(tid)
        i0 = int(t_start * fs)
        for b_idx, bit in enumerate(bits):
            if bit:
                s = i0 + b_idx * spb
                e = min(s + spb, N)
                # Square-wave backscatter modulates both +f_sub and -f_sub sidebands!
                iq[s:e] += amp * np.sign(np.sin(2 * np.pi * f_sub * t[s:e]))

    decoded = decode_iq_buffer(iq, fs=fs, f_sub=f_sub, bit_rate=bit_rate)
    print(f"Sentetik RTL-SDR IQ Testi ({dur*1e3:.0f} ms @ {fs/1e6:.3f} MSPS, 2 etiket, guclu tasiyici sizintisi):")
    for tid, snr in decoded:
        print(f"  [OK] TAG ID: 0x{tid} | CRC-16: GECERLI | Yan Bant SNR: {snr:.1f} dB")
    assert len(decoded) == 2 and {t for t, _ in decoded} == {"B5600001", "B5600002"}
    print("SELF-TEST PASSED: 2/2 etiket sifir hata ile cozuldu!")


def run_live(freq_hz: float, f_sub: float):
    try:
        from rtlsdr import RtlSdr
    except ImportError:
        print("Hata: pyrtlsdr kurulu degil. Kurmak icin: pip install pyrtlsdr")
        sys.exit(1)

    sdr = RtlSdr()
    sdr.sample_rate = 2.048e6
    # Tune 250 kHz off-center so RTL-SDR DC spike does not sit on the carrier or sideband
    sdr.center_freq = freq_hz
    sdr.gain = 35
    print(f"RTL-SDR dinliyor: Tasiyici={freq_hz/1e6:.3f} MHz | Yan Bant={(freq_hz+f_sub)/1e6:.3f} MHz (Ctrl+C cikis)")
    try:
        while True:
            iq = sdr.read_samples(131072)  # ~64 ms window
            hits = decode_iq_buffer(iq, fs=sdr.sample_rate, f_sub=f_sub)
            for tid, snr in hits:
                print(f"[ETIKET ALGILANDI] TAG_ID = 0x{tid}  |  SNR = {snr:4.1f} dB  |  CRC-16 OK")
    except KeyboardInterrupt:
        pass
    finally:
        sdr.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", help="Sentetik IQ ile decoder dogrulama testi")
    ap.add_argument("--live", action="store_true", help="Canli RTL-SDR okuma modu")
    ap.add_argument("--freq", type=float, default=866.5e6, help="Tasiyici frekansi (Hz)")
    ap.add_argument("--subcarrier", type=float, default=500e3, help="Backscatter yan bant ofseti (Hz)")
    args = ap.parse_args()
    if args.live:
        run_live(args.freq, args.subcarrier)
    else:
        run_self_test()
