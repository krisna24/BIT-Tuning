#!/usr/bin/env python3
"""
BimmerTools — BMW Coding & Diagnostics
=======================================
Open-source BimmerCode alternative for BMW F-series vehicles.
Connects via ENET cable for coding, FSC management, and diagnostics.

Usage:
    python main.py           # Launch GUI
    python main.py --cli     # CLI mode (future)
"""

import sys
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(
            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'bimmertools.log'),
            mode='a'),
    ]
)

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtGui import QFont
    from gui.app import MainWindow

    app = QApplication(sys.argv)

    # Set default font
    font = QFont("Segoe UI", 13)
    if sys.platform == "darwin":
        font = QFont("SF Pro Display", 13)
    app.setFont(font)

    # Set app metadata
    app.setApplicationName("BimmerTools")
    app.setOrganizationName("BimmerTools")
    app.setApplicationVersion("1.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
