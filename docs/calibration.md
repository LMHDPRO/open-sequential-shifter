# Calibration Guide

The Hall sensor output depends on magnet position, air gap, and manufacturing tolerances.  
Calibration maps the raw ADC range to the normalized -1.0 … +1.0 axis used by the firmware.

**You must calibrate at least once after assembly** before the axis values are meaningful.

---

## Why Calibrate?

The SS49E sensor outputs a voltage that varies with magnetic field. The exact min/max ADC values depend on:

- The air gap between magnet and sensor (1–5 mm)
- Magnet strength and orientation
- Handle travel distance

Without calibration, the firmware uses default ADC reference values (512 / 2048 / 3584) which may not match your build.

---

## Calibration Using the Desktop App

1. Open **Rally Shifter Pro** (`python software/src/main.py`)
2. Connect the serial port (select your COM port and click **Connect**)
3. Navigate to the **Calibration** tab
4. Follow the 3-step wizard:

| Step | Action | What gets captured |
|------|--------|-------------------|
| Step 1 — Min | Hold shifter fully **forward** (shift-down direction) | `minVal` (full forward ADC) |
| Step 2 — Center | Hold shifter at **rest / neutral** | `centerVal` (neutral ADC) |
| Step 3 — Max | Hold shifter fully **backward** (shift-up direction) | `maxVal` (full backward ADC) |

5. Click **Apply** — the firmware stores the new calibration and updates immediately

---

## Calibration via Serial (Manual)

If you prefer to calibrate without the desktop app:

```
# Open a serial terminal at 115200 baud

# Hold shifter fully forward, then send:
CAL:1
← ACK:CAL:1

# Release to neutral, then send:
CAL:2
← ACK:CAL:2

# Hold shifter fully backward, then send:
CAL:3
← ACK:CAL:3
```

To reset calibration to firmware defaults:
```
CAL:0
← ACK:CAL:0
```

---

## Verifying Calibration

After calibration, send a STATUS query and move the shifter through its full range:

```
STATUS
← STATUS:0.0000,0.0000,0    ← at neutral, raw and axis should be near 0

# Move to full forward:
STATUS
← STATUS:-0.9800,-0.9800,0

# Move to full backward:
STATUS
← STATUS:0.9700,0.9700,0
```

If the raw values don't reach ±1.0 at the extremes, the calibration points may be too conservative — redo calibration applying more force to reach the physical end-stops.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Axis stuck near +1.0 or -1.0 | Magnet too close / wrong orientation | Increase air gap or flip magnet 180° |
| No response / axis = 0 always | Sensor not wired or pin wrong | Check wiring, verify GPIO 9 |
| Noisy signal / random shifts | No bypass cap, long wires | Add 100 nF cap near sensor |
| Inverted direction (forward = positive) | Magnet polarity reversed | Flip magnet 180° on crossbar |
| Shift events fire at unexpected positions | Dead zone or threshold needs tuning | Adjust in desktop app Config tab |

---

## Tuning Dead Zone and Thresholds

After calibration, fine-tune the signal parameters in the **Config** tab:

- **Dead zone** (`dz_low`, `dz_high`): The range around center that outputs 0 (neutral). Increase if you get phantom shifts at rest.
- **Thresholds** (`thr_down`, `thr_up`): How far the lever must travel to register a shift. Decrease for a shorter throw; increase for a longer, more deliberate action.
- **Hysteresis**: How far the lever must return toward neutral before another shift can register. Prevents double-fires on a single throw.
