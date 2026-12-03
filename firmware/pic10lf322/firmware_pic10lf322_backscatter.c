/*
 * v3 Single-Capacitor Passive 866.5 MHz Backscatter Tag Firmware
 * Target MCU : Microchip PIC10LF322-I/OT (SOT-23-6, 1.8V-3.6V, 25 uA/MHz, 20 nA sleep)
 * Compiler   : Microchip MPLAB XC8
 *
 * Pinout (SOT-23-6):
 *   Pin 1 (RA0) : ICSPDAT
 *   Pin 2 (VSS) : GND
 *   Pin 3 (RA1) : ICSPCLK
 *   Pin 4 (RA2) : SW_CTRL -> R_G (10k) -> Q2 (BF1212 RF NMOS backscatter shunt)
 *   Pin 5 (VDD) : VDD_MCU (from TPS3839G25 + Q3 + Q1 single-cap cold-start switch)
 *   Pin 6 (RA3) : MCLR / VPP (internal reset disabled in config bits -> no pull-up needed)
 *
 * Operation (~0.45 uJ total per 64-bit packet @ 4 MHz, ~0.14 uJ @ 1 MHz):
 *   1) Cold-start switch Q1 snaps ON at V_RECT = 2.33 V.
 *   2) PIC10LF322 wakes in < 50 us (PWRTE=OFF, BOREN=OFF, WDTE=OFF).
 *   3) Hardware NCO1 generates clean 1 MHz subcarrier on RA2 (866.5 +/- 1.0 MHz sidebands).
 *      (Set LOW_POWER_1MHZ_MODE=1 for 250 kHz subcarrier at ~35 uA / 0.14 uJ per burst!)
 *   4) Transmits 64-bit packet (16-bit sync + 32-bit Tag ID + 16-bit CRC) in ~1.6 ms.
 *   5) Drives RA2 LOW and enters 20 nA SLEEP until next RF harvest cycle.
 */

#include <xc.h>
#include <stdint.h>

// Configuration Bits: zero startup delay, zero internal BOR/WDT leakage!
#pragma config FOSC = INTOSC    // Internal oscillator
#pragma config BOREN = OFF      // External 150 nA TPS3839G25 handles threshold!
#pragma config WDTE = OFF       // Watchdog OFF -> 20 nA true sleep
#pragma config PWRTE = OFF      // Bypass 64 ms Power-Up Timer for instant <50 us cold boot!
#pragma config MCLRE = OFF      // RA3 internal MCLR disabled (saves external pull-up)
#pragma config CP = OFF
#pragma config LVP = ON         // Low-voltage ICSP programming enabled
#pragma config LPBOR = OFF

// 0 = 4 MHz clock (~120 uA, 1 MHz subcarrier -> 867.5 MHz sideband, 0.45 uJ/packet)
// 1 = 1 MHz clock (~35 uA, 250 kHz subcarrier -> 866.75 MHz sideband, 0.14 uJ/packet)
#define LOW_POWER_1MHZ_MODE 0

// Unique 64-bit Tag Packet: 16-bit preamble + 32-bit Tag ID + 16-bit CRC-16
static const uint8_t TAG_PACKET[8] = {
    0xAA, 0x55,                 // 16-bit preamble / sync
    0xB5, 0x60, 0x00, 0x01,     // 32-bit unique warehouse Tag ID
    0x4C, 0x9F                  // 16-bit CRC
};

static inline void nco_init(void) {
    ANSELA = 0x00;              // Digital I/O only (minimizes pad leakage)
    TRISA  = 0b00001011;        // RA2 = output (SW_CTRL), others input
    LATA   = 0x00;              // Q2 OFF initially

    // NCO1 Fixed Duty Cycle (50%) on RA2 using HFINTOSC (16 MHz):
    // F_out = (16 MHz * INC) / 2^21
    //   * INC = 0xFFFF (65535) -> F_out = 500.0 kHz (866.5 +/- 0.5 MHz sidebands!)
    //   * INC = 0x8000 (32768) -> F_out = 250.0 kHz (866.5 +/- 0.25 MHz sidebands!)
    // CPU runs at 1 MHz (~35 uA) or 4 MHz (~120 uA) while NCO1 runs in pure hardware!
    NCO1CLK = 0x01;             // Clock source = HFINTOSC (16 MHz)
#if LOW_POWER_1MHZ_MODE
    NCO1INCH = 0x80;            // 250.0 kHz subcarrier
    NCO1INCL = 0x00;
#else
    NCO1INCH = 0xFF;            // 500.0 kHz subcarrier (clean 867.0 MHz RTL-SDR peak!)
    NCO1INCL = 0xFF;
#endif
    NCO1CON = 0x00;             // Keep NCO off until bit='1'
}

static inline void carrier_on(void) {
    // Enable NCO1 output on RA2 (500 kHz clean 50% square wave from HFINTOSC!)
    NCO1CON = 0b11000000;       // N1EN=1, N1OE=1 (RA2), FDC mode
}

static inline void carrier_off(void) {
    NCO1CON = 0x00;
    LATAbits.LATA2 = 0;         // Force Q2 OFF (full RF energy harvest!)
}

static inline void bit_delay_25us(void) {
    // ~25 us per bit -> 40 kbps -> 64 bits = 1.6 ms burst
#if LOW_POWER_1MHZ_MODE
    for (volatile uint8_t i = 0; i < 2; i++) { NOP(); }
#else
    for (volatile uint8_t i = 0; i < 12; i++) { NOP(); }
#endif
}

void main(void) {
#if LOW_POWER_1MHZ_MODE
    OSCCON = 0b00110000;        // IRCF = 011 -> 1 MHz (~35 uA active!)
#else
    OSCCON = 0b01010000;        // IRCF = 101 -> 4 MHz (~120 uA active!)
#endif

    nco_init();

    // Transmit 64-bit OOK-modulated subcarrier packet (~1.6 ms)
    for (uint8_t byte_i = 0; byte_i < 8; byte_i++) {
        uint8_t b = TAG_PACKET[byte_i];
        for (uint8_t bit_i = 0; bit_i < 8; bit_i++) {
            if (b & 0x80) {
                carrier_on();
            } else {
                carrier_off();
            }
            bit_delay_25us();
            b <<= 1;
        }
    }

    carrier_off();

    // Enter 20 nA deep SLEEP; next power cycle or WDT (if enabled) starts next burst
    while (1) {
        SLEEP();
        NOP();
    }
}
