#include <Arduino.h>
#include <ArduinoJson.h>
#include <Preferences.h>
#include "USB.h"
#include "USBHIDGamepad.h"
#include "shifter.h"

// ─── USB HID + CDC simultáneos ────────────────────────────
USBHIDGamepad Gamepad;
ShifterController shifter;
Preferences prefs;

// ─── Protocolo serial ─────────────────────────────────────
// PING                → PONG:RallyShifter:1.0
// STATUS              → STATUS:raw,axis,hyst_state
// CONFIG:{json}       → ACK:CONFIG o ERR
// CAL:0..3            → ACK:CAL:n
// DEFAULTS            → ACK:DEFAULTS

void handleSerial() {
    if (!Serial.available()) return;
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd == "PING") {
        Serial.println("PONG:RallyShifter:1.0");

    } else if (cmd == "STATUS") {
        const auto& s = shifter.state();
        Serial.printf("STATUS:%.4f,%.4f,%d\n",
            s.rawPosition, s.axisValue, s.hysteresisState);

    } else if (cmd.startsWith("CONFIG:")) {
        String json = cmd.substring(7);
        JsonDocument doc;
        if (deserializeJson(doc, json) == DeserializationError::Ok) {
            ShifterConfig cfg;
            cfg.dzLow      = doc["dz_low"]    | -0.13f;
            cfg.dzHigh     = doc["dz_high"]   |  0.13f;
            cfg.thrDown    = doc["thr_down"]  | -0.62f;
            cfg.thrUp      = doc["thr_up"]    |  0.62f;
            cfg.hysteresis = doc["hysteresis"] | 0.10f;
            shifter.setConfig(cfg);

            // Guardar en NVS
            prefs.begin("shifter", false);
            prefs.putFloat("dz_low",  cfg.dzLow);
            prefs.putFloat("dz_high", cfg.dzHigh);
            prefs.putFloat("thr_d",   cfg.thrDown);
            prefs.putFloat("thr_u",   cfg.thrUp);
            prefs.putFloat("hyst",    cfg.hysteresis);
            prefs.end();

            Serial.println("ACK:CONFIG");
        } else {
            Serial.println("ERR:JSON");
        }

    } else if (cmd.startsWith("CAL:")) {
        int step = cmd.substring(4).toInt();
        shifter.startCalibrationStep(step);
        Serial.printf("ACK:CAL:%d\n", step);

    } else if (cmd == "DEFAULTS") {
        shifter.setConfig(ShifterConfig{});
        Serial.println("ACK:DEFAULTS");
    }
}

void loadConfigFromNVS() {
    prefs.begin("shifter", true);
    ShifterConfig cfg;
    cfg.dzLow      = prefs.getFloat("dz_low",  -0.13f);
    cfg.dzHigh     = prefs.getFloat("dz_high",  0.13f);
    cfg.thrDown    = prefs.getFloat("thr_d",   -0.62f);
    cfg.thrUp      = prefs.getFloat("thr_u",    0.62f);
    cfg.hysteresis = prefs.getFloat("hyst",     0.10f);
    prefs.end();
    shifter.setConfig(cfg);
}

void setup() {
    Serial.begin(115200);

    USB.productName("Rally Shifter");
    USB.manufacturerName("LMHDPRO");
    USB.VID(0x303A);
    USB.PID(0x4001);

    Gamepad.begin();
    USB.begin();

    shifter.begin();
    loadConfigFromNVS();
}

void loop() {
    shifter.update();
    handleSerial();

    const auto& s = shifter.state();

    // ── Eje analógico (axis X del left stick) ──────────────
    // leftStick espera int8_t (-127..127)
    int8_t axisX = (int8_t)(s.axisValue * 127.0f);
    Gamepad.leftStick(axisX, 0);

    // ── Botones digitales para shift ───────────────────────
    if (s.shiftDownEvt) {
        Gamepad.pressButton(0);
    } else {
        Gamepad.releaseButton(0);
    }
    if (s.shiftUpEvt) {
        Gamepad.pressButton(1);
    } else {
        Gamepad.releaseButton(1);
    }

    delay(2);   // ~500 Hz update rate — más que suficiente para un shifter
}