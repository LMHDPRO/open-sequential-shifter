# Rally Shifter Pro — Desktop Software

Companion desktop application for the Rally Shifter Pro firmware.  
Provides live telemetry, calibration wizard, deadzone tuning, and profile management.

---

## Features

- **Live telemetry** — real-time axis position and shift event display
- **Calibration wizard** — 3-step guided calibration (min / center / max)
- **Deadzone tuning** — interactive sliders for all 5 signal parameters
- **Profile management** — save and load named configurations
- **Serial configuration** — send CONFIG and CAL commands via USB CDC
- **Dark theme** — motorsport-inspired UI (carbon / rally red / telemetry blue)

---

## Requirements

- Python 3.10 or higher
- ESP32-S3 flashed with Rally Shifter Pro firmware
- USB cable connecting the ESP32 to the PC

---

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/rally-shifter-pro.git
cd rally-shifter-pro

# Install dependencies
pip install -r software/requirements.txt

# Run
python software/src/main.py
```

---

## Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| PySide6 | ≥ 6.5 | Desktop UI framework (Qt6 bindings) |
| pygame | ≥ 2.5 | USB HID Gamepad reading |
| pyserial | ≥ 3.5 | USB CDC serial communication |

Install all at once:

```bash
pip install -r software/requirements.txt
```

---

## File Structure

```
software/
├── README.md            ← this file
├── requirements.txt
└── src/
    ├── main.py          ← entry point, QApplication setup
    ├── window.py        ← main window, navigation, layout
    ├── widgets.py       ← reusable UI components
    ├── controller.py    ← backend: HID reader, serial manager, signal processor
    └── theme.py         ← color palette and QSS stylesheet
```

---

## Architecture

```
main.py
  └── MainWindow (window.py)
        ├── NavigationBar
        ├── TelemetryView
        │     └── HIDMonitor thread (controller.py)
        │           └── pygame joystick polling ~120 Hz
        ├── ConfigView
        │     └── SerialManager (controller.py)
        │           └── CONFIG / CAL commands via CDC
        └── ProfileView
              └── ProfileManager (controller.py)
                    └── profiles.json (local file)
```

### Key Classes (controller.py)

- **`SignalProcessor`** — applies dead zone and hysteresis to raw axis values in software (mirrors firmware logic for preview)
- **`HIDMonitor`** — background thread reading the USB HID Gamepad via pygame at ~120 Hz
- **`SerialManager`** — handles CDC port connection, PING, STATUS, CONFIG, and CAL commands
- **`ProfileManager`** — loads/saves named configuration profiles to a local JSON file

---

## Notes

- `prefs.json` stores local UI preferences (e.g., last selected device image path). It is not tracked by Git.
- `profiles.json` stores named calibration/config profiles. It is also not tracked by Git.
- The HID monitor searches for devices with names containing `"rally shifter"`, `"lmhdpro"`, or `"shifter"` (case-insensitive).
