/*
 * 866.5 MHz BTK ETSI Lisanssiz RF Enerji Aydinlaticisi (ESP32 + SX1262 LoRa Modulu)
 * ---------------------------------------------------------------------------------
 * Kutuphane : Arduino IDE -> Library Manager -> "RadioLib" (Jan Gromes)
 * Donanim   : Heltec WiFi LoRa 32 V3 / LilyGO T3-S3 (SX1262 868 MHz) veya harici SX1262 + ESP32
 * Anten     : 868 MHz 6-9 dBi yonlu patch anten (ANTEN TAKMADAN CALISTIRMA!)
 *
 * Gorevi:
 *   866.5 MHz'de saf surekli dalga (CW - Continuous Wave) yayini yaparak pilsiz
 *   v3 / v4 / v4.1 etiketini 1-5 metre mesafeden havadan enerjilendirir.
 *   Serial Monitor (115200 baud) uzerinden gucu '14'..'22' dBm arasinda ayarlayabilir,
 *   '0' ile yayini durdurabilirsin.
 *
 * Yasal Not (Turkiye BTK ETSI 865-868 MHz):
 *   SX1262 max cikisi +22 dBm (158 mW)'dir. 8 dBi patch antenle ~30 dBm EIRP (~1 W) olur;
 *   BTK ETSI 2 W ERP (~35 dBm EIRP) UHF RFID sinirinin guvenle icinde kalir.
 */

#include <RadioLib.h>

// Heltec WiFi LoRa 32 V3 varsayilan SX1262 pinleri (kendi kartina gore duzenle!)
#define LORA_CS   8
#define LORA_DIO1 14
#define LORA_RST  12
#define LORA_BUSY 13

SX1262 radio = new Module(LORA_CS, LORA_DIO1, LORA_RST, LORA_BUSY);

float freqMHz = 866.5;   // BTK ETSI merkez frekansi
int8_t txPower = 22;     // +22 dBm (158 mW) -> 8 dBi antenle ~1 W EIRP
bool cwActive = false;

void startCW() {
    int state = radio.setOutputPower(txPower);
    if (state != RADIOLIB_ERR_NONE) {
        Serial.printf("[HATA] Guc ayarlanamadi: %d\n", state);
        return;
    }
    state = radio.transmitDirect();  // Saf tasiyici (Continuous Wave) modu!
    if (state == RADIOLIB_ERR_NONE) {
        cwActive = true;
        Serial.printf("[ACIK] 866.5 MHz CW RF Aydinlatma AKTIF (%d dBm)\n", txPower);
        Serial.println("  -> Etiketi antenin 0.5-3 m onune koy; TP_VR'de 2.3-3.3 V DC olc!");
        Serial.println("  -> RTL-SDR'yi 867.0 MHz'e (866.5 + 0.5 MHz) ayarla!");
    } else {
        Serial.printf("[HATA] CW baslatilamadi: %d\n", state);
    }
}

void stopCW() {
    radio.standby();
    cwActive = false;
    Serial.println("[KAPALI] RF yayini durduruldu.");
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("\n=== Barkod-5G 866.5 MHz CW RF Enerji Aydinlaticisi (SX1262) ===");
    Serial.println("UYARI: 868 MHz anten takili oldugundan emin ol!");

    // FSK modunda baslat (saf tasiyici CW icin)
    int state = radio.beginFSK(freqMHz, 4.8, 5.0, 156.2, txPower);
    if (state != RADIOLIB_ERR_NONE) {
        Serial.printf("[HATA] SX1262 baslatilamadi, kod=%d (pinleri kontrol et!)\n", state);
        while (true) { delay(1000); }
    }

    startCW();
    Serial.println("Komutlar: '0'=Durdur | '1'=Baslat | '14'/'18'/'22'=Guc (dBm)");
}

void loop() {
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        if (cmd == "0") {
            stopCW();
        } else if (cmd == "1") {
            startCW();
        } else if (cmd.length() >= 2) {
            int p = cmd.toInt();
            if (p >= 2 && p <= 22) {
                txPower = (int8_t)p;
                if (cwActive) { stopCW(); startCW(); }
                else Serial.printf("Guc %d dBm olarak ayarlandi.\n", txPower);
            }
        }
    }
}
