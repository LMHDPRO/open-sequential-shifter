"""
main.py — Rally Shifter Pro
Companion software para shifter secuencial magnético ESP32-S3
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Rally Shifter Pro")
    app.setOrganizationName("LMHDPRO")

    win = MainWindow()
    win.show()
    sys.exit(app.exec())
