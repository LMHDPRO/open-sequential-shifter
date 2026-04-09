# PCB — Placeholder

This directory will contain the PCB design files once completed.

## Planned Contents

```
pcb/
├── kicad/
│   ├── rally-shifter.kicad_pro
│   ├── rally-shifter.kicad_sch
│   └── rally-shifter.kicad_pcb
├── gerbers/
│   ├── rally-shifter-F_Cu.gbr
│   ├── rally-shifter-B_Cu.gbr
│   └── ...
└── schematics.pdf
```

## Current Status

The project currently runs on a breadboard or direct wiring between the ESP32-S3 DevKit and the SS49E sensor. Only 3 wires are required (VCC, GND, signal), so a dedicated PCB is not strictly necessary but would improve reliability and aesthetics.

## Wanted Contribution

If you design a PCB for this project (KiCad preferred), please open a Pull Request.  
See [`../../CONTRIBUTING.md`](../../CONTRIBUTING.md) for guidelines.

## Minimal Wiring (No PCB)

```
ESP32-S3 DevKit-C1
    3.3V ──── SS49E VCC
    GND  ──── SS49E GND
    GPIO9 ─── SS49E OUT
```

See [`../../docs/wiring.md`](../../docs/wiring.md) for full wiring details.
