"""
widgets.py — Rally Shifter Pro · Custom QPainter widgets
"""

import math
from PySide6.QtWidgets import QWidget, QSizePolicy
from PySide6.QtCore import Qt, QRectF, QTimer, QPoint
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QLinearGradient, QRadialGradient,
    QFont, QPainterPath, QPixmap, QPolygon
)
import theme as T


def lerp_color(c1: QColor, c2: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(
        int(c1.red()   + (c2.red()   - c1.red())   * t),
        int(c1.green() + (c2.green() - c1.green()) * t),
        int(c1.blue()  + (c2.blue()  - c1.blue())  * t),
        int(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
    )


# ────────────────────────────────────────────────────────────────
#  DeviceCard — tarjeta al estilo Logitech G Hub
# ────────────────────────────────────────────────────────────────
class DeviceCard(QWidget):
    """Tarjeta grande de dispositivo en la vista principal."""

    def __init__(self, name: str, image_path: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(300, 360)
        self.setCursor(Qt.PointingHandCursor)

        self._name = name
        self._pixmap = QPixmap(image_path)
        self._connected = False
        self._hovered = False
        self._fw = "—"

        # Animación de glow al conectar
        self._glow = 0.0
        self._glow_dir = 1.0
        self._glow_t = QTimer(self)
        self._glow_t.setInterval(40)
        self._glow_t.timeout.connect(self._tick)

    def set_image(self, path: str):
        self._pixmap = QPixmap(path)
        self.update()

    def set_status(self, connected: bool, fw: str = "—"):
        self._connected = connected
        self._fw = fw
        if connected:
            self._glow_t.start()
        else:
            self._glow_t.stop()
            self._glow = 0.0
        self.update()

    def _tick(self):
        self._glow += self._glow_dir * 0.05
        if self._glow >= 1.0:   self._glow_dir = -1.0
        if self._glow <= 0.0:   self._glow_dir =  1.0
        self.update()

    def enterEvent(self, e):
        self._hovered = True
        self.update()

    def leaveEvent(self, e):
        self._hovered = False
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()

        # Fondo de la tarjeta
        bg = QColor(T.CARD_HOVER) if self._hovered else QColor(T.CARD)
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, w, h), 14, 14)
        p.fillPath(path, bg)

        # Borde (resaltado si conectado)
        border_col = QColor(T.RED) if self._connected else (
                     QColor(T.BORDER_HI) if self._hovered else QColor(T.BORDER))
        if self._connected:
            border_col.setAlpha(int(120 + 80 * self._glow))
        p.setPen(QPen(border_col, 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(0.75, 0.75, w - 1.5, h - 1.5), 14, 14)

        # Imagen del dispositivo — zona central
        img_y, img_h = 30, 220
        if not self._pixmap.isNull():
            scaled = self._pixmap.scaled(w - 40, img_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            ix = (w - scaled.width()) // 2
            iy = img_y + (img_h - scaled.height()) // 2
            p.drawPixmap(ix, iy, scaled)

        # Gradiente inferior
        grad = QLinearGradient(0, img_y + img_h * 0.5, 0, h)
        grad.setColorAt(0.0, QColor(0, 0, 0, 0))
        grad.setColorAt(0.8, QColor(T.CARD).darker(110) if not self._hovered else QColor(T.CARD_HOVER).darker(110))
        p.fillRect(0, int(img_y + img_h * 0.4), w, h - int(img_y + img_h * 0.4), grad)

        # Nombre del dispositivo
        f = QFont("Segoe UI", 14)
        f.setWeight(QFont.Bold)
        f.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
        p.setFont(f)
        p.setPen(QColor(T.TEXT_PRI))
        p.drawText(QRectF(14, h - 86, w - 28, 28), Qt.AlignLeft | Qt.AlignVCenter,
                   self._name.upper())

        # Firmware / subtítulo
        f2 = QFont("Segoe UI", 10)
        p.setFont(f2)
        p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(14, h - 60, w - 28, 18), Qt.AlignLeft, f"FW {self._fw}")

        # Pill de estado
        pill_w, pill_h = 90, 22
        pill_x = 14
        pill_y = h - 36
        pill_path = QPainterPath()
        pill_path.addRoundedRect(QRectF(pill_x, pill_y, pill_w, pill_h), 11, 11)

        if self._connected:
            dot_col = QColor(T.GREEN)
            dot_col.setAlpha(int(180 + 60 * self._glow))
            bg_col = QColor(T.GREEN_DARK)
            bg_col.setAlpha(200)
            txt_col = QColor("#90f8b0")
            label = "CONNECTED"
        else:
            dot_col  = QColor("#505060")
            bg_col   = QColor(T.SURFACE)
            txt_col  = QColor(T.TEXT_SEC)
            label    = "NO DEVICE"

        p.fillPath(pill_path, bg_col)
        p.setPen(QPen(dot_col, 1))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(pill_x, pill_y, pill_w, pill_h), 11, 11)

        # Dot
        p.setBrush(dot_col)
        p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(pill_x + 8, pill_y + 7, 8, 8))

        # Label texto
        f3 = QFont("Segoe UI", 8)
        f3.setWeight(QFont.DemiBold)
        f3.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        p.setFont(f3)
        p.setPen(txt_col)
        p.drawText(QRectF(pill_x + 20, pill_y, pill_w - 20, pill_h),
                   Qt.AlignLeft | Qt.AlignVCenter, label)

        # Ícono de configuración (gear shape simplificado → círculo con anillo)
        gear_x, gear_y = w - 42, h - 34
        p.setBrush(QColor(T.ELEVATED) if self._hovered else QColor(T.SURFACE))
        p.setPen(QPen(QColor(T.BORDER_HI), 1))
        p.drawEllipse(QRectF(gear_x, gear_y, 28, 28))
        # Ícono "⚙" en texto
        f4 = QFont("Segoe UI", 13)
        p.setFont(f4)
        p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(gear_x, gear_y, 28, 28), Qt.AlignCenter, "⚙")


