# Modifications from Original Design

## Summary of Changes

This project modifies the original GrabCAD design in the following ways:

---

### 1. Sensing Element — Reed Switch → Hall Effect (SS49E)

**Original:** GPS reed switch (normally open, 2×)  
**Modified:** SS49E linear Hall effect sensor (1×) + M6×10 neodymium magnet

**Reason:** The Hall sensor provides a continuous analog output instead of a simple on/off signal. This enables a true USB HID analog axis, dead zone tuning, hysteresis, and proper calibration. It also eliminates mechanical wear on the sensing element.

**Physical change required:**  
Mount the SS49E sensor to the fixed body plate, aligned with the magnet's direction of travel. The magnet is mounted on the horizontal crossbar of the handle. A small 3D-printed bracket (PLA or PETG) can be used to hold the sensor at the correct position and air gap (1–5 mm).

---

### 2. Electronics Integration

**Added:**  
- ESP32-S3 DevKit-C1 (microcontroller)
- USB-C cable connection
- 3 wires between sensor and ESP32 (VCC, GND, signal)
- Optional 100 nF bypass capacitor near sensor

The ESP32 can be mounted externally (not integrated into the 80×80 mm footprint) or on a small PCB attached to the extrusion profile.

---

### 3. Materials

The original design specifies the plates as CNC-machined. This project adds the following material clarifications:

| Part | Material |
|------|---------|
| Main 80×80×5 mm plates | Aluminum 6061 (CNC milled) |
| Bushings | Graphite self-lubricating bronze (no modification needed) |
| Sensor bracket | PLA or PETG (3D printed, custom) |
| Optional enclosure panels | Acrylic (laser cut or hand-cut) |

---

### 4. No Changes To

- All fastener sizes and quantities (see BOM)
- Spring specifications (M18×30 yellow mold springs)
- Bearing specifications (F688 flange bearings)
- Profile compatibility (20×40, 30×30, 40×40 extrusion)
- Handle geometry
