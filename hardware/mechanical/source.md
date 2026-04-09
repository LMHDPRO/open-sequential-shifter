# Mechanical Design Source

## Original Design

This project is based on the following mechanical design published on GrabCAD:

**Title:** Mini Sequential Shifter and Handbrake with only 80×80×5mm in size  
**Link:** https://grabcad.com/library/mini-sequental-shifter-and-handbrake-with-only-80x80x5mm-in-size-1  
**Platform:** GrabCAD Community Library

All credit for the original mechanical design belongs to its author. This repository does not redistribute the original CAD files — please download them directly from GrabCAD.

---

## Description

A miniature version of a serial, linear handbrake simulator. The main body is designed for CNC manufacture (80×80×5 mm plates). Key mechanical features:

- L-shaped handle actuates the sensing element via a horizontal crossbar
- M8×150 screw acts as the spring fixed shaft
- Yellow mold springs (M18×30) provide return force
- F688 flange bearings at rotation points to reduce friction
- Graphite self-lubricating bronze bushings on the spring shaft
- Ball plunger screws (M10×20) provide tactile detent and click feedback
- Compatible with 20×40, 30×30, and 40×40 aluminum extrusion profiles

---

## Sensing Element — Modified from Original

The original design supports a **GPS reed switch (normally open)** as the sensing element. This project replaces it with an **SS49E linear Hall effect sensor** and an **M6×10 neodymium magnet** mounted on the crossbar.

See [`../../docs/wiring.md`](../../docs/wiring.md) for mounting and alignment details.

---

## License Note

The mechanical design is published on GrabCAD under its community terms. This project's MIT license applies only to the firmware, software, and electronics documentation. If you distribute hardware derived from this project, please also credit the original GrabCAD designer.
