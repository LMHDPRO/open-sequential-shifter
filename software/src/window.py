"""
window.py — Rally Shifter Pro  v2
Fixes: Nav Profiles/Settings functional, Connection panel redesigned,
       firmware flash tab (esptool), look-and-feel premium throughout.
"""

import os, json, subprocess, threading
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
    QFrame, QSizePolicy, QInputDialog, QStatusBar, QTabWidget,
    QFileDialog, QStackedWidget, QProgressBar, QCheckBox, QScrollArea
)
from PySide6.QtCore import Qt, QTimer, Signal, QObject
from PySide6.QtGui import QFont, QPixmap

import theme as T
from theme import QSS
from widgets import DeviceCard, PositionBar, ShiftIndicator, AnalogReadout
from controller import SignalProcessor, HIDMonitor, SerialManager, ProfileManager, signals

ASSETS_DIR  = os.path.join(os.path.dirname(__file__), "assets")
SHIFTER_IMG = os.path.join(ASSETS_DIR, "shifter_design.png")
PREFS_FILE  = os.path.join(os.path.dirname(__file__), "prefs.json")


def _load_prefs() -> dict:
    try:
        with open(PREFS_FILE) as f: return json.load(f)
    except Exception: return {}

def _save_prefs(d: dict):
    with open(PREFS_FILE, "w") as f: json.dump(d, f, indent=2)


