"""
theme.py — Rally Shifter Pro · Premium dark theme
Paleta motorsport: carbono + rojo rally + azul telemetría
"""

# ─── Paleta de color ─────────────────────────────────────────
BG           = "#0d0d0f"       # fondo base — casi negro
SURFACE      = "#131316"       # surface principal
CARD         = "#1a1a1f"       # tarjetas
CARD_HOVER   = "#22222a"       # hover tarjetas
ELEVATED     = "#202028"       # elementos elevados (inputs)
BORDER       = "#28282f"       # bordes neutros
BORDER_HI    = "#3a3a48"       # bordes hover/activos

TEXT_PRI     = "#f2f2f8"       # texto principal
TEXT_SEC     = "#64647a"       # texto secundario
TEXT_MUT     = "#303040"       # texto muy apagado

RED          = "#d94f2b"       # rojo rally (acento principal)
RED_DARK     = "#3d1208"       # rojo oscuro para fondos
RED_BRIGHT   = "#f06040"       # rojo brillante hover
BLUE         = "#2f6fd4"       # azul telemetría
BLUE_DARK    = "#0d1e3d"
BLUE_BRIGHT  = "#4a8af0"
AMBER        = "#d97706"       # ámbar advertencia
GREEN        = "#22c55e"       # verde OK
GREEN_DARK   = "#0a2516"

NAV_BG       = "#0a0a0d"       # fondo navbar
NAV_H        = 52              # altura navbar px

# ─── QSS global ──────────────────────────────────────────────
QSS = f"""
* {{
    font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
    font-size: 13px;
    color: {TEXT_PRI};
}}
QMainWindow, QDialog {{
    background-color: {BG};
}}
QWidget {{
    background-color: transparent;
}}
/* ── Scrollbar ── */
QScrollBar:vertical {{
    background: {SURFACE};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER_HI};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
/* ── GroupBox ── */
QGroupBox {{
    background-color: {CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    margin-top: 20px;
    padding: 14px 12px 12px 12px;
    font-size: 9px;
    font-weight: 600;
    color: {TEXT_SEC};
    letter-spacing: 2px;
    text-transform: uppercase;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 14px;
    top: 0px;
    padding: 2px 8px;
    background-color: {CARD};
    border-radius: 3px;
}}
/* ── Buttons ── */
QPushButton {{
    background-color: {ELEVATED};
    border: 1px solid {BORDER};
    border-radius: 7px;
    padding: 8px 18px;
    color: {TEXT_PRI};
    font-weight: 500;
    min-height: 32px;
}}
QPushButton:hover {{
    background-color: {CARD_HOVER};
    border-color: {BORDER_HI};
}}
QPushButton:pressed {{
    background-color: {SURFACE};
}}
QPushButton:disabled {{
    color: {TEXT_MUT};
    border-color: {TEXT_MUT};
    background-color: {SURFACE};
}}
QPushButton#btn_accent {{
    background-color: {RED_DARK};
    border: 1px solid {RED};
    color: #f8c0b0;
    font-weight: 600;
    letter-spacing: 0.5px;
}}
QPushButton#btn_accent:hover {{
    background-color: #4d1a10;
    border-color: {RED_BRIGHT};
    color: #ffffff;
}}
QPushButton#btn_nav {{
    background-color: transparent;
    border: none;
    border-radius: 0px;
    color: {TEXT_SEC};
    font-size: 13px;
    padding: 0 20px;
    min-height: {NAV_H}px;
}}
QPushButton#btn_nav:hover {{
    color: {TEXT_PRI};
    background-color: transparent;
}}
QPushButton#btn_nav_active {{
    background-color: transparent;
    border: none;
    border-bottom: 2px solid {RED};
    border-radius: 0px;
    color: {TEXT_PRI};
    font-size: 13px;
    font-weight: 600;
    padding: 0 20px;
    min-height: {NAV_H}px;
}}
QPushButton#btn_back {{
    background-color: transparent;
    border: 1px solid {BORDER};
    border-radius: 7px;
    color: {TEXT_SEC};
    font-size: 12px;
    padding: 6px 14px;
    min-height: 30px;
}}
QPushButton#btn_back:hover {{
    color: {TEXT_PRI};
    border-color: {BORDER_HI};
}}
/* ── Inputs ── */
QComboBox, QDoubleSpinBox, QSpinBox, QLineEdit {{
    background-color: {ELEVATED};
    border: 1px solid {BORDER};
    border-radius: 7px;
    padding: 6px 10px;
    min-height: 30px;
    color: {TEXT_PRI};
    selection-background-color: {RED_DARK};
}}
QComboBox:focus, QDoubleSpinBox:focus, QSpinBox:focus, QLineEdit:focus {{
    border-color: {BORDER_HI};
}}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{
    background-color: {CARD};
    border: 1px solid {BORDER_HI};
    border-radius: 7px;
    selection-background-color: {ELEVATED};
}}
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button,
QSpinBox::up-button, QSpinBox::down-button {{
    border: none; background: transparent; width: 16px;
}}
/* ── Tabs (config view) ── */
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 10px;
    background-color: {CARD};
    top: -1px;
}}
QTabBar::tab {{
    background-color: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 10px 22px;
    color: {TEXT_SEC};
    font-weight: 500;
    min-width: 90px;
}}
QTabBar::tab:selected {{
    color: {TEXT_PRI};
    border-bottom: 2px solid {RED};
    font-weight: 600;
}}
QTabBar::tab:hover:!selected {{
    color: {TEXT_PRI};
}}
/* ── Sliders ── */
QSlider::groove:horizontal {{
    height: 4px;
    background: {BORDER};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {TEXT_PRI};
    border: 2px solid {BORDER_HI};
    width: 14px; height: 14px;
    border-radius: 7px;
    margin: -5px 0;
}}
QSlider::handle:horizontal:hover {{
    background: {RED_BRIGHT};
    border-color: {RED};
}}
QSlider::sub-page:horizontal {{
    background: {RED_DARK};
    border-left: 2px solid {RED};
    border-radius: 2px;
}}
/* ── Status bar ── */
QStatusBar {{
    background-color: {SURFACE};
    border-top: 1px solid {BORDER};
    color: {TEXT_SEC};
    font-size: 11px;
}}
QStatusBar::item {{ border: none; }}
/* ── Labels ── */
QLabel#tag {{
    background-color: {RED_DARK};
    border: 1px solid {RED};
    border-radius: 4px;
    color: #f8c0b0;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 8px;
    letter-spacing: 1px;
}}
QLabel#tag_blue {{
    background-color: {BLUE_DARK};
    border: 1px solid {BLUE};
    border-radius: 4px;
    color: #a0c4f8;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 8px;
    letter-spacing: 1px;
}}
QLabel#tag_green {{
    background-color: {GREEN_DARK};
    border: 1px solid {GREEN};
    border-radius: 4px;
    color: #90f0b0;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 8px;
    letter-spacing: 1px;
}}
"""
