#pragma once
#include <Arduino.h>

// ─── Pin del sensor Hall (ADC) ────────────────────────────
// Usar pin con ADC capaz — evitar GPIO 0,3 en S3
constexpr uint8_t PIN_HALL = 9;

// ─── Parámetros de calibración (defaults, se sobreescriben con CAL:n) ──
struct CalibrationData {
    uint16_t minVal    = 512;    // full forward (imán sobre sensor)
    uint16_t centerVal = 2048;   // neutro sin fuerza
    uint16_t maxVal    = 3584;   // full backward
};

// ─── Config de zona muerta e histéresis ──────────────────
struct ShifterConfig {
    float dzLow      = -0.13f;
    float dzHigh     =  0.13f;
    float thrDown    = -0.62f;
    float thrUp      =  0.62f;
    float hysteresis =  0.10f;
};

// ─── Estado del shifter ──────────────────────────────────
struct ShifterState {
    float    rawPosition   = 0.0f;   // -1.0 a +1.0 sin zona muerta
    float    axisValue     = 0.0f;   // -1.0 a +1.0 con zona muerta aplicada
    bool     shiftUpEvt    = false;
    bool     shiftDownEvt  = false;
    int8_t   hysteresisState = 0;    // 0=neutro, -1=down bloqueado, +1=up bloqueado
};

class ShifterController {
public:
    void begin();
    void update();
    const ShifterState& state() const { return _state; }

    void setConfig(const ShifterConfig& cfg)  { _cfg = cfg; }
    void setCalibration(const CalibrationData& cal) { _cal = cal; }
    const ShifterConfig& config() const { return _cfg; }

    void startCalibrationStep(int step);
    bool isCalibrating() const { return _calStep > 0; }

private:
    static constexpr int SAMPLES = 12;
    uint16_t _sampleBuf[SAMPLES] = {};
    uint8_t  _sampleIdx = 0;

    CalibrationData _cal;
    ShifterConfig   _cfg;
    ShifterState    _state;

    int _calStep = 0;   // 0=no cal, 1=min, 2=center, 3=max

    float _readFiltered();
    float _normalize(float raw);
    float _applyDeadZone(float norm);
    void  _detectShifts(float processed);
};