# ────────────────────────────────────────────────────────────────
#  Helpers de UI
# ────────────────────────────────────────────────────────────────
def _section(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setStyleSheet(f"""
        color: {T.TEXT_SEC}; font-size: 9px; font-weight: 700;
        letter-spacing: 2.5px; padding: 0;
    """)
    return lbl

def _divider() -> QFrame:
    f = QFrame(); f.setFrameShape(QFrame.HLine); f.setFixedHeight(1)
    f.setStyleSheet(f"background: {T.BORDER}; border: none;")
    return f

def _card_widget(parent=None) -> QWidget:
    """Panel elevado con borde redondeado."""
    w = QWidget(parent)
    w.setStyleSheet(f"""
        QWidget {{
            background-color: {T.ELEVATED};
            border: 1px solid {T.BORDER};
            border-radius: 10px;
        }}
    """)
    return w

def _row_info(layout, key: str, val: str) -> QLabel:
    row = QHBoxLayout(); row.setSpacing(0)
    k = QLabel(key); k.setFixedWidth(160)
    k.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px; border:none; background:transparent;")
    v = QLabel(val)
    v.setStyleSheet(f"color:{T.TEXT_PRI}; font-size:12px; border:none; background:transparent;")
    row.addWidget(k); row.addWidget(v); row.addStretch()
    layout.addLayout(row)
    return v


# ────────────────────────────────────────────────────────────────
#  NavBar
# ────────────────────────────────────────────────────────────────
class NavBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(T.NAV_H)
        self.setStyleSheet(f"background-color:{T.NAV_BG}; border-bottom:1px solid {T.BORDER};")

    def build(self, btns: list, right_widget):
        hl = QHBoxLayout(self)
        hl.setContentsMargins(20, 0, 16, 0)
        hl.setSpacing(0)
        brand = QLabel("RALLY SHIFTER PRO")
        brand.setStyleSheet(f"font-size:14px; font-weight:700; color:{T.TEXT_PRI}; "
                            f"letter-spacing:3px; padding-right:28px;")
        hl.addWidget(brand)
        for b in btns: hl.addWidget(b)
        hl.addStretch()
        hl.addWidget(right_widget)


# ────────────────────────────────────────────────────────────────
#  DevicesPage  (landing)
# ────────────────────────────────────────────────────────────────
class DevicesPage(QWidget):
    def __init__(self, card: DeviceCard, on_open, parent=None):
        super().__init__(parent)
        vl = QVBoxLayout(self)
        vl.setContentsMargins(36, 28, 36, 28)
        vl.setSpacing(22)

        hdr = QHBoxLayout()
        lbl = QLabel("Devices")
        lbl.setStyleSheet(f"font-size:20px; font-weight:700; color:{T.TEXT_PRI};")
        hdr.addWidget(lbl); hdr.addStretch()
        vl.addLayout(hdr)

        grid = QHBoxLayout(); grid.setSpacing(20); grid.setAlignment(Qt.AlignLeft)
        card.mousePressEvent = lambda e: on_open()
        grid.addWidget(card)
        grid.addStretch()
        vl.addLayout(grid)
        vl.addStretch()


# ────────────────────────────────────────────────────────────────
#  ProfilesPage
# ────────────────────────────────────────────────────────────────
class ProfilesPage(QWidget):
    def __init__(self, profiles: ProfileManager, get_config_fn, set_config_fn, parent=None):
        super().__init__(parent)
        self._profiles   = profiles
        self._get_config = get_config_fn
        self._set_config = set_config_fn

        vl = QVBoxLayout(self)
        vl.setContentsMargins(36, 28, 36, 28)
        vl.setSpacing(20)

        hdr = QLabel("Profiles")
        hdr.setStyleSheet(f"font-size:20px; font-weight:700; color:{T.TEXT_PRI};")
        vl.addWidget(hdr)

        sub = QLabel("Save and restore dead zone / threshold configurations per vehicle or driving style.")
        sub.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px;")
        sub.setWordWrap(True)
        vl.addWidget(sub)

        # Card
        card = _card_widget()
        cv = QVBoxLayout(card)
        cv.setContentsMargins(20, 20, 20, 20); cv.setSpacing(12)

        # Combo
        combo_row = QHBoxLayout(); combo_row.setSpacing(10)
        self._combo = QComboBox()
        self._combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._combo.setMinimumHeight(34)
        combo_row.addWidget(self._combo)
        cv.addLayout(combo_row)

        cv.addWidget(_divider())

        # Botones
        btn_row = QHBoxLayout(); btn_row.setSpacing(10)
        self._btn_save   = QPushButton("  Save current")
        self._btn_load   = QPushButton("  Load")
        self._btn_export = QPushButton("  Export JSON")
        self._btn_import = QPushButton("  Import JSON")
        self._btn_delete = QPushButton("  Delete")

        for b in (self._btn_save, self._btn_load, self._btn_export,
                  self._btn_import, self._btn_delete):
            b.setMinimumHeight(36)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn_row.addWidget(b)
        cv.addLayout(btn_row)

        self._lbl_feedback = QLabel("")
        self._lbl_feedback.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:11px; "
                                         f"background:transparent; border:none;")
        cv.addWidget(self._lbl_feedback)
        vl.addWidget(card)
        vl.addStretch()

        self._btn_save.clicked.connect(self._save)
        self._btn_load.clicked.connect(self._load)
        self._btn_export.clicked.connect(self._export)
        self._btn_import.clicked.connect(self._import_json)
        self._btn_delete.clicked.connect(self._delete)
        self.refresh()

    def refresh(self):
        self._combo.clear()
        self._combo.addItems(self._profiles.list_profiles())

    def _save(self):
        name, ok = QInputDialog.getText(self, "Save Profile", "Profile name:")
        if ok and name.strip():
            self._profiles.save_profile(name.strip(), self._get_config())
            self.refresh()
            self._combo.setCurrentText(name.strip())
            self._feedback(f"Profile '{name.strip()}' saved.", T.GREEN)

    def _load(self):
        name = self._combo.currentText()
        cfg  = self._profiles.load_profile(name)
        if cfg:
            self._set_config(cfg)
            self._feedback(f"Profile '{name}' loaded.", T.GREEN)

    def _export(self):
        name = self._combo.currentText()
        cfg  = self._profiles.load_profile(name)
        if not cfg: return
        path, _ = QFileDialog.getSaveFileName(self, "Export Profile", f"{name}.json",
                                              "JSON (*.json)")
        if path:
            with open(path, "w") as f: json.dump(cfg, f, indent=2)
            self._feedback(f"Exported to {os.path.basename(path)}", T.GREEN)

    def _import_json(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import Profile", "", "JSON (*.json)")
        if not path: return
        try:
            with open(path) as f: cfg = json.load(f)
            name = os.path.splitext(os.path.basename(path))[0]
            self._profiles.save_profile(name, cfg)
            self.refresh(); self._combo.setCurrentText(name)
            self._feedback(f"Imported '{name}'.", T.GREEN)
        except Exception as e:
            self._feedback(f"Import error: {e}", T.RED)

    def _delete(self):
        name = self._combo.currentText()
        if name:
            self._profiles.delete_profile(name)
            self.refresh()
            self._feedback(f"Profile '{name}' deleted.", T.AMBER)

    def _feedback(self, msg, col):
        self._lbl_feedback.setText(msg)
        self._lbl_feedback.setStyleSheet(
            f"color:{col}; font-size:11px; background:transparent; border:none;")
        QTimer.singleShot(4000, lambda: self._lbl_feedback.setText(""))


# ────────────────────────────────────────────────────────────────
#  SettingsPage
# ────────────────────────────────────────────────────────────────
class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._prefs = _load_prefs()

        vl = QVBoxLayout(self)
        vl.setContentsMargins(36, 28, 36, 28)
        vl.setSpacing(20)

        hdr = QLabel("Settings")
        hdr.setStyleSheet(f"font-size:20px; font-weight:700; color:{T.TEXT_PRI};")
        vl.addWidget(hdr)

        # ── App settings card ──────────────────────────────
        app_card = _card_widget()
        av = QVBoxLayout(app_card)
        av.setContentsMargins(20, 18, 20, 18); av.setSpacing(14)
        av.addWidget(_section("Application"))

        self._chk_start_min = self._setting_row(av,
            "Start minimized", "Launch app to system tray on startup")
        self._chk_remember_port = self._setting_row(av,
            "Remember serial port", "Auto-connect to last used port on startup")
        self._chk_auto_calibrate = self._setting_row(av,
            "Auto-apply profiles", "Apply last profile when device connects")
        vl.addWidget(app_card)

        # ── HID polling card ───────────────────────────────
        hid_card = _card_widget()
        hv = QVBoxLayout(hid_card)
        hv.setContentsMargins(20, 18, 20, 18); hv.setSpacing(14)
        hv.addWidget(_section("HID Polling"))

        poll_row = QHBoxLayout(); poll_row.setSpacing(10)
        lbl_poll = QLabel("Polling rate")
        lbl_poll.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:13px; border:none; background:transparent;")
        lbl_poll.setFixedWidth(200)
        self._combo_poll = QComboBox()
        self._combo_poll.addItems(["125 Hz  (8 ms)", "250 Hz  (4 ms)",
                                   "500 Hz  (2 ms)", "1000 Hz  (1 ms)"])
        self._combo_poll.setCurrentIndex(2)
        self._combo_poll.setFixedWidth(180)
        poll_row.addWidget(lbl_poll); poll_row.addWidget(self._combo_poll); poll_row.addStretch()
        hv.addLayout(poll_row)
        vl.addWidget(hid_card)

        # ── Save ──────────────────────────────────────────
        btn_save = QPushButton("Save settings")
        btn_save.setObjectName("btn_accent")
        btn_save.setFixedWidth(160); btn_save.setMinimumHeight(36)
        btn_save.clicked.connect(self._save)
        self._lbl_fb = QLabel("")
        self._lbl_fb.setStyleSheet(f"color:{T.GREEN}; font-size:11px;")
        rl = QHBoxLayout(); rl.addWidget(btn_save); rl.addWidget(self._lbl_fb); rl.addStretch()
        vl.addLayout(rl)
        vl.addStretch()

        self._load_values()

    def _setting_row(self, layout, title: str, desc: str) -> QCheckBox:
        row = QHBoxLayout(); row.setSpacing(12)
        chk = QCheckBox()
        chk.setStyleSheet("""
            QCheckBox::indicator { width:18px; height:18px; border-radius:4px; }
            QCheckBox::indicator:unchecked { background:#252530; border:1px solid #3a3a48; }
            QCheckBox::indicator:checked   { background:#d94f2b; border:1px solid #f06040; }
        """)
        txt = QWidget()
        txt.setStyleSheet("background:transparent; border:none;")
        tv = QVBoxLayout(txt); tv.setContentsMargins(0,0,0,0); tv.setSpacing(1)
        t1 = QLabel(title)
        t1.setStyleSheet(f"color:{T.TEXT_PRI}; font-size:13px; background:transparent; border:none;")
        t2 = QLabel(desc)
        t2.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:11px; background:transparent; border:none;")
        tv.addWidget(t1); tv.addWidget(t2)
        row.addWidget(chk); row.addWidget(txt, 1); row.addStretch()
        layout.addLayout(row)
        return chk

    def _load_values(self):
        self._chk_start_min.setChecked(self._prefs.get("start_minimized", False))
        self._chk_remember_port.setChecked(self._prefs.get("remember_port", True))
        self._chk_auto_calibrate.setChecked(self._prefs.get("auto_apply_profile", False))

    def _save(self):
        self._prefs["start_minimized"]   = self._chk_start_min.isChecked()
        self._prefs["remember_port"]     = self._chk_remember_port.isChecked()
        self._prefs["auto_apply_profile"]= self._chk_auto_calibrate.isChecked()
        _save_prefs(self._prefs)
        self._lbl_fb.setText("Settings saved ✓")
        QTimer.singleShot(3000, lambda: self._lbl_fb.setText(""))


# ────────────────────────────────────────────────────────────────
#  ConfigPage  (tabs per device)
# ────────────────────────────────────────────────────────────────
class FirmwareFlashSignals(QObject):
    log    = Signal(str)
    done   = Signal(bool)   # True=ok
    progress = Signal(int)


class ConfigPage(QWidget):
    def __init__(self, card: DeviceCard, processor: SignalProcessor,
                 serial_mgr: SerialManager, profiles: ProfileManager,
                 on_back, parent=None):
        super().__init__(parent)
        self._processor  = processor
        self._serial     = serial_mgr
        self._profiles   = profiles
        self._card       = card
        self._shift_count = 0

        vl = QVBoxLayout(self)
        vl.setContentsMargins(24, 14, 24, 14)
        vl.setSpacing(12)
        vl.addWidget(self._build_header(on_back))
        vl.addWidget(self._build_tabs(), stretch=1)

    # ── Sub-header ─────────────────────────────────────────
    def _build_header(self, on_back) -> QWidget:
        w = QWidget()
        w.setStyleSheet(f"background:transparent;")
        hl = QHBoxLayout(w)
        hl.setContentsMargins(0, 0, 0, 0); hl.setSpacing(14)

        btn_back = QPushButton("← Devices")
        btn_back.setObjectName("btn_back")
        btn_back.setFixedWidth(110)
        btn_back.clicked.connect(on_back)

        dev_name = QLabel("RALLY SHIFTER")
        dev_name.setStyleSheet(
            f"font-size:18px; font-weight:700; color:{T.TEXT_PRI}; letter-spacing:2px;")

        self.tag_protocol = QLabel("USB HID")
        self.tag_protocol.setObjectName("tag_blue")

        self.tag_status = QLabel("NO DEVICE")
        self.tag_status.setObjectName("tag")

        btn_img = QPushButton("⬆  Import device image")
        btn_img.setFixedWidth(188)
        btn_img.clicked.connect(self._import_image)

        hl.addWidget(btn_back)
        hl.addWidget(dev_name)
        hl.addWidget(self.tag_protocol)
        hl.addWidget(self.tag_status)
        hl.addStretch()
        hl.addWidget(btn_img)
        return w

    def _import_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Import device image", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if path:
            self._card.set_image(path)
            prefs = _load_prefs(); prefs["device_image"] = path; _save_prefs(prefs)

    # ── Tabs ───────────────────────────────────────────────
    def _build_tabs(self) -> QTabWidget:
        self.tabs = QTabWidget()
        self.tabs.addTab(self._tab_overview(),    "  Overview  ")
        self.tabs.addTab(self._tab_deadzone(),    "  Dead Zone  ")
        self.tabs.addTab(self._tab_calibration(), "  Calibration  ")
        self.tabs.addTab(self._tab_firmware(),    "  Firmware  ")
        self.tabs.addTab(self._tab_about(),       "  About  ")
        return self.tabs

    # ── Tab: Overview ───────────────────────────────────────
    def _tab_overview(self) -> QWidget:
        w = QWidget(); vl = QVBoxLayout(w)
        vl.setContentsMargins(18, 18, 18, 18); vl.setSpacing(12)

        pos_gb = QGroupBox("Live Position")
        pv = QVBoxLayout(pos_gb)
        pv.setContentsMargins(16, 16, 16, 12); pv.setSpacing(6)
        self.position_bar = PositionBar()
        self.position_bar.setMinimumHeight(106)
        pv.addWidget(self.position_bar)
        hint = QLabel("Drag the dashed threshold markers or the solid dead zone handles directly on the bar")
        hint.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:10px;")
        hint.setAlignment(Qt.AlignCenter)
        pv.addWidget(hint)
        vl.addWidget(pos_gb)

        row = QHBoxLayout(); row.setSpacing(12)

        ev_gb = QGroupBox("Shift Events")
        ev_h  = QHBoxLayout(ev_gb)
        ev_h.setContentsMargins(24, 16, 24, 16)
        self.ind_down = ShiftIndicator("down")
        self.ind_up   = ShiftIndicator("up")
        btn_rst = QPushButton("Reset")
        btn_rst.setFixedWidth(76)
        btn_rst.clicked.connect(lambda: (self.ind_down.reset_count(), self.ind_up.reset_count()))
        ev_h.addWidget(self.ind_down); ev_h.addStretch()
        ev_h.addWidget(btn_rst); ev_h.addStretch()
        ev_h.addWidget(self.ind_up)

        val_gb = QGroupBox("Analog Values")
        vv = QVBoxLayout(val_gb)
        vv.setContentsMargins(16, 16, 16, 16)
        self.readout = AnalogReadout()
        vv.addWidget(self.readout)
        val_gb.setFixedWidth(260)

        row.addWidget(ev_gb, stretch=1); row.addWidget(val_gb)
        vl.addLayout(row); vl.addStretch()
        return w

    # ── Tab: Dead Zone ──────────────────────────────────────
    def _tab_deadzone(self) -> QWidget:
        w = QWidget(); vl = QVBoxLayout(w)
        vl.setContentsMargins(28, 22, 28, 22); vl.setSpacing(18)

        desc = QLabel(
            "Set the dead zone around center and the shift trigger thresholds.\n"
            "You can also drag the handles directly on the bar in the Overview tab.")
        desc.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px; line-height:1.5;")
        desc.setWordWrap(True)
        vl.addWidget(desc)

        card = _card_widget()
        gv = QVBoxLayout(card)
        gv.setContentsMargins(22, 20, 22, 20); gv.setSpacing(14)

        def spin_row(lo, hi, val, label, unit=""):
            row = QHBoxLayout(); row.setSpacing(0)
            lbl = QLabel(label); lbl.setFixedWidth(220)
            lbl.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:13px; background:transparent; border:none;")
            s = QDoubleSpinBox(); s.setRange(lo, hi); s.setValue(val)
            s.setDecimals(2); s.setSingleStep(0.01)
            s.setFixedWidth(110); s.setMinimumHeight(32)
            if unit: s.setSuffix(f"  {unit}")
            row.addWidget(lbl); row.addWidget(s); row.addStretch()
            gv.addLayout(row)
            return s

        self.sp_dz_low   = spin_row(-0.50,  0.00, -0.13, "Dead zone  —  low boundary")
        self.sp_dz_high  = spin_row( 0.00,  0.50,  0.13, "Dead zone  —  high boundary")
        gv.addWidget(_divider())
        self.sp_thr_down = spin_row(-1.00, -0.10, -0.62, "Shift threshold  ↓  (FWD)")
        self.sp_thr_up   = spin_row( 0.10,  1.00,  0.62, "Shift threshold  ↑  (BWD)")
        gv.addWidget(_divider())
        self.sp_hyst     = spin_row( 0.01,  0.30,  0.10, "Hysteresis  (return gap)")

        vl.addWidget(card)

        btns = QHBoxLayout(); btns.setSpacing(10)
        self.btn_apply_dz = QPushButton("Apply to device")
        self.btn_apply_dz.setObjectName("btn_accent")
        self.btn_apply_dz.setFixedWidth(170); self.btn_apply_dz.setMinimumHeight(36)
        self.btn_apply_dz.clicked.connect(self._apply_config)
        btn_rst_dz = QPushButton("Reset defaults")
        btn_rst_dz.setFixedWidth(150); btn_rst_dz.setMinimumHeight(36)
        btn_rst_dz.clicked.connect(self._reset_dz)
        self.lbl_dz_fb = QLabel("")
        self.lbl_dz_fb.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:11px;")
        btns.addWidget(self.btn_apply_dz); btns.addWidget(btn_rst_dz)
        btns.addSpacing(16); btns.addWidget(self.lbl_dz_fb); btns.addStretch()
        vl.addLayout(btns); vl.addStretch()

        for sp in (self.sp_dz_low, self.sp_dz_high, self.sp_thr_down,
                   self.sp_thr_up, self.sp_hyst):
            sp.valueChanged.connect(self._sync_bar)
        return w

    def _reset_dz(self):
        self.sp_dz_low.setValue(-0.13); self.sp_dz_high.setValue(0.13)
        self.sp_thr_down.setValue(-0.62); self.sp_thr_up.setValue(0.62)
        self.sp_hyst.setValue(0.10)

    def _apply_config(self):
        cfg = self._get_dz_cfg()
        ok  = self._serial.send_config(cfg)
        msg = "Applied to device ✓" if ok else "Applied locally  (serial not connected)"
        col = T.GREEN if ok else T.AMBER
        self.lbl_dz_fb.setText(msg)
        self.lbl_dz_fb.setStyleSheet(f"color:{col}; font-size:11px;")
        QTimer.singleShot(4000, lambda: self.lbl_dz_fb.setText(""))

    def _get_dz_cfg(self) -> dict:
        return {
            "dz_low":    self.sp_dz_low.value(),  "dz_high":   self.sp_dz_high.value(),
            "thr_down":  self.sp_thr_down.value(), "thr_up":    self.sp_thr_up.value(),
            "hysteresis": self.sp_hyst.value(),
        }

    def _sync_bar(self):
        self.position_bar.set_config(self._get_dz_cfg())
        self._processor.update_config(self._get_dz_cfg())

    # ── Tab: Calibration ────────────────────────────────────
    def _tab_calibration(self) -> QWidget:
        w = QWidget(); vl = QVBoxLayout(w)
        vl.setContentsMargins(28, 22, 28, 22); vl.setSpacing(18)

        desc = QLabel(
            "3-step Hall sensor calibration. This maps your magnet's physical travel range to "
            "the normalized −1.0 … +1.0 axis. Only needed once per installation.")
        desc.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px;")
        desc.setWordWrap(True); vl.addWidget(desc)

        self.lbl_cal = QLabel("Connect device via USB before calibrating.")
        self.lbl_cal.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px;")
        self.lbl_cal.setWordWrap(True); vl.addWidget(self.lbl_cal)

        steps = [
            ("1", "Full Forward",   "Push lever to maximum FWD position and hold"),
            ("2", "Neutral / Center","Release lever — let spring return to center"),
            ("3", "Full Backward",  "Push lever to maximum BWD position and hold"),
        ]
        self._cal_btns = []
        steps_card = _card_widget()
        sv = QVBoxLayout(steps_card)
        sv.setContentsMargins(20, 18, 20, 18); sv.setSpacing(10)
        for n, title, hint in steps:
            row = QHBoxLayout(); row.setSpacing(14)
            badge = QLabel(n)
            badge.setFixedSize(28, 28)
            badge.setAlignment(Qt.AlignCenter)
            badge.setStyleSheet(f"""
                background:{T.RED_DARK}; color:{T.RED_BRIGHT};
                border:1px solid {T.RED}; border-radius:14px;
                font-weight:700; font-size:12px; background-color:{T.RED_DARK};
            """)
            btn = QPushButton(f"  {title}")
            btn.setMinimumHeight(36); btn.setFixedWidth(200)
            btn.setEnabled(False)
            btn.clicked.connect(lambda _, x=int(n): self._cal_step(x))
            lbl = QLabel(hint)
            lbl.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:11px; background:transparent; border:none;")
            self._cal_btns.append(btn)
            row.addWidget(badge); row.addWidget(btn); row.addWidget(lbl); row.addStretch()
            sv.addLayout(row)
        vl.addWidget(steps_card)

        btns = QHBoxLayout(); btns.setSpacing(10)
        btn_start = QPushButton("▶   Begin calibration")
        btn_start.setMinimumHeight(36); btn_start.setFixedWidth(180)
        btn_start.clicked.connect(self._start_cal)
        btn_rst = QPushButton("↺   Factory reset")
        btn_rst.setMinimumHeight(36); btn_rst.setFixedWidth(150)
        btn_rst.clicked.connect(self._reset_cal)
        btns.addWidget(btn_start); btns.addWidget(btn_rst); btns.addStretch()
        vl.addLayout(btns); vl.addStretch()
        return w

    def _start_cal(self):
        for b in self._cal_btns: b.setEnabled(True)
        self.lbl_cal.setText("Follow each step. Hold lever steady for ~1 s, then press the button.")
        self.lbl_cal.setStyleSheet(f"color:{T.TEXT_PRI}; font-size:12px;")

    def _cal_step(self, n):
        self._serial.start_calibration_step(n)
        self.lbl_cal.setText(f"Step {n}/3 recorded ✓" if n < 3 else
                             "Calibration complete ✓  —  device is ready.")
        col = T.TEXT_PRI if n < 3 else T.GREEN
        self.lbl_cal.setStyleSheet(f"color:{col}; font-size:12px;")

    def _reset_cal(self):
        self._serial.start_calibration_step(0)
        self.lbl_cal.setText("Calibration reset to factory defaults.")
        self.lbl_cal.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:12px;")

    # ── Tab: Firmware ───────────────────────────────────────
    def _tab_firmware(self) -> QWidget:
        w = QWidget(); vl = QVBoxLayout(w)
        vl.setContentsMargins(28, 22, 28, 22); vl.setSpacing(18)

        # ── Device info card ──────────────────────────────
        info_card = _card_widget()
        iv = QVBoxLayout(info_card)
        iv.setContentsMargins(20, 18, 20, 18); iv.setSpacing(8)
        iv.addWidget(_section("Device info"))
        self.fw_name_lbl  = _row_info(iv, "Device",          "Rally Shifter  (ESP32-S3)")
        self.fw_ver_lbl   = _row_info(iv, "Firmware version", "—")
        self.fw_port_lbl  = _row_info(iv, "HID status",       "Not connected")
        vl.addWidget(info_card)

        # ── Connection (serial) ───────────────────────────
        conn_card = _card_widget()
        cv = QVBoxLayout(conn_card)
        cv.setContentsMargins(20, 18, 20, 18); cv.setSpacing(10)
        cv.addWidget(_section("Serial connection  (for firmware flash)"))

        note = QLabel("The game controller works without serial. "
                      "Serial is only needed for firmware flashing and config push.")
        note.setStyleSheet(f"color:{T.TEXT_SEC}; font-size:11px; background:transparent; border:none;")
        note.setWordWrap(True)
        cv.addWidget(note)

        port_row = QHBoxLayout(); port_row.setSpacing(8)
        lbl_p = QLabel("Port")
        lbl_p.setFixedWidth(40)
        lbl_p.setStyleSheet(f"color:{T.TEXT_SEC}; background:transparent; border:none;")
        self.port_combo = QComboBox()
        self.port_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.port_combo.setMinimumHeight(32)
        btn_ref = QPushButton("↻")
        btn_ref.setFixedSize(34, 32)
        btn_ref.clicked.connect(self._refresh_ports)
        port_row.addWidget(lbl_p); port_row.addWidget(self.port_combo); port_row.addWidget(btn_ref)
        cv.addLayout(port_row)

        self.btn_serial = QPushButton("Connect serial")
        self.btn_serial.setCheckable(True)
        self.btn_serial.setMinimumHeight(34)
        self.btn_serial.setFixedWidth(180)
        self.btn_serial.toggled.connect(self._toggle_serial)
        self.btn_serial.setStyleSheet(f"""
            QPushButton {{
                background:{T.GREEN_DARK}; border:1px solid {T.GREEN};
                border-radius:7px; color:#90f0b0; font-weight:600;
            }}
            QPushButton:hover {{ background:#1a3a22; }}
            QPushButton:checked {{
                background:{T.ELEVATED}; border:1px solid {T.RED};
                color:#f8a0a0;
            }}
        """)
        self.lbl_serial = QLabel("Not connected")
        self.lbl_serial.setStyleSheet(
            f"color:{T.AMBER}; font-size:11px; background:transparent; border:none;")

        sl = QHBoxLayout(); sl.setSpacing(12)
        sl.addWidget(self.btn_serial); sl.addWidget(self.lbl_serial); sl.addStretch()
        cv.addLayout(sl)
        vl.addWidget(conn_card)

        # ── Firmware flash card ───────────────────────────
        flash_card = _card_widget()
        fv = QVBoxLayout(flash_card)
        fv.setContentsMargins(20, 18, 20, 18); fv.setSpacing(12)
        fv.addWidget(_section("Flash firmware  (.bin)"))

        desc_fw = QLabel(
            "Select a compiled .bin file to flash via esptool.\n"
            "Make sure the device is in the correct COM port before flashing.")
        desc_fw.setStyleSheet(
            f"color:{T.TEXT_SEC}; font-size:11px; background:transparent; border:none;")
        desc_fw.setWordWrap(True)
        fv.addWidget(desc_fw)

        file_row = QHBoxLayout(); file_row.setSpacing(8)
        self.lbl_bin = QLabel("No file selected")
        self.lbl_bin.setStyleSheet(
            f"color:{T.TEXT_SEC}; font-size:12px; background:transparent; border:none;")
        self.lbl_bin.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_browse = QPushButton("Browse .bin …")
        btn_browse.setFixedWidth(130); btn_browse.setMinimumHeight(32)
        btn_browse.clicked.connect(self._browse_bin)
        file_row.addWidget(self.lbl_bin); file_row.addWidget(btn_browse)
        fv.addLayout(file_row)

        # Opciones
        opt_row = QHBoxLayout(); opt_row.setSpacing(16)
        self.chk_erase = QCheckBox("Erase flash before write")
        self.chk_erase.setStyleSheet("""
            QCheckBox { color:#a0a0b8; font-size:11px; background:transparent; border:none; }
            QCheckBox::indicator { width:16px; height:16px; border-radius:3px; }
            QCheckBox::indicator:unchecked { background:#252530; border:1px solid #3a3a48; }
            QCheckBox::indicator:checked   { background:#d94f2b; border:1px solid #f06040; }
        """)
        self.chk_reset = QCheckBox("Reset device after flash")
        self.chk_reset.setChecked(True)
        self.chk_reset.setStyleSheet(self.chk_erase.styleSheet())
        opt_row.addWidget(self.chk_erase); opt_row.addWidget(self.chk_reset); opt_row.addStretch()
        fv.addLayout(opt_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100); self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background:{T.BORDER}; border:none; border-radius:3px;
            }}
            QProgressBar::chunk {{
                background:{T.RED}; border-radius:3px;
            }}
        """)
        self.progress_bar.setVisible(False)
        fv.addWidget(self.progress_bar)

        flash_btn_row = QHBoxLayout(); flash_btn_row.setSpacing(10)
        self.btn_flash = QPushButton("⚡  Flash firmware")
        self.btn_flash.setObjectName("btn_accent")
        self.btn_flash.setFixedWidth(170); self.btn_flash.setMinimumHeight(38)
        self.btn_flash.clicked.connect(self._flash)
        self.lbl_flash_fb = QLabel("")
        self.lbl_flash_fb.setStyleSheet(
            f"color:{T.TEXT_SEC}; font-size:11px; background:transparent; border:none;")
        self.lbl_flash_fb.setWordWrap(True)
        flash_btn_row.addWidget(self.btn_flash)
        flash_btn_row.addSpacing(12)
        flash_btn_row.addWidget(self.lbl_flash_fb, 1)
        fv.addLayout(flash_btn_row)

        # Log
        self.flash_log = QLabel("")
        self.flash_log.setStyleSheet(f"""
            background:{T.SURFACE}; border:1px solid {T.BORDER}; border-radius:6px;
            color:{T.TEXT_SEC}; font-size:10px; font-family:'Consolas','Courier New',monospace;
            padding:8px;
        """)
        self.flash_log.setWordWrap(True)
        self.flash_log.setMinimumHeight(60)
        self.flash_log.setVisible(False)
        fv.addWidget(self.flash_log)
        vl.addWidget(flash_card)
        vl.addStretch()

        self._bin_path = ""
        self._fw_signals = FirmwareFlashSignals()
        self._fw_signals.log.connect(self._on_flash_log)
        self._fw_signals.done.connect(self._on_flash_done)
        self._fw_signals.progress.connect(self.progress_bar.setValue)

        self._refresh_ports()
        return w

    def _refresh_ports(self):
        self.port_combo.clear()
        self.port_combo.addItems(SerialManager.list_ports())

    def _toggle_serial(self, checked):
        port = self.port_combo.currentText()
        if checked:
            if self._serial.connect(port):
                self.btn_serial.setText("Disconnect serial")
                self.lbl_serial.setText(f"Connected  —  {port}")
                self.lbl_serial.setStyleSheet(
                    f"color:{T.GREEN}; font-size:11px; background:transparent; border:none;")
            else:
                self.btn_serial.setChecked(False)
                self.lbl_serial.setText("Connection failed")
                self.lbl_serial.setStyleSheet(
                    f"color:{T.RED}; font-size:11px; background:transparent; border:none;")
        else:
            self._serial.disconnect()
            self.btn_serial.setText("Connect serial")
            self.lbl_serial.setText("Not connected")
            self.lbl_serial.setStyleSheet(
                f"color:{T.AMBER}; font-size:11px; background:transparent; border:none;")

    def _browse_bin(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select firmware binary", "", "Firmware (*.bin)")
        if path:
            self._bin_path = path
            self.lbl_bin.setText(os.path.basename(path))
            self.lbl_bin.setStyleSheet(
                f"color:{T.TEXT_PRI}; font-size:12px; background:transparent; border:none;")

    def _flash(self):
        if not self._bin_path:
            self._on_flash_log("No .bin file selected."); return
        port = self.port_combo.currentText()
        if not port:
            self._on_flash_log("No serial port selected."); return

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.flash_log.setText(""); self.flash_log.setVisible(True)
        self.btn_flash.setEnabled(False)

        erase = self.chk_erase.isChecked()
        reset = self.chk_reset.isChecked()

        def run():
            try:
                cmd = ["esptool.py", "--chip", "esp32s3",
                       "--port", port, "--baud", "921600",
                       "write_flash", "0x0", self._bin_path]
                if erase:
                    cmd = ["esptool.py", "--chip", "esp32s3",
                           "--port", port, "--baud", "921600",
                           "erase_flash"]
                    proc = subprocess.run(cmd, capture_output=True, text=True)
                    self._fw_signals.log.emit(proc.stdout or proc.stderr)
                    cmd = ["esptool.py", "--chip", "esp32s3",
                           "--port", port, "--baud", "921600",
                           "write_flash", "0x0", self._bin_path]
                if reset:
                    cmd.extend(["--after", "hard_reset"])

                self._fw_signals.progress.emit(10)
                self._fw_signals.log.emit(f"Running: {' '.join(cmd)}\n")
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True)
                lines = []
                for i, line in enumerate(proc.stdout):
                    lines.append(line.rstrip())
                    self._fw_signals.log.emit("\n".join(lines[-6:]))
                    prog = min(10 + i * 3, 95)
                    self._fw_signals.progress.emit(prog)
                proc.wait()
                self._fw_signals.progress.emit(100)
                self._fw_signals.done.emit(proc.returncode == 0)
            except FileNotFoundError:
                self._fw_signals.log.emit(
                    "esptool.py not found.\nInstall with: pip install esptool")
                self._fw_signals.done.emit(False)
            except Exception as e:
                self._fw_signals.log.emit(str(e))
                self._fw_signals.done.emit(False)

        threading.Thread(target=run, daemon=True).start()

    def _on_flash_log(self, txt):
        self.flash_log.setText(txt)

    def _on_flash_done(self, ok):
        self.btn_flash.setEnabled(True)
        col  = T.GREEN if ok else T.RED
        msg  = "Flash complete ✓  —  device rebooting." if ok else "Flash failed — see log above."
        self.lbl_flash_fb.setText(msg)
        self.lbl_flash_fb.setStyleSheet(
            f"color:{col}; font-size:11px; background:transparent; border:none;")

    # ── Tab: About ──────────────────────────────────────────
    def _tab_about(self) -> QWidget:
        w = QWidget(); vl = QVBoxLayout(w)
        vl.setContentsMargins(28, 22, 28, 22); vl.setSpacing(18)

        card = _card_widget()
        av = QVBoxLayout(card); av.setContentsMargins(20, 18, 20, 18); av.setSpacing(10)
        av.addWidget(_section("Hardware"))
        for k, v in [("Device",    "Rally Shifter — Sequential Magnetic"),
                     ("MCU",       "ESP32-S3  (native USB OTG)"),
                     ("Sensor",    "Hall effect  (SS49E / DRV5053)"),
                     ("Interface", "USB HID Gamepad  +  USB CDC Serial")]:
            _row_info(av, k, v)
        av.addWidget(_divider())
        av.addWidget(_section("Software"))
        for k, v in [("App version", "Rally Shifter Pro  v1.0"),
                     ("Author",       "LMHDPRO"),
                     ("Stack",        "PySide6  ·  pygame  ·  pyserial  ·  esptool"),
                     ("Games",        "WRC EA  ·  BeamNG.drive  ·  Assetto Corsa")]:
            _row_info(av, k, v)
        vl.addWidget(card); vl.addStretch()
        return w

    # ── Helpers públicos ────────────────────────────────────
    def set_device_status(self, connected: bool, name: str = "—", fw: str = "—"):
        if connected:
            self.tag_status.setText("CONNECTED")
            self.tag_status.setObjectName("tag_green")
            self.fw_ver_lbl.setText(fw)
            self.fw_port_lbl.setText(f"Connected  —  {name}")
            self.fw_port_lbl.setStyleSheet(
                f"color:{T.GREEN}; font-size:12px; background:transparent; border:none;")
            try:
                self.lbl_cal.setText("Device connected. Press Begin to start calibration.")
                self.lbl_cal.setStyleSheet(f"color:{T.TEXT_PRI}; font-size:12px;")
            except AttributeError: pass
        else:
            self.tag_status.setText("NO DEVICE")
            self.tag_status.setObjectName("tag")
            self.fw_ver_lbl.setText("—")
            self.fw_port_lbl.setText("Not connected")
            self.fw_port_lbl.setStyleSheet(
                f"color:{T.TEXT_SEC}; font-size:12px; background:transparent; border:none;")
        self.tag_status.style().unpolish(self.tag_status)
        self.tag_status.style().polish(self.tag_status)

    def get_config(self) -> dict:
        return self.position_bar.get_config()

    def set_config(self, cfg: dict):
        self.position_bar.set_config(cfg)
        self._processor.update_config(cfg)
        try:
            self.sp_dz_low.setValue(cfg.get("dz_low",    -0.13))
            self.sp_dz_high.setValue(cfg.get("dz_high",   0.13))
            self.sp_thr_down.setValue(cfg.get("thr_down", -0.62))
            self.sp_thr_up.setValue(cfg.get("thr_up",     0.62))
            self.sp_hyst.setValue(cfg.get("hysteresis",   0.10))
        except AttributeError: pass

    def on_position(self, raw, proc):
        self.position_bar.set_position(raw)
        self.readout.update_values(raw, proc)

    def on_shift_up(self):   self.ind_up.trigger();   self._shift_count += 1
    def on_shift_down(self): self.ind_down.trigger();  self._shift_count += 1
    def shift_count(self):   return self._shift_count


# ────────────────────────────────────────────────────────────────
#  MainWindow
# ────────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rally Shifter Pro")
        self.setMinimumSize(960, 640)
        self.resize(1060, 700)
        self.setStyleSheet(QSS)

        self._processor = SignalProcessor()
        self._serial    = SerialManager()
        self._profiles  = ProfileManager()

        prefs    = _load_prefs()
        img_path = prefs.get("device_image", SHIFTER_IMG)
        if not os.path.exists(img_path): img_path = SHIFTER_IMG
        self._card = DeviceCard("Rally Shifter", img_path)

        self._build_ui()

        self._hid = HIDMonitor(self._processor)
        self._hid.start()

        signals.position_update.connect(self._on_position)
        signals.shift_up.connect(self._config_page.on_shift_up)
        signals.shift_down.connect(self._config_page.on_shift_down)
        signals.device_connected.connect(self._on_connected)
        signals.device_lost.connect(self._on_lost)

        self._stat_t = QTimer(self)
        self._stat_t.setInterval(500)
        self._stat_t.timeout.connect(self._update_status)
        self._stat_t.start()

    # ── Build ───────────────────────────────────────────────
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        vl = QVBoxLayout(root)
        vl.setContentsMargins(0, 0, 0, 0); vl.setSpacing(0)

        # Nav buttons
        self._nav_btns = {}
        nav_items = [("Devices", 0), ("Profiles", 2), ("Settings", 3)]
        for label, idx in nav_items:
            b = QPushButton(label)
            b.setObjectName("btn_nav_active" if idx == 0 else "btn_nav")
            b.clicked.connect(lambda _, i=idx: self._show_page(i))
            self._nav_btns[idx] = b

        self.lbl_nav_status = QLabel("⬤  NO DEVICE")
        self.lbl_nav_status.setStyleSheet(
            f"color:{T.RED}; font-size:11px; font-weight:600; padding-right:4px;")

        nav = NavBar()
        nav.build(list(self._nav_btns.values()), self.lbl_nav_status)
        vl.addWidget(nav)

        # Pages
        self._stack = QStackedWidget()
        vl.addWidget(self._stack, stretch=1)

        self._devices_page = DevicesPage(self._card, lambda: self._show_page(1))
        self._config_page  = ConfigPage(
            self._card, self._processor, self._serial, self._profiles,
            on_back=lambda: self._show_page(0))
        self._profiles_page = ProfilesPage(
            self._profiles,
            get_config_fn=self._config_page.get_config,
            set_config_fn=self._config_page.set_config)
        self._settings_page = SettingsPage()

        self._stack.addWidget(self._devices_page)  # 0
        self._stack.addWidget(self._config_page)   # 1
        self._stack.addWidget(self._profiles_page) # 2
        self._stack.addWidget(self._settings_page) # 3

        sb = QStatusBar(); sb.setFixedHeight(26)
        self.setStatusBar(sb)

    def _show_page(self, idx):
        self._stack.setCurrentIndex(idx)
        # Refresh profiles page when navigating to it
        if idx == 2:
            self._profiles_page.refresh()
        active_nav_idx = idx if idx in (0, 2, 3) else 0
        for i, b in self._nav_btns.items():
            obj = "btn_nav_active" if i == active_nav_idx else "btn_nav"
            if b.objectName() != obj:
                b.setObjectName(obj)
                b.style().unpolish(b); b.style().polish(b)

    # ── Signals ─────────────────────────────────────────────
    def _on_position(self, raw, proc):
        self._config_page.on_position(raw, proc)

    def _on_connected(self, name, fw):
        self._card.set_status(True, fw)
        self.lbl_nav_status.setText(f"⬤  {name.upper()}")
        self.lbl_nav_status.setStyleSheet(
            f"color:{T.GREEN}; font-size:11px; font-weight:600;")
        self._config_page.set_device_status(True, name, fw)

    def _on_lost(self):
        self._card.set_status(False)
        self.lbl_nav_status.setText("⬤  NO DEVICE")
        self.lbl_nav_status.setStyleSheet(
            f"color:{T.RED}; font-size:11px; font-weight:600;")
        self._config_page.set_device_status(False)

    def _update_status(self):
        cfg = self._config_page.position_bar.get_config()
        dz  = abs(cfg["dz_high"] - cfg["dz_low"])
        self.statusBar().showMessage(
            f"Dead zone: ±{dz/2:.2f}   |   "
            f"Threshold  ↓ {cfg['thr_down']:.2f}  ↑ {cfg['thr_up']:.2f}   |   "
            f"Total shifts: {self._config_page.shift_count()}")

    def closeEvent(self, e):
        self._hid.stop(); self._serial.disconnect(); super().closeEvent(e)