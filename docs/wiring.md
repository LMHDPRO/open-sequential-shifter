# Wiring Guide

## ESP32-S3 Pinout (used in this project)

| GPIO | Signal | Notes |
|------|--------|-------|
| 9 | Hall sensor OUT | ADC-capable pin |
| — | 3.3V | Sensor VCC |
| — | GND | Common ground |

> ⚠️ Avoid GPIO 0, 3, and 12 for ADC use on ESP32-S3. GPIO 9 is safe and ADC1-capable.

---

## Hall Sensor — SS49E

The SS49E is a **linear analog Hall effect sensor**.  
Output voltage varies proportionally with magnetic field strength (typically ~0.4 V to ~2.9 V with a 3.3 V supply, centered at ~1.65 V in the absence of a field).

### Wiring

```
SS49E Pin 1 (VCC)  ──────────── 3.3V
SS49E Pin 2 (GND)  ──────────── GND
SS49E Pin 3 (OUT)  ──────────── GPIO 9 (ADC)
                                    │
                               [optional: 100 nF ceramic cap to GND]
```

### Pinout (flat face toward you, pins down)

```
┌──────────────┐
│   SS49E      │  ← flat face
│              │
└──┬───┬───┬──┘
   1   2   3
  VCC GND OUT
```

### Recommended bypass capacitor

Place a **100 nF ceramic capacitor** between VCC and GND, as close to the sensor as possible.  
This reduces ADC noise significantly, especially in the presence of motor or USB switching noise.

### Output range

| Condition | Typical output |
|-----------|---------------|
| No field (neutral) | ~1.65 V (~50% of 3.3 V) |
| North pole approaching | Increases toward ~2.9 V |
| South pole approaching | Decreases toward ~0.4 V |

The ESP32-S3 ADC reads 0–3.3 V as 0–4095 (12-bit). Calibrate using the 3-step wizard in the desktop app.

---

## Magnet — M6×10 Neodymium

- Mount the magnet on the **horizontal crossbar** of the L-shaped handle
- The SS49E sensor should be **fixed to the body**, aligned with the magnet's movement axis
- Optimal sensing axis: the magnet should move **perpendicular** to the sensor's flat face
- Keep the air gap between magnet and sensor between **1 mm and 5 mm** for best sensitivity
- If the signal is inverted (forward = positive instead of negative), flip the magnet 180°

---

## Alignment Notes

```
Handle crossbar moves →
                          ┌──────────────────────────────┐
Magnet (M6×10)  ──→ [●]  │                              │
                          │   sensor fixed to body       │
                          │   [SS49E]                    │
                          └──────────────────────────────┘
```

- Keep wires short to minimize noise pickup
- Twist signal wire with GND if running more than ~10 cm
- Do not run sensor wires alongside motor cables or high-current paths

---

## Full System Wiring Diagram

```
┌─────────────────────────────────────┐
│         ESP32-S3 DevKit-C1          │
│                                     │
│  3.3V ─────────────── VCC (SS49E)   │
│  GND  ─────────────── GND (SS49E)   │
│  GPIO9 ────────────── OUT (SS49E)   │
│                                     │
│  USB-C ─── PC (HID Gamepad + CDC)   │
└─────────────────────────────────────┘
```

Power is supplied entirely via the USB cable. No external power supply required.
