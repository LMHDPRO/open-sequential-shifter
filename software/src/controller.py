"""
controller.py — Backend: lectura HID (pygame) + serial CDC + calibración
"""

import json, threading, time
import pygame
import serial
import serial.tools.list_ports
from PySide6.QtCore import QObject, Signal


class ShifterSignals(QObject):
    position_update  = Signal(float, float)   # (raw, processed)
    shift_up         = Signal()
    shift_down       = Signal()
    device_connected = Signal(str, str)        # (name, firmware_ver)
    device_lost      = Signal()
    serial_ack       = Signal(str)


signals = ShifterSignals()


# ─── Procesador de señal analógica ──────────────────────────────
class SignalProcessor:
    """
    Aplica zona muerta, histéresis y mapeo a la señal del Hall sensor.
    El shifter magnético da un valor continuo -1..+1.
    """
    def __init__(self):
        self.dz_low    = -0.13
        self.dz_high   =  0.13
        self.thr_down  = -0.62
        self.thr_up    =  0.62
        self.hysteresis = 0.10

        self._state = 0       # 0=neutral, -1=down locked, +1=up locked
        self._last_down = False
        self._last_up   = False

    def process(self, raw: float) -> tuple[float, bool, bool]:
        """
        Retorna (processed_value, shift_down_event, shift_up_event).
        processed_value = 0 si está en zona muerta.
        """
        # Aplicar zona muerta
        if self.dz_low <= raw <= self.dz_high:
            proc = 0.0
        elif raw < self.dz_low:
            proc = (raw - self.dz_low) / (abs(self.thr_down) - abs(self.dz_low))
            proc = max(-1.0, proc)
        else:
            proc = (raw - self.dz_high) / (self.thr_up - self.dz_high)
            proc = min(1.0, proc)

        # Detección de shift con histéresis
        # DOWN: cruzar thr_down hacia izquierda
        shift_down_evt = False
        shift_up_evt   = False

        if self._state == 0:
            if raw <= self.thr_down:
                self._state = -1
                shift_down_evt = True
            elif raw >= self.thr_up:
                self._state = 1
                shift_up_evt = True
        elif self._state == -1:
            # Esperar a que regrese a zona muerta + histéresis
            if raw >= self.dz_low + self.hysteresis:
                self._state = 0
        elif self._state == 1:
            if raw <= self.dz_high - self.hysteresis:
                self._state = 0

        return proc, shift_down_evt, shift_up_evt

    def update_config(self, cfg: dict):
        self.dz_low     = cfg.get("dz_low",     self.dz_low)
        self.dz_high    = cfg.get("dz_high",    self.dz_high)
        self.thr_down   = cfg.get("thr_down",   self.thr_down)
        self.thr_up     = cfg.get("thr_up",     self.thr_up)
        self.hysteresis = cfg.get("hysteresis", self.hysteresis)

    def to_dict(self) -> dict:
        return {
            "dz_low": self.dz_low, "dz_high": self.dz_high,
            "thr_down": self.thr_down, "thr_up": self.thr_up,
            "hysteresis": self.hysteresis,
        }


# ─── Monitor HID en hilo separado ───────────────────────────────
class HIDMonitor(threading.Thread):
    SEARCH_NAMES = ["rally shifter", "lmhdpro", "shifter"]

    def __init__(self, processor: SignalProcessor):
        super().__init__(daemon=True)
        self._running = True
        self._processor = processor

    def run(self):
        pygame.init()
        pygame.joystick.init()

        while self._running:
            pygame.joystick.quit()
            pygame.joystick.init()

            js = self._find_device()
            if not js:
                signals.device_lost.emit()
                time.sleep(1.5)
                continue

            js.init()
            signals.device_connected.emit(js.get_name(), "—")

            try:
                while self._running:
                    pygame.event.pump()

                    # Eje X del left stick → posición del shifter
                    # El ESP32 lo reporta en leftStick(x, 0)
                    if js.get_numaxes() > 0:
                        raw = js.get_axis(0)  # -1.0 a +1.0
                    else:
                        # Fallback: leer botones como estado binario
                        raw = 0.0
                        if js.get_numbuttons() > 0 and js.get_button(0):
                            raw = -1.0
                        if js.get_numbuttons() > 1 and js.get_button(1):
                            raw = 1.0

                    proc, evt_down, evt_up = self._processor.process(raw)
                    signals.position_update.emit(raw, proc)
                    if evt_down:
                        signals.shift_down.emit()
                    if evt_up:
                        signals.shift_up.emit()

                    pygame.time.wait(8)  # ~120 Hz

            except Exception:
                signals.device_lost.emit()
                time.sleep(0.8)

    def _find_device(self):
        for i in range(pygame.joystick.get_count()):
            js = pygame.joystick.Joystick(i)
            name = js.get_name().lower()
            if any(k in name for k in self.SEARCH_NAMES):
                return js
        return None

    def stop(self):
        self._running = False


# ─── Gestor serial CDC ───────────────────────────────────────────
class SerialManager:
    def __init__(self):
        self._port: serial.Serial | None = None
        self._lock = threading.Lock()

    @staticmethod
    def list_ports() -> list[str]:
        return [p.device for p in serial.tools.list_ports.comports()]

    def connect(self, port: str) -> bool:
        try:
            with self._lock:
                self._port = serial.Serial(port, 115200, timeout=1)
            return True
        except serial.SerialException:
            return False

    def disconnect(self):
        with self._lock:
            if self._port and self._port.is_open:
                self._port.close()
            self._port = None

    def _send(self, cmd: str) -> str | None:
        with self._lock:
            if not self._port or not self._port.is_open:
                return None
            try:
                self._port.write((cmd + "\n").encode())
                return self._port.readline().decode().strip()
            except serial.SerialException:
                return None

    def ping(self) -> str | None:
        return self._send("PING")

    def send_config(self, cfg: dict) -> bool:
        payload = json.dumps(cfg)
        resp = self._send(f"CONFIG:{payload}")
        return resp is not None and resp.startswith("ACK")

    def start_calibration_step(self, step: int) -> bool:
        resp = self._send(f"CAL:{step}")
        return resp is not None and resp.startswith("ACK")

    def request_status(self) -> str | None:
        return self._send("STATUS")


# ─── Gestor de perfiles ─────────────────────────────────────────
class ProfileManager:
    def __init__(self, path: str = "profiles.json"):
        self._path = path
        self._profiles: dict = {"Default": {}}
        self._load()

    def _load(self):
        try:
            with open(self._path, "r") as f:
                self._profiles = json.load(f)
        except FileNotFoundError:
            pass

    def _save(self):
        with open(self._path, "w") as f:
            json.dump(self._profiles, f, indent=2)

    def save_profile(self, name: str, config: dict):
        self._profiles[name] = config
        self._save()

    def load_profile(self, name: str) -> dict | None:
        return self._profiles.get(name)

    def list_profiles(self) -> list[str]:
        return list(self._profiles.keys())

    def delete_profile(self, name: str):
        self._profiles.pop(name, None)
        self._save()
