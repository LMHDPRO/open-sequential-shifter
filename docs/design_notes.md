# Design Notes

Technical decisions and rationale behind Rally Shifter Pro.

---

## Why ESP32-S3?

The ESP32-S3 was chosen for its **native USB support** — it implements USB HID and CDC directly in hardware without requiring an external USB bridge chip (no CH340, no CP2102). This means:

- True USB HID Gamepad, recognized natively on all platforms
- HID and CDC serial run simultaneously over a single USB cable
- No driver installation required on Windows 10/11, Linux, or macOS
- Lower latency than UART-bridge solutions

The S3 also provides sufficient ADC quality (12-bit) and enough GPIO to expand the design later (e.g., adding a handbrake axis).

---

## Why Hall Effect (SS49E) Instead of a Microswitch?

The original GrabCAD design used a reed switch or microswitch as the sensing element. This project replaces it with an **analog Hall effect sensor (SS49E)** for several reasons:

| Aspect | Microswitch / Reed | SS49E Hall (this project) |
|--------|-------------------|--------------------------|
| Output | Digital (on/off) | Analog (continuous) |
| Wear | Mechanical wear | No moving parts, no wear |
| Noise immunity | Bounce, needs debounce | Continuous, smooth |
| USB axis | Binary only | True analog gamepad axis |
| Calibration | Fixed by threshold | Tunable dead zone + hysteresis |
| Feel | Click-based | Silent |

The analog output allows the firmware to expose a **proper USB HID axis** (not just two buttons), enabling smoother integration with sim-racing titles that support analog input.

---

## Signal Processing Pipeline

The raw ADC signal from the SS49E goes through a 4-stage pipeline before producing HID output:

```
ADC Read (12-bit, 0–4095)
        ↓
Moving Average (12 samples, ~1 ms window)
        ↓
Normalization to -1.0 … +1.0
  using 3-point calibration (min / center / max)
        ↓
Dead Zone removal
  values inside [dz_low, dz_high] → 0.0
        ↓
Hysteresis-based shift detection
  prevents double-firing on a single throw
```

The moving average (12 samples at ~500 Hz loop rate) provides adequate noise rejection without introducing noticeable lag.

---

## USB HID Implementation

The firmware uses Espressif's `USBHIDGamepad` class which exposes:
- **Left stick X axis** — the processed analog shifter position
- **Button 0** — shift-down event (momentary, fires on threshold crossing)
- **Button 1** — shift-up event (momentary, fires on threshold crossing)

The HID report rate is approximately **500 Hz** (2 ms loop delay), well above what any sim-racing title requires.

---

## NVS Persistence

Configuration parameters (dead zone, thresholds, hysteresis) are stored in the **ESP32 NVS** (non-volatile storage — a dedicated flash partition). This means:

- Settings survive power cycles
- No SD card or EEPROM required
- Namespace: `"shifter"`

Calibration data is currently **not persisted** to NVS — it resets on power cycle. This is intentional for safety during early use; re-running calibration is quick and ensures fresh data. Persisting calibration is a planned future improvement.

---

## Materials Rationale

| Part | Material | Why |
|------|---------|-----|
| Main body plates | Aluminum 6061 CNC | Rigid, lightweight, machinable, corrosion-resistant |
| Bushings | Graphite bronze (self-lubricating) | Zero-maintenance, low friction under load |
| Fasteners | Stainless steel | Corrosion resistance, reusability |
| Printed brackets | PLA or PETG | Easy to print, sufficient rigidity for non-load-bearing parts |
| Optional covers | Acrylic | Clean aesthetic, easy to laser cut or waterjet |

---

## Future Work

- [ ] Persist calibration to NVS
- [ ] PCB design (KiCad schematic + gerbers)
- [ ] Handbrake axis on second ADC channel
- [ ] Firmware OTA update via desktop app
- [ ] USB VID/PID registration (currently using Espressif test VID)
- [ ] BOOT button repurposing for quick recalibration
