# BOM — Explained

Full bill of materials with assembly context.  
See [`bom.csv`](bom.csv) for the machine-readable version.

---

## Screws

| Part | Qty | Purpose |
|------|-----|---------|
| M3×25 | 2 | Top reinforcement screws for the handle assembly |
| M3×45 | 5 | Main plate structural reinforcement |
| M3×55 | 2 | Flange screw seats — provide fixed mounting for the ball plunger screws |
| M5×8 (hex flat head) | 4 | Handle crossbar fixing; also serve as ball plunger nut seats |
| M6×14 | 8 | Mount the main body plates to the aluminum extrusion profile |
| M6×20-M5 set screw | 1 | Grub screw — fixes the handle and acts as the spring shaft pivot |
| M8×16 | 2 | Fixed shaft screws |
| M8×40-M6 set screw | 1 | Handle rotation axis shaft (grub) |
| M8×60/80/120 (hex) | 1 | Main connecting shaft through the handle — choose length based on your handle height |
| M8×150 (spring bolt) | 1 | The central spring fixed shaft; mates with the M6 set screw on the handle |
| **M10×20 ball plunger** | **2** | **Click detent screws — critical for tactile feel and positioning. Thread carefully.** |

> ⚠️ The M10×20 ball plunger screws (highlighted in original design) are the click mechanism. Do not overtighten — they compress against the crossbar and must be adjustable for detent strength.

---

## Nuts

| Part | Qty | Purpose |
|------|-----|---------|
| M3×2.4 thin nut | 20 | General M3 fastener pairing; also used to clamp the sensor bracket structure |
| M5×4 hex nut | 1 | Handle shaft nut, pairs with M6 set screw |
| M5-8×15 extended nut | 2 | Cylindrical stainless extended nuts — pair with M5×8 screws for handle plate attachment |
| M6×5 hex nut | 1 | Fixes handle rotation shaft; pairs with M8 set screw |
| M6×8×15.5 T-nut | 8 | Aluminum profile T-nuts for 20/30/40 extrusion slot; pair with M5×8 screws |
| M8×6 hex nut | 3 | M8×150 spring shaft and handle fastener tightening |
| M8-14×5 nylon spacer | 4 | Position-limiting spacers between the handle rotation shaft and the bearings |
| M8-20×30 bronze bushing | 1 | Custom bushing — must have an M10 hole drilled through the center. Graphite self-lubricating bronze. Mates with the M10×17.3 flange nut. |
| **M10×17.3 flange nut** | **2** | **Clamping nuts for ball plunger — critical fit. These lock the M10 ball plunger screws.** |

---

## Bearings

| Part | Qty | Notes |
|------|-----|-------|
| F688 flange bearing (M8 bore) | 4 | Installed at handle rotation points. The flanged design prevents axial displacement without additional clips. |
| M8-10×12 bronze bushing | 2 | Graphite self-lubricating bronze — installed on the spring shaft. Provides smooth sliding motion and long service life with no lubrication required. |

---

## Springs

| Part | Qty | Notes |
|------|-----|-------|
| M18×30 yellow mold spring | 2 | These are standard **die/mold springs** — much stiffer and more durable than regular coil springs. The yellow color indicates medium load rating. Provides consistent return force to neutral. |

---

## Sensing Elements (Modified from Original)

The original design used a GPS reed switch (normally open). This project replaces it with:

| Part | Qty | Notes |
|------|-----|-------|
| SS49E Hall effect sensor | 1 | Linear analog output. Connects to ESP32 GPIO 9 (ADC). 3.3V supply. See [`../../docs/wiring.md`](../../docs/wiring.md). |
| M6×10 neodymium magnet | 1 | Mounted on the handle crossbar. Actuates the SS49E as the handle moves. Align magnet axis with sensor flat face. |
| Sensor bracket (3D printed) | 1 | Custom small bracket in PLA or PETG to hold the SS49E at the correct position (1–5 mm air gap from magnet). |
| 100 nF ceramic capacitor | 1 | Optional but recommended. Place near SS49E VCC/GND pins to reduce ADC noise. |

---

## Electronics

| Part | Qty | Notes |
|------|-----|-------|
| ESP32-S3 DevKit-C1 | 1 | Main microcontroller. Native USB HID + CDC. Powered via USB-C. |

---

## Structural / Manufactured Parts

| Part | Material | Notes |
|------|---------|-------|
| Main body plates (80×80×5 mm) | Aluminum 6061 CNC | Core structural plates. CNC milled. |
| Printed brackets | PLA or PETG | Non-load-bearing brackets, sensor mounts |
| Optional enclosure panels | Acrylic | Cosmetic; laser cut or hand cut |
| Aluminum extrusion profile | 6063 / generic | 20×40, 30×30, or 40×40 — user choice based on mounting needs |

---

## Sourcing Notes

- F688 bearings and M18×30 mold springs are standard and widely available (AliExpress, McMaster-Carr, local hardware)
- M8-10×12 graphite bronze bushings — search "self-lubricating bronze bushing M8" or "oilless bushing 8×10×12"
- SS49E sensors — available in lots of 5–10 on AliExpress for ~$1–2 each
- M6×10 neodymium magnets — search "N52 neodymium cylinder magnet M6×10"
- M10×20 ball plunger screws — search "ball plunger screw M10" or "spring plunger M10×20"
