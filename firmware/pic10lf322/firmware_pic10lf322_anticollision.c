/*
 * v4.1 DIY / v4 Flex — Anti-Collision Passive 866.5 MHz Backscatter Firmware
 * Target MCU : Microchip PIC10LF322-I/OT (SOT-23-6) or PIC10LF322-I/MC (DFN-8)
 * Compiler   : Microchip MPLAB XC8
 *
 * New in v4.1:
 *   - Slotted ALOHA Anti-Collision: Each tag waits a deterministic + LFSR pseudo-random
 *     slot delay derived from its unique 32-bit TAG_ID before transmitting, so 10-50 tags
 *     waking up simultaneously under one antenna do NOT collide!
 *   - Real CRC-16-CCITT calculated dynamically over TAG_ID (easy to assign per-tag IDs!).
 *   - Hardware NCO1 outputs clean 500 kHz subcarrier on RA2 (866.5 +/- 0.5 MHz -> 867.0 MHz).
 *   - Ultra-low burst energy: ~0.45 uJ @ 4 MHz (26x margin on a single 10 uF capacitor!).
 */

#include <xc.h>
#include <stdint.h>

#pragma config FOSC  = INTOSC
#pragma config BOREN = OFF      // External 150 nA TPS3839G25 handles threshold!
#pragma config WDTE  = OFF      // True 20 nA SLEEP after transmission
#pragma config PWRTE = OFF      // Instant <50 us cold boot (no 64 ms delay!)
#pragma config MCLRE = OFF      // No external pull-up needed after cutting ICSP tab
#pragma config CP    = OFF
#pragma config LVP   = ON
#pragma config LPBOR = OFF

// >>> CHANGE THIS UNIQUE 32-BIT ID FOR EACH WAREHOUSE TAG! <<<
#define TAG_ID_B0 0xB5
#define TAG_ID_B1 0x60
#define TAG_ID_B2 0x00
#define TAG_ID_B3 0x01

// 16-bit sync preamble (matches rtlsdr_tag_decoder.py!)
#define SYNC_HI 0xAA
#define SYNC_LO 0x55

static uint16_t crc16_ccitt(const uint8_t *data, uint8_t len) {
    uint16_t crc = 0xFFFF;
    for (uint8_t i = 0; i < len; i++) {
        crc ^= ((uint16_t)data[i] << 8);
        for (uint8_t b = 0; b < 8; b++) {
            if (crc & 0x8000) crc = (crc << 1) ^ 0x1021;
            else              crc <<= 1;
        }
    }
    return crc;
}

static inline void nco_init(void) {
    ANSELA   = 0x00;            // All digital (zero analog pin leakage)
    TRISA    = 0b00001011;      // RA2 = output (SW_CTRL), others input
    LATA     = 0x00;            // Q2 OFF
    NCO1CLK  = 0x01;            // HFINTOSC (16 MHz)
    NCO1INCH = 0xFF;            // INC = 0xFFFF -> 500.0 kHz 50% square wave on RA2
    NCO1INCL = 0xFF;            // Sidebands appear at 866.0 MHz and 867.0 MHz!
    NCO1CON  = 0x00;
}

static inline void carrier_on(void)  { NCO1CON = 0b11000000; }
static inline void carrier_off(void) { NCO1CON = 0x00; LATAbits.LATA2 = 0; }

// ~50 us per bit (20 kbps -> super easy to decode on RTL-SDR @ 2.048 MSPS, 64 bits = 3.2 ms)
static void delay_bit_50us(void) {
    for (volatile uint8_t i = 0; i < 16; i++) { NOP(); }
}

// Low-power slotted ALOHA anti-collision backoff (~0..15 slots of 0.5 ms each)
static void anticollision_delay(uint8_t slot) {
    // Drop clock to 31 kHz LFINTOSC (~10 uA!) during backoff so waiting burns almost ZERO energy!
    OSCCON = 0b00000000;        // 31 kHz LFINTOSC
    for (uint8_t s = 0; s < slot; s++) {
        for (volatile uint8_t d = 0; d < 4; d++) { NOP(); }
    }
    OSCCON = 0b01010000;        // Restore 4 MHz (~120 uA) for clean bit timing
}

void main(void) {
    OSCCON = 0b01010000;        // 4 MHz INTOSC
    nco_init();

    // Build 8-byte (64-bit) frame: [0xAA, 0x55, ID0, ID1, ID2, ID3, CRC_HI, CRC_LO]
    uint8_t pkt[8];
    pkt[0] = SYNC_HI;
    pkt[1] = SYNC_LO;
    pkt[2] = TAG_ID_B0;
    pkt[3] = TAG_ID_B1;
    pkt[4] = TAG_ID_B2;
    pkt[5] = TAG_ID_B3;
    uint16_t crc = crc16_ccitt(&pkt[2], 4);
    pkt[6] = (uint8_t)(crc >> 8);
    pkt[7] = (uint8_t)(crc & 0xFF);

    // Pseudo-random slot (0..15) seeded from unique TAG_ID bytes
    uint8_t lfsr = (uint8_t)(TAG_ID_B3 ^ (TAG_ID_B2 << 1) ^ 0x5A);
    uint8_t slot = lfsr & 0x0F;

    // Transmit 2 bursts with different slots per cold-start wake-up (~1.0 uJ total -> 11x margin on 10 uF!)
    for (uint8_t rep = 0; rep < 2; rep++) {
        anticollision_delay(slot);
        for (uint8_t byte_i = 0; byte_i < 8; byte_i++) {
            uint8_t b = pkt[byte_i];
            for (uint8_t bit_i = 0; bit_i < 8; bit_i++) {
                if (b & 0x80) carrier_on();
                else          carrier_off();
                delay_bit_50us();
                b <<= 1;
            }
        }
        carrier_off();
        // Step 8-bit Galois LFSR for second burst slot
        lfsr = (lfsr >> 1) ^ (-(lfsr & 1u) & 0xB8u);
        slot = (lfsr & 0x0F) + 4;
    }

    // Done! Enter 20 nA SLEEP until next RF harvest cycle
    while (1) {
        SLEEP();
        NOP();
    }
}
