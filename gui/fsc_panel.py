"""
FSC Panel — Premium FSC activation code management with iDrive version badge.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QPushButton, QScrollArea, QFileDialog)
from PyQt5.QtCore import Qt, pyqtSignal
from gui.widgets import InfoBadge


class FSCPanel(QWidget):
    """FSC activation code viewer and manager."""

    scan_requested = pyqtSignal()
    backup_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hu_type = "NBT"
        self._idrive_ver = "4.x"
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("🔑  FSC Activation Codes")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        header.addWidget(title)
        header.addStretch()

        # iDrive version badge
        self.idrive_fsc_badge = InfoBadge("iDrive —", "#506070")
        header.addWidget(self.idrive_fsc_badge)

        btn_scan = QPushButton("🔍  Scan FSC")
        btn_scan.setObjectName("btn_blue")
        btn_scan.clicked.connect(self.scan_requested.emit)
        header.addWidget(btn_scan)

        btn_backup = QPushButton("💾  Backup All")
        btn_backup.setObjectName("btn_secondary")
        btn_backup.clicked.connect(self.backup_requested.emit)
        header.addWidget(btn_backup)

        layout.addLayout(header)

        # Summary bar
        self.summary_frame = QFrame()
        self.summary_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid rgba(28, 45, 63, 0.4);
                border-radius: 14px;
            }
        """)
        summary_layout = QHBoxLayout(self.summary_frame)
        summary_layout.setContentsMargins(18, 12, 18, 12)

        self.lbl_total = QLabel("Total: —")
        self.lbl_total.setStyleSheet(
            "color: #7B8D9F; font-size: 12px; font-weight: bold; "
            "background: transparent; border: none;")
        summary_layout.addWidget(self.lbl_total)

        sep1 = QLabel("·")
        sep1.setStyleSheet("color: rgba(28, 45, 63, 0.6); font-size: 16px; padding: 0 8px; "
                          "background: transparent; border: none;")
        summary_layout.addWidget(sep1)

        self.lbl_active = QLabel("✅ Active: —")
        self.lbl_active.setStyleSheet(
            "color: #00E676; font-size: 12px; font-weight: bold; "
            "background: transparent; border: none;")
        summary_layout.addWidget(self.lbl_active)

        sep2 = QLabel("·")
        sep2.setStyleSheet("color: rgba(28, 45, 63, 0.6); font-size: 16px; padding: 0 8px; "
                          "background: transparent; border: none;")
        summary_layout.addWidget(sep2)

        self.lbl_inactive = QLabel("❌ Inactive: —")
        self.lbl_inactive.setStyleSheet(
            "color: #FF5252; font-size: 12px; font-weight: bold; "
            "background: transparent; border: none;")
        summary_layout.addWidget(self.lbl_inactive)

        summary_layout.addStretch()

        # HU info in summary
        self.lbl_hu = QLabel("")
        self.lbl_hu.setStyleSheet(
            "color: #B388FF; font-size: 11px; font-weight: bold; "
            "background: rgba(124, 77, 255, 0.06); "
            "padding: 3px 10px; border-radius: 8px; "
            "border: 1px solid rgba(124, 77, 255, 0.12);")
        self.lbl_hu.setVisible(False)
        summary_layout.addWidget(self.lbl_hu)

        layout.addWidget(self.summary_frame)

        # FSC List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self.fsc_content = QWidget()
        self.fsc_layout = QVBoxLayout(self.fsc_content)
        self.fsc_layout.setSpacing(6)
        self.fsc_layout.setAlignment(Qt.AlignTop)

        placeholder = QLabel("Click 'Scan FSC' to discover activation codes")
        placeholder.setStyleSheet(
            "color: #2A3848; font-size: 14px; padding: 40px;")
        placeholder.setAlignment(Qt.AlignCenter)
        self.fsc_layout.addWidget(placeholder)

        scroll.setWidget(self.fsc_content)
        layout.addWidget(scroll, stretch=1)

    def set_idrive_info(self, hu_type: str, idrive_ver: str):
        """Update the iDrive version display."""
        self._hu_type = hu_type
        self._idrive_ver = idrive_ver
        self.idrive_fsc_badge.setText(f"iDrive {idrive_ver}")
        self.idrive_fsc_badge.setStyleSheet(
            "font-size: 9px; font-weight: bold; color: #B388FF; "
            "background: rgba(124, 77, 255, 0.1); "
            "padding: 3px 10px; border-radius: 8px; "
            "border: 1px solid rgba(124, 77, 255, 0.2);")
        self.lbl_hu.setText(f"{hu_type} · iDrive {idrive_ver}")
        self.lbl_hu.setVisible(True)

    def populate_fsc(self, entries: list):
        """Fill FSC list with entries."""
        while self.fsc_layout.count():
            child = self.fsc_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        active = 0
        inactive = 0
        errors = 0

        for entry in entries:
            row = QFrame()
            is_active = entry.status == "active"

            if is_active:
                border_color = "rgba(0, 230, 118, 0.25)"
                bg_start = "rgba(0, 230, 118, 0.03)"
            elif entry.status == "error":
                border_color = "rgba(255, 215, 64, 0.25)"
                bg_start = "rgba(255, 215, 64, 0.03)"
            else:
                border_color = "rgba(28, 45, 63, 0.4)"
                bg_start = "rgba(12, 21, 32, 0.85)"

            row.setStyleSheet(f"""
                QFrame {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(15, 25, 35, 0.9), stop:1 {bg_start});
                    border: 1px solid {border_color};
                    border-radius: 12px;
                }}
                QFrame:hover {{
                    border-color: rgba(42, 69, 96, 0.5);
                    background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                        stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
                }}
            """)

            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(14, 10, 14, 10)

            # Icon
            icon = QLabel(entry.icon)
            icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")
            icon.setFixedWidth(34)
            row_layout.addWidget(icon)

            # Name + App ID
            info = QVBoxLayout()
            info.setSpacing(2)

            name = QLabel(entry.name)
            name.setStyleSheet(
                "font-weight: bold; font-size: 13px; color: #F0F4F8; "
                "background: transparent; border: none;")
            info.addWidget(name)

            app_id = QLabel(f"App ID: 0x{entry.app_id:04X}")
            app_id.setStyleSheet(
                "font-size: 10px; color: #2A3848; "
                "background: transparent; border: none;")
            info.addWidget(app_id)

            row_layout.addLayout(info, stretch=1)

            # Routine format badge (if available)
            if entry.routine_format:
                fmt_badge = QLabel(entry.routine_format)
                fmt_badge.setStyleSheet(
                    "font-size: 9px; color: #384858; "
                    "background: rgba(28, 45, 63, 0.3); "
                    "padding: 2px 8px; border-radius: 6px; border: none;")
                row_layout.addWidget(fmt_badge)

            # Status badge
            status_text = entry.status_icon + "  " + entry.status.capitalize()
            status_lbl = QLabel(status_text)

            if is_active:
                status_lbl.setStyleSheet(
                    "color: #00E676; font-weight: bold; font-size: 11px; "
                    "background: rgba(0, 230, 118, 0.06); "
                    "padding: 4px 14px; border-radius: 10px; "
                    "border: 1px solid rgba(0, 230, 118, 0.12);")
                active += 1
            elif entry.status == "error":
                status_lbl.setStyleSheet(
                    "color: #FFD740; font-size: 11px; "
                    "background: rgba(255, 215, 64, 0.05); "
                    "padding: 4px 14px; border-radius: 10px; "
                    "border: 1px solid rgba(255, 215, 64, 0.12);")
                errors += 1
            else:
                status_lbl.setStyleSheet(
                    "color: #384858; font-size: 11px; "
                    "background: rgba(15, 25, 35, 0.5); "
                    "padding: 4px 14px; border-radius: 10px; "
                    "border: 1px solid rgba(28, 45, 63, 0.3);")
                inactive += 1

            row_layout.addWidget(status_lbl)
            self.fsc_layout.addWidget(row)

        self.fsc_layout.addStretch()

        # Update summary
        self.lbl_total.setText(f"Total: {len(entries)}")
        self.lbl_active.setText(f"✅ Active: {active}")
        self.lbl_inactive.setText(f"❌ Inactive: {inactive}")
