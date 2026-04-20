"""
DTC Panel — Premium diagnostic trouble codes interface with severity color coding.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QPushButton, QScrollArea, QComboBox,
                              QTableWidget, QTableWidgetItem, QHeaderView,
                              QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor

from bmw.ecu_db import ECU_DATABASE, SCAN_ORDER


class DTCPanel(QWidget):
    """Premium DTC read/clear interface."""

    read_requested = pyqtSignal(int)   # ecu address
    clear_requested = pyqtSignal(int)  # ecu address
    read_all_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("🔧  Diagnostic Trouble Codes")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        header.addWidget(title)
        header.addStretch()

        # ECU selector
        ecu_label = QLabel("ECU")
        ecu_label.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1px;")
        header.addWidget(ecu_label)

        self.ecu_combo = QComboBox()
        self.ecu_combo.addItem("All ECUs", -1)
        for addr in SCAN_ORDER:
            if addr in ECU_DATABASE:
                info = ECU_DATABASE[addr]
                self.ecu_combo.addItem(
                    f"{info['name']} (0x{addr:02X})", addr)
        header.addWidget(self.ecu_combo)

        btn_read = QPushButton("🔍  Read DTCs")
        btn_read.setObjectName("btn_blue")
        btn_read.clicked.connect(self._on_read)
        header.addWidget(btn_read)

        btn_clear = QPushButton("🗑️  Clear DTCs")
        btn_clear.setObjectName("btn_danger")
        btn_clear.clicked.connect(self._on_clear)
        header.addWidget(btn_clear)

        layout.addLayout(header)

        # Summary bar
        self.summary = QLabel("No DTCs scanned yet")
        self.summary.setStyleSheet(
            "color: #506070; font-size: 12px; padding: 12px 16px; "
            "background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            "stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85)); "
            "border-radius: 12px; border: 1px solid rgba(28, 45, 63, 0.4);")
        layout.addWidget(self.summary)

        # DTC Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["", "ECU", "DTC Code", "Status", "Severity"])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 40)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setShowGrid(False)
        layout.addWidget(self.table, stretch=1)

    def _on_read(self):
        addr = self.ecu_combo.currentData()
        if addr == -1:
            self.read_all_requested.emit()
        else:
            self.read_requested.emit(addr)

    def _on_clear(self):
        addr = self.ecu_combo.currentData()
        ecu_name = self.ecu_combo.currentText()
        reply = QMessageBox.warning(
            self, "Clear DTCs",
            f"Clear all DTCs from {ecu_name}?\n\n"
            "This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.clear_requested.emit(addr if addr != -1 else 0)

    def populate_dtcs(self, dtc_data: dict):
        """Fill table with DTCs. dtc_data: {ecu_addr: [DTCEntry]}"""
        self.table.setRowCount(0)
        total = 0

        # Severity color map — enhanced with more states
        severity_colors = {
            "confirmed": QColor("#FF5252"),
            "pending": QColor("#FFD740"),
            "active": QColor("#FF9100"),
            "stored": QColor("#506070"),
            "permanent": QColor("#E040FB"),
        }

        severity_icons = {
            "confirmed": "🔴",
            "pending": "🟡",
            "active": "🟠",
            "stored": "⚪",
            "permanent": "🟣",
        }

        for addr, dtcs in dtc_data.items():
            ecu_name = ECU_DATABASE.get(addr, {}).get("name", f"0x{addr:02X}")
            for dtc in dtcs:
                row = self.table.rowCount()
                self.table.insertRow(row)

                # Severity icon
                icon_text = severity_icons.get(dtc.severity, dtc.severity_icon)
                icon_item = QTableWidgetItem(icon_text)
                icon_item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, 0, icon_item)

                # ECU
                ecu_item = QTableWidgetItem(ecu_name)
                ecu_item.setForeground(QColor("#7B8D9F"))
                self.table.setItem(row, 1, ecu_item)

                # DTC Code
                code_item = QTableWidgetItem(dtc.text)
                code_item.setForeground(QColor("#F0F4F8"))
                code_item.setFont(self.table.font())
                self.table.setItem(row, 2, code_item)

                # Status
                status_item = QTableWidgetItem(dtc.status_text[:50])
                status_item.setForeground(QColor("#506070"))
                self.table.setItem(row, 3, status_item)

                # Severity
                sev_item = QTableWidgetItem(dtc.severity.capitalize())
                sev_color = severity_colors.get(dtc.severity, QColor("#506070"))
                sev_item.setForeground(sev_color)
                self.table.setItem(row, 4, sev_item)

                total += 1

        # Update summary
        confirmed = sum(1 for dtcs in dtc_data.values()
                       for d in dtcs if d.severity == "confirmed")
        pending = sum(1 for dtcs in dtc_data.values()
                     for d in dtcs if d.severity == "pending")

        parts = [f"Total: {total} DTCs"]
        if confirmed > 0:
            parts.append(f"🔴 Confirmed: {confirmed}")
        if pending > 0:
            parts.append(f"🟡 Pending: {pending}")
        parts.append(f"ECUs: {len(dtc_data)}")

        self.summary.setText("  ·  ".join(parts))
