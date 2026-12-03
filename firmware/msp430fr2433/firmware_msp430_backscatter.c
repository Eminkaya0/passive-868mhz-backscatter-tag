/*
 * TI MSP430FR2433 — Pilsiz 866.5 MHz Frekans-Kaydırmalı Backscatter Etiket Firmware'i
 * -----------------------------------------------------------------------------------
 * Donanım : antigravity/pasif_pcb_v2/pasif_etiket_v2.kicad_pcb
 * Derleyici: TI Code Composer Studio (CCS) veya msp430-gcc
 *
 * Çalışma Akışı (pil YOK!):
 *   1) RF dalgası C_ST (47 uF) kondansatörünü 2.2 V'a şarj eder.
 *   2) U1 (TPS3839) + Q1 (P-MOSFET) VDD_MCU'yu açar -> MSP430FR2433 uyanır.
 *   3) Timer_A0, P1.2 (SW_CTRL) pininde ~1 MHz alt-taşıyıcı (frekans kaydırma!)
 *      üretir ve 64-bitlik sabit barkod/EPC kimliğini OOK/FM0 olarak modüle eder.
 *   4) Q2 (BF1212 RF NMOS) anteni emme <-> yansıtma arasında anahtarlayarak
 *      gelen 866.5 MHz dalgayı 867.5 MHz yan bandında geri yansıtır (RTL-SDR / okuyucu duyar!).
 *   5) ~2 ms sonra MCU LPM4 (300 nA) derin uykusuna geçer, kondansatör yeniden dolar.
 */

#include <msp430.h>
#include <stdint.h>

// 64-bitlik benzersiz etiket kimliği (barkod / EPC numarası)
// Örnek: "TR5G" + 0x0001002A
static const uint8_t TAG_PACKET[10] = {
    0xAA, 0xD3,                         // 16-bit senkronizasyon başlığı (preamble)
    0x54, 0x52, 0x35, 0x47,             // "TR5G"
    0x00, 0x01, 0x00, 0x2A              // Etiket ID #42
};

// P1.2 -> SW_CTRL (Q2 RF NMOS kapısına 10k direnç üzerinden gider)
#define SW_PIN BIT2

static void clock_init_8mhz(void) {
    // DCO'yu ~8 MHz'e ayarla (Timer_A0'ın 1 MHz alt-taşıyıcı üretmesi için)
    __bis_SR_register(SCG0);
    CSCTL3 |= SELREF__REFOCLK;
    CSCTL0 = 0;
    CSCTL1 &= ~(DCORSEL_7);
    CSCTL1 |= DCORSEL_3;                // 8 MHz aralığı
    CSCTL2 = FLLD_0 + 243;              // 244 * 32.768 kHz ≈ 8.0 MHz
    __delay_cycles(3);
    __bic_SR_register(SCG0);
    while (CSCTL7 & (FLLUNLOCK0 | FLLUNLOCK1)) {}
}

static inline void carrier_on(void) {
    // P1.2'yi Timer_A0 CCR2 çıkışına bağla -> 1 MHz kare dalga (frekans kaydırmalı backscatter!)
    P1SEL0 |= SW_PIN;
    TA0CTL |= MC__UP;
}

static inline void carrier_off(void) {
    // Q2'yi kesin kapat (emme durumu -> enerji hasadı devam eder)
    TA0CTL &= ~MC_3;
    P1SEL0 &= ~SW_PIN;
    P1OUT  &= ~SW_PIN;
}

static void send_backscatter_packet(void) {
    // Timer_A0: SMCLK = 8 MHz, CCR0 = 7 -> 8 MHz / 8 = 1.0 MHz alt-taşıyıcı!
    TA0CCR0  = 7;
    TA0CCR2  = 4;                       // %50 doluluk oranı
    TA0CCTL2 = OUTMOD_7;                // Reset/Set PWM
    TA0CTL   = TASSEL__SMCLK | TACLR;

    // Her bit = 25 us (40 kbps -> 80 bit paket toplam ~2.0 ms sürer, ~12 uJ harcar!)
    for (uint8_t byte_i = 0; byte_i < sizeof(TAG_PACKET); byte_i++) {
        uint8_t b = TAG_PACKET[byte_i];
        for (int8_t bit = 7; bit >= 0; bit--) {
            if (b & (1u << bit)) {
                carrier_on();
            } else {
                carrier_off();
            }
            __delay_cycles(200);        // 8 MHz'de 200 çevrim = 25 us
        }
    }
    carrier_off();
}

int main(void) {
    WDTCTL = WDTPW | WDTHOLD;           // Watchdog durdur

    // Kullanılmayan tüm pinleri çıkış-LOW yap (kaçak akımı sıfırla!)
    P1DIR = 0xFF; P1OUT = 0x00;
    P2DIR = 0xFF; P2OUT = 0x00;
    P3DIR = 0xFF; P3OUT = 0x00;
    PM5CTL0 &= ~LOCKLPM5;               // FRAM GPIO kilidini aç

    clock_init_8mhz();

    // Pilsiz patlama (burst): 2 ms içinde ID paketini yansıt
    send_backscatter_packet();

    // Enerji bitmeden hemen LPM4 derin uykusuna geç (~300 nA!)
    // U1/Q1 kondansatör 1.8 V'un altına inince gücü keser; tekrar 2.2 V olunca main() baştan başlar.
    __bis_SR_register(LPM4_bits);
    while (1) {}
}
