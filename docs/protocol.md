# Serial Protocol Reference

**Interface:** USB CDC (appears as a virtual COM port)  
**Baud rate:** 115200, 8N1  
**Line terminator:** `\n` (LF)

The ESP32-S3 exposes a CDC serial port simultaneously alongside the HID Gamepad interface.  
This allows real-time configuration and calibration without interrupting HID input.

---

## Commands (PC → ESP32)

### `PING`

Health check.

```
→ PING
← PONG:RallyShifter:1.0
```

---

### `STATUS`

Request current sensor state.

```
→ STATUS
← STATUS:<raw>,<axis>,<hyst_state>
```

| Field | Type | Description |
|-------|------|-------------|
| `raw` | float | Normalized raw position before dead zone (-1.0 to +1.0) |
| `axis` | float | Processed axis value after dead zone (-1.0 to +1.0) |
| `hyst_state` | int | Hysteresis state: `0` = neutral, `-1` = down locked, `+1` = up locked |

Example response:
```
STATUS:0.0312,0.0000,0
```

---

### `CONFIG:{json}`

Send a new configuration. All fields are optional — only provided fields are updated.

```
→ CONFIG:{"dz_low":-0.13,"dz_high":0.13,"thr_down":-0.62,"thr_up":0.62,"hysteresis":0.10}
← ACK:CONFIG
```

On error:
```
← ERR:JSON
```

**Full JSON schema:**

```json
{
  "dz_low":     -0.13,
  "dz_high":     0.13,
  "thr_down":   -0.62,
  "thr_up":      0.62,
  "hysteresis":  0.10
}
```

| Key | Default | Description |
|-----|---------|-------------|
| `dz_low` | -0.13 | Lower bound of dead zone |
| `dz_high` | +0.13 | Upper bound of dead zone |
| `thr_down` | -0.62 | Threshold to trigger shift-down event |
| `thr_up` | +0.62 | Threshold to trigger shift-up event |
| `hysteresis` | 0.10 | Margin above `dz_low` (or below `dz_high`) required before neutral is re-entered |

Configuration is **automatically saved to NVS** (non-volatile storage) and persists across power cycles.

---

### `CAL:<step>`

Trigger a calibration capture step. The ESP32 reads the current filtered ADC value and stores it as the calibration point for that step.

```
→ CAL:0     ← ACK:CAL:0    (reset calibration to defaults)
→ CAL:1     ← ACK:CAL:1    (capture minimum — full forward position)
→ CAL:2     ← ACK:CAL:2    (capture center — neutral / rest position)
→ CAL:3     ← ACK:CAL:3    (capture maximum — full backward position)
```

**Calibration procedure:**
1. Send `CAL:1` while holding the shifter fully forward (down shift direction)
2. Send `CAL:2` while holding the shifter at rest (neutral)
3. Send `CAL:3` while holding the shifter fully backward (up shift direction)

> Note: Calibration data is currently stored in RAM only (not persisted to NVS). Re-calibrate after power cycle or run the wizard from the desktop app.

---

### `DEFAULTS`

Reset all configuration to firmware defaults.

```
→ DEFAULTS
← ACK:DEFAULTS
```

---

## Notes

- Commands are case-sensitive
- Responses are newline-terminated
- The serial port is available as long as USB is connected, regardless of HID state
- If the ESP32 is flashing firmware, the CDC port will temporarily disconnect
