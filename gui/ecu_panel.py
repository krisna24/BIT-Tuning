"""
ECU Panel — Premium multi-ECU information viewer + Backup panel.
Grid layout with highlighted head unit card.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QPushButton, QScrollArea, QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from gui.widgets import ECUCard, InfoBadge


class ECUPanel(QWidget):
    """ECU information viewer with scan results in grid layout."""

    scan_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("📋  ECU Information")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        header.addWidget(title)
        header.addStretch()

        btn_scan = QPushButton("🔍  Scan All ECUs")
        btn_scan.setObjectName("btn_blue")
        btn_scan.clicked.connect(self.scan_requested.emit)
        header.addWidget(btn_scan)
        layout.addLayout(header)

        # Stats bar
        self.stats_label = QLabel("No ECUs scanned yet")
        self.stats_label.setStyleSheet(
            "color: #506070; font-size: 12px; padding: 12px 16px; "
            "background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            "stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85)); "
            "border-radius: 12px; border: 1px solid rgba(28, 45, 63, 0.4);")
        layout.addWidget(self.stats_label)

        # ECU List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self.ecu_content = QWidget()
        self.ecu_main_layout = QVBoxLayout(self.ecu_content)
        self.ecu_main_layout.setSpacing(8)
        self.ecu_main_layout.setAlignment(Qt.AlignTop)

        placeholder = QLabel("Click 'Scan All ECUs' to discover vehicle ECUs")
        placeholder.setStyleSheet(
            "color: #2A3848; font-size: 14px; padding: 40px;")
        placeholder.setAlignment(Qt.AlignCenter)
        self.ecu_main_layout.addWidget(placeholder)

        scroll.setWidget(self.ecu_content)
        layout.addWidget(scroll, stretch=1)

    def populate_ecus(self, ecu_list: list, head_unit_addr: int = 0x63):
        """Fill ECU cards from scan results with grid layout."""
        while self.ecu_main_layout.count():
            child = self.ecu_main_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                # Clear sub-layouts
                while child.layout().count():
                    sub = child.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        # Group: head unit first, then others
        head_units = [e for e in ecu_list if e.get("address") == head_unit_addr]
        others = [e for e in ecu_list if e.get("address") != head_unit_addr]

        if head_units:
            hu_label = QLabel("HEAD UNIT")
            hu_label.setStyleSheet(
                "color: #2196F3; font-size: 10px; font-weight: bold; "
                "letter-spacing: 1.2px; padding: 4px 0;")
            self.ecu_main_layout.addWidget(hu_label)

            for ecu in head_units:
                card = ECUCard(
                    name=ecu.get("name", "Unknown"),
                    address=ecu.get("address", 0),
                    desc=ecu.get("desc", ""),
                    sw=ecu.get("sw_version", "N/A"),
                    alive=True,
                    is_head_unit=True,
                )
                self.ecu_main_layout.addWidget(card)

        if others:
            if head_units:
                # Separator
                sep = QFrame()
                sep.setStyleSheet(
                    "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                    "stop:0 transparent, stop:0.3 rgba(28, 45, 63, 0.3), "
                    "stop:0.5 rgba(28, 45, 63, 0.4), "
                    "stop:0.7 rgba(28, 45, 63, 0.3), stop:1 transparent); "
                    "min-height: 1px; max-height: 1px; margin: 4px 0;")
                self.ecu_main_layout.addWidget(sep)

                other_label = QLabel("OTHER ECUs")
                other_label.setStyleSheet(
                    "color: #384858; font-size: 10px; font-weight: bold; "
                    "letter-spacing: 1.2px; padding: 4px 0;")
                self.ecu_main_layout.addWidget(other_label)

            # Grid layout for other ECUs — 2 columns
            grid = QGridLayout()
            grid.setSpacing(8)
            for i, ecu in enumerate(others):
                card = ECUCard(
                    name=ecu.get("name", "Unknown"),
                    address=ecu.get("address", 0),
                    desc=ecu.get("desc", ""),
                    sw=ecu.get("sw_version", "N/A"),
                    alive=True,
                    is_head_unit=False,
                )
                row = i // 2
                col = i % 2
                grid.addWidget(card, row, col)

            self.ecu_main_layout.addLayout(grid)

        self.ecu_main_layout.addStretch()

        coding_count = sum(1 for e in ecu_list if e.get('coding'))
        fsc_count = sum(1 for e in ecu_list if e.get('fsc'))
        self.stats_label.setText(
            f"Found {len(ecu_list)} ECUs  ·  "
            f"Coding: {coding_count}  ·  "
            f"FSC: {fsc_count}  ·  "
            f"Head Unit: 0x{head_unit_addr:02X}")


class BackupPanel(QWidget):
    """Premium Backup and Restore panel."""

    backup_requested = pyqtSignal()
    restore_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel("💾  Backup & Restore")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        layout.addWidget(title)

        # Warning banner — M-accent style
        warning = QLabel(
            "⚠️  Always create a backup before making any coding changes. "
            "Backups include all CAFD data, FSC status, and ECU information.")
        warning.setStyleSheet(
            "color: #FFD740; font-size: 12px; padding: 14px 16px; "
            "background: rgba(255, 215, 64, 0.04); border-radius: 12px; "
            "border: 1px solid rgba(255, 215, 64, 0.12);")
        warning.setWordWrap(True)
        layout.addWidget(warning)

        # Backup section
        backup_card = QFrame()
        backup_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid rgba(28, 45, 63, 0.4);
                border-radius: 16px;
            }
            QFrame:hover {
                border-color: rgba(42, 69, 96, 0.5);
            }
        """)
        bl = QVBoxLayout(backup_card)
        bl.setContentsMargins(22, 18, 22, 18)
        bl.setSpacing(12)

        backup_header = QHBoxLayout()
        backup_icon = QLabel("📥")
        backup_icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")
        backup_header.addWidget(backup_icon)
        backup_title = QLabel("Create Backup")
        backup_title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #F0F4F8; "
            "background: transparent; border: none;")
        backup_header.addWidget(backup_title)
        backup_header.addStretch()
        bl.addLayout(backup_header)

        backup_desc = QLabel(
            "Save all coding data, FSC status, and ECU information to a JSON file.")
        backup_desc.setStyleSheet(
            "color: #506070; font-size: 12px; "
            "background: transparent; border: none;")
        bl.addWidget(backup_desc)

        btn_backup = QPushButton("💾  Create Full Backup")
        btn_backup.setObjectName("btn_blue")
        btn_backup.clicked.connect(self.backup_requested.emit)
        bl.addWidget(btn_backup)
        layout.addWidget(backup_card)

        # Restore section
        restore_card = QFrame()
        restore_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid rgba(28, 45, 63, 0.4);
                border-radius: 16px;
            }
            QFrame:hover {
                border-color: rgba(42, 69, 96, 0.5);
            }
        """)
        rl = QVBoxLayout(restore_card)
        rl.setContentsMargins(22, 18, 22, 18)
        rl.setSpacing(12)

        restore_header = QHBoxLayout()
        restore_icon = QLabel("📤")
        restore_icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")
        restore_header.addWidget(restore_icon)
        restore_title = QLabel("Restore from Backup")
        restore_title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #F0F4F8; "
            "background: transparent; border: none;")
        restore_header.addWidget(restore_title)
        restore_header.addStretch()
        rl.addLayout(restore_header)

        restore_desc = QLabel(
            "Restore coding data from a previously saved backup file. "
            "This will overwrite current coding with backup values.")
        restore_desc.setStyleSheet(
            "color: #506070; font-size: 12px; "
            "background: transparent; border: none;")
        restore_desc.setWordWrap(True)
        rl.addWidget(restore_desc)

        btn_restore = QPushButton("📤  Restore Backup")
        btn_restore.setObjectName("btn_secondary")
        btn_restore.clicked.connect(self.restore_requested.emit)
        rl.addWidget(btn_restore)
        layout.addWidget(restore_card)

        layout.addStretch()