# ────────────────────────────────────────────────────────────────
#  PositionBar — barra analógica interactiva
# ────────────────────────────────────────────────────────────────
class PositionBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 110)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMouseTracking(True)

        self._position:  float = 0.0
        self._dz_low:    float = -0.13
        self._dz_high:   float =  0.13
        self._thr_down:  float = -0.62
        self._thr_up:    float =  0.62
        self._hysteresis: float = 0.10
        self._drag: str | None = None

        self._glow_a = 0.0
        self._glow_d = 1.0
        self._glow_t = QTimer(self)
        self._glow_t.setInterval(30)
        self._glow_t.timeout.connect(self._tick)
        self._glow_t.start()

    def set_position(self, pos: float):
        self._position = max(-1.0, min(1.0, pos))
        self.update()

    def get_config(self) -> dict:
        return {
            "dz_low": self._dz_low, "dz_high": self._dz_high,
            "thr_down": self._thr_down, "thr_up": self._thr_up,
            "hysteresis": self._hysteresis,
        }

    def set_config(self, cfg: dict):
        self._dz_low      = cfg.get("dz_low",      self._dz_low)
        self._dz_high     = cfg.get("dz_high",     self._dz_high)
        self._thr_down    = cfg.get("thr_down",    self._thr_down)
        self._thr_up      = cfg.get("thr_up",      self._thr_up)
        self._hysteresis  = cfg.get("hysteresis",  self._hysteresis)
        self.update()

    def _bar_rect(self):
        pad = 52
        bh  = 46
        bx  = pad
        by  = (self.height() - bh) // 2
        bw  = self.width() - 2 * pad
        return bx, by, bw, bh

    def _v2x(self, v):
        bx, _, bw, _ = self._bar_rect()
        return bx + int((v + 1.0) / 2.0 * bw)

    def _x2v(self, x):
        bx, _, bw, _ = self._bar_rect()
        return max(-1.0, min(1.0, (x - bx) / bw * 2.0 - 1.0))

    def _tick(self):
        self._glow_a += self._glow_d * 0.06
        if self._glow_a >= 1.0: self._glow_d = -1.0
        if self._glow_a <= 0.0: self._glow_d =  1.0
        if abs(self._position) > 0.05:
            self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        bx, by, bw, bh = self._bar_rect()

        # Fondo barra
        bp = QPainterPath()
        bp.addRoundedRect(QRectF(bx, by, bw, bh), 7, 7)
        p.fillPath(bp, QColor("#080810"))

        xdl = self._v2x(self._dz_low)
        xdh = self._v2x(self._dz_high)
        xtd = self._v2x(self._thr_down)
        xtu = self._v2x(self._thr_up)
        xp  = self._v2x(self._position)

        # Zona FORWARD (azul)
        in_d = self._position <= self._thr_down
        a_d  = min(1.0, max(0.0, (self._dz_low - self._position) /
                                  (self._dz_low - self._thr_down + 1e-6)))
        fc_d = lerp_color(QColor(T.BLUE_DARK), QColor(T.BLUE), a_d if self._position < self._dz_low else 0.0)
        if in_d: fc_d = QColor(T.BLUE)
        self._fill_clipped(p, bx, by, xdl - bx, bh, fc_d, bp)

        # Zona BACKWARD (rojo)
        in_u = self._position >= self._thr_up
        a_u  = min(1.0, max(0.0, (self._position - self._dz_high) /
                                  (self._thr_up - self._dz_high + 1e-6)))
        fc_u = lerp_color(QColor(T.RED_DARK), QColor(T.RED), a_u if self._position > self._dz_high else 0.0)
        if in_u: fc_u = QColor(T.RED)
        self._fill_clipped(p, xdh, by, (bx + bw) - xdh, bh, fc_u, bp)

        # Dead zone (hatching)
        dz_w = xdh - xdl
        p.save()
        p.setClipPath(bp)
        p.fillRect(xdl, by, dz_w, bh, QColor("#111118"))
        pen_h = QPen(QColor("#252535"), 0.8)
        p.setPen(pen_h)
        for i in range(-bh, dz_w + bh, 8):
            p.drawLine(xdl + i, by, xdl + i + bh, by + bh)
        p.restore()

        # Dead zone label
        if dz_w > 55:
            f = QFont("Segoe UI", 8)
            f.setLetterSpacing(QFont.AbsoluteSpacing, 2)
            p.setFont(f)
            p.setPen(QColor("#303050"))
            p.drawText(QRectF(xdl, by, dz_w, bh), Qt.AlignCenter, "DEAD ZONE")

        # Umbrales (líneas punteadas)
        self._draw_threshold(p, xtd, by, bh, QColor(T.BLUE), False)
        self._draw_threshold(p, xtu, by, bh, QColor(T.RED),  True)

        # Handles de zona muerta
        self._draw_handle(p, xdl, by, bh)
        self._draw_handle(p, xdh, by, bh)

        # Indicador de posición
        self._draw_indicator(p, xp, by, bh, in_d or in_u, in_u)

        # Borde exterior
        p.setPen(QPen(QColor(T.BORDER), 1))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(bx, by, bw, bh), 7, 7)

        # Labels FWD / BWD
        self._draw_end_labels(p, bx, by, bw, bh)

        # Valor numérico
        f2 = QFont("Consolas", 10)
        p.setFont(f2)
        p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(0, by + bh + 6, self.width(), 18), Qt.AlignCenter,
                   f"{self._position:+.3f}")

    def _fill_clipped(self, p, x, y, w, h, col, clip_path):
        if w <= 0: return
        p.save()
        p.setClipPath(clip_path)
        p.fillRect(int(x), int(y), int(w), int(h), col)
        p.restore()

    def _draw_threshold(self, p, x, by, bh, col, up):
        pen = QPen(col, 1, Qt.DashLine)
        pen.setDashPattern([4, 4])
        p.setPen(pen)
        p.drawLine(x, by - 8, x, by + bh + 8)
        sz = 7
        p.setPen(Qt.NoPen)
        c2 = QColor(col); c2.setAlpha(200)
        p.setBrush(c2)
        if up:
            pts = [QPoint(x, by - 16), QPoint(x - sz, by - 8), QPoint(x + sz, by - 8)]
        else:
            pts = [QPoint(x, by + bh + 16), QPoint(x - sz, by + bh + 8), QPoint(x + sz, by + bh + 8)]
        p.drawPolygon(QPolygon(pts))

    def _draw_handle(self, p, x, by, bh):
        p.setPen(QPen(QColor(T.BORDER_HI), 1))
        p.setBrush(QColor(T.ELEVATED))
        p.drawRect(x - 4, by, 8, bh)
        p.setPen(QPen(QColor(T.TEXT_MUT), 1))
        for dy in [-5, 0, 5]:
            p.drawLine(x - 2, by + bh // 2 + dy, x + 2, by + bh // 2 + dy)

    def _draw_indicator(self, p, x, by, bh, active, is_up):
        cy = by + bh // 2
        if active:
            col = QColor(T.RED_BRIGHT) if is_up else QColor(T.BLUE_BRIGHT)
            col.setAlpha(int(50 + 50 * self._glow_a))
            g = QRadialGradient(x, cy, 22)
            g.setColorAt(0, col); g.setColorAt(1, QColor(0,0,0,0))
            p.setPen(Qt.NoPen); p.setBrush(g)
            p.drawEllipse(x - 22, cy - 22, 44, 44)

        p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, 80))
        p.drawEllipse(x - 9, cy - 8, 18, 18)

        ic = (QColor(T.RED_BRIGHT)  if self._position > self._dz_high else
              QColor(T.BLUE_BRIGHT) if self._position < self._dz_low  else
              QColor("#b0b0c8"))
        p.setBrush(ic)
        p.setPen(QPen(QColor(255, 255, 255, 80), 1.5))
        p.drawEllipse(x - 8, cy - 8, 16, 16)

    def _draw_end_labels(self, p, bx, by, bw, bh):
        cy = by + bh // 2
        f = QFont("Segoe UI", 9); f.setWeight(QFont.Medium)
        p.setFont(f)
        p.setPen(QColor(T.BLUE)); p.drawText(QRectF(0, by, bx, bh), Qt.AlignRight | Qt.AlignVCenter, "◀")
        f2 = QFont("Segoe UI", 7); p.setFont(f2)
        p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(0, cy + 4, bx - 2, 14), Qt.AlignRight, "FWD")
        f3 = QFont("Segoe UI", 9); f3.setWeight(QFont.Medium); p.setFont(f3)
        p.setPen(QColor(T.RED)); p.drawText(QRectF(bx + bw + 2, by, bx - 2, bh), Qt.AlignLeft | Qt.AlignVCenter, "▶")
        f4 = QFont("Segoe UI", 7); p.setFont(f4)
        p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(bx + bw + 2, cy + 4, bx - 2, 14), Qt.AlignLeft, "BWD")

    def mousePressEvent(self, e):
        x = e.position().x()
        handles = {"thr_down": self._v2x(self._thr_down), "dz_low": self._v2x(self._dz_low),
                   "dz_high": self._v2x(self._dz_high),   "thr_up": self._v2x(self._thr_up)}
        for name, hx in handles.items():
            if abs(x - hx) < 10:
                self._drag = name; return

    def mouseMoveEvent(self, e):
        if not self._drag: return
        v = self._x2v(int(e.position().x()))
        if   self._drag == "thr_down": self._thr_down = min(v, self._dz_low - 0.10)
        elif self._drag == "dz_low":   self._dz_low   = max(min(v, self._dz_high - 0.05), self._thr_down + 0.05)
        elif self._drag == "dz_high":  self._dz_high  = min(max(v, self._dz_low + 0.05), self._thr_up - 0.05)
        elif self._drag == "thr_up":   self._thr_up   = max(v, self._dz_high + 0.10)
        self.update()

    def mouseReleaseEvent(self, e):
        self._drag = None


