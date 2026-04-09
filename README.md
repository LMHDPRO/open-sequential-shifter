```
██████╗  █████╗ ██╗     ██╗  ██╗   ██╗    ███████╗██╗  ██╗██╗███████╗████████╗███████╗██████╗
██╔══██╗██╔══██╗██║     ██║  ╚██╗ ██╔╝    ██╔════╝██║  ██║██║██╔════╝╚══██╔══╝██╔════╝██╔══██╗
██████╔╝███████║██║     ██║   ╚████╔╝     ███████╗███████║██║█████╗     ██║   █████╗  ██████╔╝
██╔══██╗██╔══██║██║     ██║    ╚██╔╝      ╚════██║██╔══██║██║██╔══╝     ██║   ██╔══╝  ██╔══██╗
██║  ██║██║  ██║███████╗███████╗██║       ███████║██║  ██║██║██║        ██║   ███████╗██║  ██║
╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═╝       ╚══════╝╚═╝  ╚═╝╚═╝╚═╝        ╚═╝   ╚══════╝╚═╝  ╚═╝
Open DIY Sequential Shifter — ESP32-S3 · Hall Sensor · USB HID
```

![PlatformIO](https://img.shields.io/badge/PlatformIO-ESP32--S3-orange?logo=platformio)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![HID](https://img.shields.io/badge/USB-HID%20Gamepad-purple)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

**Open-source, plug-and-play USB sequential shifter with analog Hall sensing and pro-grade desktop calibration software.**

Compact mechanical design (80×80×5 mm), CNC-machined aluminum body, and a clean Python UI — assembled in minutes, no drivers required.

---

## Overview

Rally Shifter Pro is a fully open DIY sim-racing sequential shifter based on a mechanical design sourced from GrabCAD. It integrates a custom ESP32-S3 firmware exposing a native USB HID Gamepad, analog Hall effect sensing (SS49E), and a polished Python desktop application for real-time telemetry, calibration, and configuration.

> Mechanical design source: [GrabCAD — Mini Sequential Shifter and Handbrake (80×80×5 mm)](https://grabcad.com/library/mini-sequental-shifter-and-handbrake-with-only-80x80x5mm-in-size-1)  
> All credit to the original mechanical designer.

---

## Features

- **USB HID Gamepad** — plug & play, no drivers needed on Windows, Linux, or macOS
- **Analog Hall sensor (SS49E)** — true continuous sensing, no mechanical wear
- **Signal processing pipeline** — moving average filter → normalization → dead zone → hysteresis
- **On-device calibration** — 3-step wizard (min / center / max)
- **Persistent configuration** — settings saved to ESP32 NVS (survives power loss)
- **Serial CDC protocol** — bidirectional JSON config, live STATUS, PING/PONG
- **Desktop companion app** — live telemetry, deadzone tuning, calibration wizard (PySide6)
- **Compact form factor** — 80×80×5 mm main body
- **All-metal construction** — CNC aluminum 6061, bronze bushings, PLA/PETG printed parts

---

## System Architecture

```
[ Mechanical Assembly — CNC Al 6061 + Printed Parts ]
                        ↓
          [ SS49E Hall Sensor + M6x10 Neodymium Magnet ]
                        ↓
         [ ESP32-S3 — 12-bit ADC · Moving Average ]
                        ↓
          [ Normalize → Dead Zone → Hysteresis ]
                        ↓
      ┌─────────────────┴─────────────────┐
      │                                   │
[ USB HID Gamepad ]             [ USB CDC Serial ]
  leftStick axis X                CONFIG / CAL / STATUS
  Button 0 = Shift Down
  Button 1 = Shift Up
      │                                   │
      └─────────────────┬─────────────────┘
                        ↓
         [ Rally Shifter Pro — Python UI ]
           Live telemetry · Tuning · Flash
```

---

## Hardware

### Microcontroller

| Parameter | Value |
|-----------|-------|
| MCU | ESP32-S3 DevKit-C 1 |
| Framework | Arduino (PlatformIO) |
| USB | Native HID + CDC (simultaneous) |
| ADC | 12-bit (0–4095), 3.3V |
| Hall pin | GPIO 9 (ADC capable) |

### Sensor — SS49E Hall Effect

| Pin | Connection |
|-----|-----------|
| VCC | 3.3V |
| GND | GND |
| OUT | GPIO 9 (ADC) |

> Full wiring details: [`docs/wiring.md`](docs/wiring.md)

### Materials

| Part | Material |
|------|---------|
| Main body plates | CNC Aluminum 6061 |
| Bushing (M8-10×12) | Graphite self-lubricating bronze |
| Fasteners | Stainless steel |
| 3D printed brackets / covers | PLA or PETG |
| Optional enclosure panels | Acrylic |

### Bill of Materials

See [`hardware/bom/bom.csv`](hardware/bom/bom.csv) and [`hardware/bom/bom_explained.md`](hardware/bom/bom_explained.md)

---

## Firmware

Built with PlatformIO for ESP32-S3.

```bash
# Install PlatformIO (VS Code extension recommended)
# Clone and open the repo, then:

pio run                        # build
pio run --target upload        # flash
pio device monitor             # serial monitor (115200)
```

### Serial Protocol

```
PING                → PONG:RallyShifter:1.0
STATUS              → STATUS:<raw>,<axis>,<hyst_state>
CONFIG:{json}       → ACK:CONFIG  |  ERR:JSON
CAL:0..3            → ACK:CAL:<n>
DEFAULTS            → ACK:DEFAULTS
```

Full protocol: [`docs/protocol.md`](docs/protocol.md)

---

## Software (Python)

Desktop companion app — calibration, tuning, and live telemetry.

```bash
pip install -r software/requirements.txt
python software/src/main.py
```

### Stack

| Library | Purpose |
|---------|---------|
| PySide6 | Desktop UI framework |
| pygame | USB HID Gamepad reading |
| pyserial | CDC serial config/calibration |

---

## Assembly Guide

1. Print or source mechanical parts (see GrabCAD link above)
2. Machine main plates from aluminum 6061 (or order CNC)
3. Install F688 flange bearings, bronze bushings, and mold springs
4. Mount M6×10 neodymium magnet on the crossbar
5. Mount SS49E sensor aligned with magnet axis (see [`docs/wiring.md`](docs/wiring.md))
6. Wire ESP32-S3 (3 wires: VCC, GND, signal)
7. Flash firmware via PlatformIO
8. Run calibration wizard in desktop app
9. Plug in and play — recognized as USB Gamepad

---

## Repository Structure

```
rally-shifter-pro/
├── README.md
├── LICENSE
├── .gitignore
├── CONTRIBUTING.md
│
├── docs/
│   ├── images/            ← device photos, UI screenshots
│   ├── protocol.md        ← serial CDC protocol reference
│   ├── wiring.md          ← hall sensor wiring + pinout
│   ├── calibration.md     ← calibration procedure
│   └── design_notes.md    ← technical decisions
│
├── hardware/
│   ├── mechanical/
│   │   ├── source.md      ← GrabCAD credits + link
│   │   └── modifications.md
│   ├── pcb/               ← (future — schematic + gerbers)
│   └── bom/
│       ├── bom.csv
│       └── bom_explained.md
│
├── firmware/
│   ├── platformio.ini
│   ├── src/
│   │   ├── main.cpp
│   │   └── shifter.cpp
│   └── include/
│       └── shifter.h
│
└── software/
    ├── README.md
    ├── requirements.txt
    └── src/
        ├── main.py
        ├── window.py
        ├── widgets.py
        ├── controller.py
        └── theme.py
```

---

## Signal Processing

The firmware applies a 4-stage pipeline on every ADC sample:

```
ADC Read (12-bit) → Moving Average (12 samples) → Normalize (-1.0..+1.0)
        → Dead Zone removal → Hysteresis shift detection
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dz_low` | -0.13 | Dead zone lower bound |
| `dz_high` | +0.13 | Dead zone upper bound |
| `thr_down` | -0.62 | Shift-down threshold |
| `thr_up` | +0.62 | Shift-up threshold |
| `hysteresis` | 0.10 | Return-to-neutral margin |

All values are tunable live via the desktop app and persisted to NVS.

---

## License

MIT License — see [`LICENSE`](LICENSE)

This project uses and credits the mechanical design published on GrabCAD. All firmware, electronics, and software are original work released under MIT.

---

## Credits

Mechanical design: [GrabCAD contributor](https://grabcad.com/library/mini-sequental-shifter-and-handbrake-with-only-80x80x5mm-in-size-1)

| Role | Name |
|------|------|
| Electronics, Firmware & Software | José Pardiñaz |
| Contributor | Álvaro Martínez |
| Contributor | Natalia McDonald |
| Contributor | Alberto Negrete |

Made with ☕ in Mérida, Yucatán, MX

---

## Disclaimer

DIY project. No warranty expressed or implied. Build and use at your own risk.
