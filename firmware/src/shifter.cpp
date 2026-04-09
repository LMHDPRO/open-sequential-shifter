#include "shifter.h"

void ShifterController::begin() {
    analogReadResolution(12);         // 0-4095 en ESP32-S3
    analogSetAttenuation(ADC_11db);   // rango 0-3.3V

    // Pre-llenar buffer con lectura inicial
    for (auto& s : _sampleBuf)
        s = analogRead(PIN_HALL);
}

void ShifterController::update() {
    // Leer y filtrar
    float raw = _readFiltered();

    // Normalizar a -1..+1 basado en calibración
    float norm = _normalize(raw);
    _state.rawPosition = norm;

    // Zona muerta
    float proc = _applyDeadZone(norm);
    _state.axisValue = proc;

    // Detección con histéresis
    _state.shiftUpEvt   = false;
    _state.shiftDownEvt = false;
    _detectShifts(norm);
}

float ShifterController::_readFiltered() {
    // Almacenar nueva muestra
    _sampleBuf[_sampleIdx] = analogRead(PIN_HALL);
    _sampleIdx = (_sampleIdx + 1) % SAMPLES;

    // Media móvil
    uint32_t sum = 0;
    for (auto v : _sampleBuf) sum += v;
    return (float)(sum / SAMPLES);
}

float ShifterController::_normalize(float raw) {
    float center = (float)_cal.centerVal;
    float minV   = (float)_cal.minVal;
    float maxV   = (float)_cal.maxVal;

    if (raw <= center) {
        // Hacia forward (izquierda, negativo)
        return -1.0f * (center - raw) / max(center - minV, 1.0f);
    } else {
        // Hacia backward (derecha, positivo)
        return 1.0f * (raw - center) / max(maxV - center, 1.0f);
    }
}

float ShifterController::_applyDeadZone(float norm) {
    if (norm >= _cfg.dzLow && norm <= _cfg.dzHigh) {
        return 0.0f;
    }
    if (norm < _cfg.dzLow) {
        // Remapear [dzLow..thrDown] → [-1..0]
        float range = _cfg.dzLow - _cfg.thrDown;
        float v = (norm - _cfg.dzLow) / max(range, 0.01f);
        return constrain(v, -1.0f, 0.0f);
    } else {
        // Remapear [dzHigh..thrUp] → [0..1]
        float range = _cfg.thrUp - _cfg.dzHigh;
        float v = (norm - _cfg.dzHigh) / max(range, 0.01f);
        return constrain(v, 0.0f, 1.0f);
    }
}

void ShifterController::_detectShifts(float norm) {
    if (_state.hysteresisState == 0) {
        if (norm <= _cfg.thrDown) {
            _state.shiftDownEvt    = true;
            _state.hysteresisState = -1;
        } else if (norm >= _cfg.thrUp) {
            _state.shiftUpEvt      = true;
            _state.hysteresisState = 1;
        }
    } else if (_state.hysteresisState == -1) {
        // Esperar regreso a zona muerta con margen de histéresis
        if (norm >= _cfg.dzLow + _cfg.hysteresis)
            _state.hysteresisState = 0;
    } else if (_state.hysteresisState == 1) {
        if (norm <= _cfg.dzHigh - _cfg.hysteresis)
            _state.hysteresisState = 0;
    }
}

void ShifterController::startCalibrationStep(int step) {
    _calStep = step;
    float filtered = _readFiltered();
    switch (step) {
        case 0: // reset
            _cal = CalibrationData{};
            break;
        case 1: // min (full forward)
            _cal.minVal = (uint16_t)filtered;
            break;
        case 2: // center
            _cal.centerVal = (uint16_t)filtered;
            break;
        case 3: // max (full backward)
            _cal.maxVal = (uint16_t)filtered;
            _calStep = 0;
            break;
    }
}