# ────────────────────────────────────────────────────────────────
#  ShiftIndicator
# ────────────────────────────────────────────────────────────────
class ShiftIndicator(QWidget):
    def __init__(self, direction: str, parent=None):
        super().__init__(parent)
        self.direction = direction
        self.setFixedSize(150, 100)
        self._alpha = 0.0
        self._count = 0
        self._t = QTimer(self)
        self._t.setInterval(20)
        self._t.timeout.connect(self._fade)

    def trigger(self):
        self._count += 1
        self._alpha = 1.0
        self._t.start()
        self.update()

    def reset_count(self):
        self._count = 0
        self.update()

    def _fade(self):
        self._alpha = max(0.0, self._alpha - 0.04)
        self.update()
        if self._alpha == 0.0: self._t.stop()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        is_up = self.direction == "up"
        base = QColor(T.RED) if is_up else QColor(T.BLUE)

        bg = lerp_color(QColor(T.CARD), base, self._alpha * 0.3)
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, w, h), 10, 10)
        p.fillPath(path, bg)

        bc = lerp_color(QColor(T.BORDER), base, self._alpha)
        p.setPen(QPen(bc, 1.5)); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(0.75, 0.75, w-1.5, h-1.5), 10, 10)

        arrow = "▲" if is_up else "▼"
        ac = lerp_color(QColor(T.TEXT_MUT), base, 0.4 + self._alpha * 0.6)
        f = QFont("Segoe UI", 24); p.setFont(f); p.setPen(ac)
        p.drawText(QRectF(0, 4, w, h//2+8), Qt.AlignCenter, arrow)

        label = "SHIFT UP" if is_up else "SHIFT DOWN"
        f2 = QFont("Segoe UI", 8); f2.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
        f2.setWeight(QFont.DemiBold); p.setFont(f2)
        lc = lerp_color(QColor(T.TEXT_MUT), QColor(T.TEXT_PRI), 0.3 + self._alpha * 0.7)
        p.setPen(lc)
        p.drawText(QRectF(0, h//2+6, w, 18), Qt.AlignCenter, label)

        f3 = QFont("Consolas", 11)
        p.setFont(f3); p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(0, h-22, w, 18), Qt.AlignCenter, f"{self._count:04d}")


# ────────────────────────────────────────────────────────────────
#  AnalogReadout
# ────────────────────────────────────────────────────────────────
class AnalogReadout(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(68)
        self._raw = 0.0
        self._proc = 0.0

    def update_values(self, raw: float, proc: float):
        self._raw  = raw
        self._proc = proc
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        path = QPainterPath()
        path.addRoundedRect(QRectF(0,0,w,h), 8, 8)
        p.fillPath(path, QColor(T.ELEVATED))
        p.setPen(QPen(QColor(T.BORDER), 1)); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(0.5,0.5,w-1,h-1), 8, 8)

        half = w // 2
        fl = QFont("Segoe UI", 8); fl.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        fv = QFont("Consolas", 20); fv.setWeight(QFont.Bold)

        p.setFont(fl); p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(0, 8, half, 16), Qt.AlignCenter, "RAW")
        p.setFont(fv); p.setPen(QColor(T.TEXT_PRI))
        p.drawText(QRectF(0, 22, half, 38), Qt.AlignCenter, f"{self._raw:+.3f}")

        p.setPen(QPen(QColor(T.BORDER), 1))
        p.drawLine(half, 10, half, h - 10)

        p.setFont(fl); p.setPen(QColor(T.TEXT_SEC))
        p.drawText(QRectF(half, 8, half, 16), Qt.AlignCenter, "PROCESSED")

        pc = (QColor(T.RED_BRIGHT)  if self._proc > 0.1  else
              QColor(T.BLUE_BRIGHT) if self._proc < -0.1 else QColor(T.TEXT_PRI))
        p.setFont(fv); p.setPen(pc)
        p.drawText(QRectF(half, 22, half, 38), Qt.AlignCenter, f"{self._proc:+.3f}")
