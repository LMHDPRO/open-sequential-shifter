# Contributing to Rally Shifter Pro

Thanks for your interest in contributing! This is an open DIY project — improvements to firmware, software, hardware documentation, and the BOM are all welcome.

## How to Contribute

1. **Fork** the repository
2. Create a **feature branch** (`git checkout -b feature/my-improvement`)
3. **Commit** your changes with a clear message
4. Open a **Pull Request** describing what you changed and why

## What We Welcome

- Firmware improvements (signal processing, new features, power savings)
- Software bug fixes or UI enhancements
- PCB schematic and gerber files (this is currently a placeholder!)
- Wiring diagrams and photos
- BOM corrections or alternative components
- Translation / documentation improvements

## Code Style

**Firmware (C++):**
- Follow the existing naming conventions (`camelCase` for variables, `PascalCase` for classes)
- Comment non-obvious logic
- Keep `loop()` lean — heavy processing belongs in `ShifterController`

**Python:**
- PEP8 compliance
- Docstrings on classes and public methods
- Keep UI logic in `window.py` / `widgets.py`, backend in `controller.py`

## Reporting Issues

Open a GitHub Issue with:
- Your hardware setup (ESP32-S3 board variant, sensor, OS)
- Steps to reproduce
- Expected vs actual behavior
- Serial monitor output if firmware-related

## PCB Contributions (Wanted!)

This project currently lacks a proper PCB schematic. If you design one (KiCad preferred), please open a PR with files in `hardware/pcb/kicad/` and a matching schematic PDF.

## License

By contributing, you agree your contributions will be licensed under the MIT License.
