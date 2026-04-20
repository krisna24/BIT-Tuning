"""
Dashboard Panel — Premium home screen with auto-connect, vehicle info, iDrive detection.
Features one-click auto-discovery like BimmerCode/Bootmod3.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QPushButton, QGridLayout, QLineEdit,
                              QSizePolicy, QProgressBar)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont

from gui.widgets import StatCard, StatusDot, LogConsole, InfoBadge


class DashboardPanel(QWidget):
    """Main dashboard / home screen with auto-discovery."""

    connect_requested = pyqtSignal(str)  # IP address
    auto_connect_requested = pyqtSignal()  # Auto-discover & connect
    disconnect_requested = pyqtSignal()
    scan_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # ── Title Row ──
        title_row = QHBoxLayout()
        title = QLabel("🏠 Dashboard")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        title_row.addWidget(title)
        title_row.addStretch()

        self.idrive_badge = InfoBadge("iDrive —", "#506070")
        title_row.addWidget(self.idrive_badge)
        layout.addLayout(title_row)

        # ── Connection Card (Glass) ──
        conn_card = QFrame()
        conn_card.setObjectName("glass_card")
        conn_card.setStyleSheet("""
            QFrame#glass_card {
                background: qlineargradient(x1:0, y1:0, x2:0.5, y2:1,
                    stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.8));
                border: 1px solid rgba(28, 45, 63, 0.4);
                border-radius: 16px;
            }
            QFrame#glass_card:hover {
                border-color: rgba(42, 69, 96, 0.5);
            }
        """)
        conn_layout = QVBoxLayout(conn_card)
        conn_layout.setContentsMargins(22, 18, 22, 18)
        conn_layout.setSpacing(14)

        # Connection header
        conn_header = QHBoxLayout()
        conn_icon = QLabel("🔌")
        conn_icon.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        conn_header.addWidget(conn_icon)

        conn_title = QLabel("Connection")
        conn_title.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.3px; background: transparent; border: none;")
        conn_header.addWidget(conn_title)
        conn_header.addStretch()

        self.conn_dot = StatusDot("#FF5252", 8)
        conn_header.addWidget(self.conn_dot)

        self.conn_status = QLabel("Disconnected")
        self.conn_status.setStyleSheet(
            "color: #FF5252; font-size: 11px; font-weight: bold; "
            "background: rgba(255, 82, 82, 0.06); padding: 4px 14px; "
            "border-radius: 12px; border: 1px solid rgba(255, 82, 82, 0.12);")
        conn_header.addWidget(self.conn_status)
        conn_layout.addLayout(conn_header)

        # ── Auto-Connect row (primary action) ──
        auto_row = QHBoxLayout()
        auto_row.setSpacing(10)

        self.btn_auto_connect = QPushButton("🚗  Auto Connect")
        self.btn_auto_connect.setObjectName("btn_primary")
        self.btn_auto_connect.setStyleSheet("""
            QPushButton#btn_primary {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1E88E5, stop:0.5 #5C6BC0, stop:1 #7C4DFF);
                color: white; border: none; border-radius: 12px;
                padding: 12px 28px; font-weight: bold; font-size: 14px;
                letter-spacing: 0.5px;
            }
            QPushButton#btn_primary:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #42A5F5, stop:0.5 #7986CB, stop:1 #B388FF);
            }
            QPushButton#btn_primary:disabled {
                background: rgba(15, 25, 35, 0.8);
                color: #2A3848;
                border: 1px solid rgba(28, 45, 63, 0.4);
            }
        """)
        self.btn_auto_connect.setMinimumWidth(180)
        self.btn_auto_connect.setMinimumHeight(44)
        self.btn_auto_connect.clicked.connect(self._on_auto_connect)
        auto_row.addWidget(self.btn_auto_connect)

        self.btn_disconnect = QPushButton("Disconnect")
        self.btn_disconnect.setObjectName("btn_secondary")
        self.btn_disconnect.clicked.connect(self.disconnect_requested.emit)
        self.btn_disconnect.setEnabled(False)
        auto_row.addWidget(self.btn_disconnect)

        auto_row.addStretch()

        # Discovery status
        self.discovery_status = QLabel("")
        self.discovery_status.setStyleSheet(
            "color: #506070; font-size: 11px; "
            "background: transparent; border: none;")
        auto_row.addWidget(self.discovery_status)

        conn_layout.addLayout(auto_row)

        # ── Manual IP row (collapsible advanced) ──
        self.manual_frame = QFrame()
        self.manual_frame.setStyleSheet(
            "background: rgba(8, 12, 20, 0.5); border: 1px solid rgba(28, 45, 63, 0.3); "
            "border-radius: 10px;")
        manual_layout = QHBoxLayout(self.manual_frame)
        manual_layout.setContentsMargins(14, 8, 14, 8)
        manual_layout.setSpacing(8)

        manual_label = QLabel("Manual IP")
        manual_label.setStyleSheet(
            "color: #2A3848; font-size: 9px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1px; "
            "background: transparent; border: none;")
        manual_layout.addWidget(manual_label)

        self.ip_input = QLineEdit("169.254.199.99")
        self.ip_input.setStyleSheet("""
            QLineEdit {
                background: rgba(8, 12, 20, 0.8); border: 1px solid rgba(28, 45, 63, 0.4);
                border-radius: 6px; padding: 6px 10px; color: #7B8D9F;
                max-width: 180px; font-size: 12px; font-family: 'SF Mono', monospace;
            }
            QLineEdit:focus { border-color: #2196F3; color: #F0F4F8; }
        """)
        manual_layout.addWidget(self.ip_input)

        self.btn_manual = QPushButton("Connect")
        self.btn_manual.setObjectName("btn_secondary")
        self.btn_manual.setFixedSize(80, 30)
        self.btn_manual.clicked.connect(self._on_manual_connect)
        manual_layout.addWidget(self.btn_manual)

        manual_layout.addStretch()

        conn_layout.addWidget(self.manual_frame)
        layout.addWidget(conn_card)

        # ── Vehicle Info Card (M-accent) ──
        self.vehicle_card = QFrame()
        self.vehicle_card.setObjectName("m_card")
        self.vehicle_card.setStyleSheet("""
            QFrame#m_card {
                background: qlineargradient(x1:0, y1:0, x2:0.5, y2:1,
                    stop:0 rgba(15, 25, 35, 0.9), stop:0.5 rgba(12, 24, 34, 0.85),
                    stop:1 rgba(15, 25, 35, 0.9));
                border: 1px solid rgba(28, 45, 63, 0.4);
                border-top: 2px solid qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1E88E5, stop:0.5 #7C4DFF, stop:1 #E53935);
                border-radius: 16px;
            }
        """)
        vehicle_layout = QVBoxLayout(self.vehicle_card)
        vehicle_layout.setContentsMargins(22, 18, 22, 18)
        vehicle_layout.setSpacing(10)

        # Vehicle header
        v_header = QHBoxLayout()
        v_icon = QLabel("🚗")
        v_icon.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        v_header.addWidget(v_icon)

        v_title = QLabel("Vehicle Information")
        v_title.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #F0F4F8; "
            "background: transparent; border: none;")
        v_header.addWidget(v_title)
        v_header.addStretch()

        self.hu_badge = InfoBadge("NBT HU", "#7C4DFF")
        self.hu_badge.setVisible(False)
        v_header.addWidget(self.hu_badge)
        vehicle_layout.addLayout(v_header)

        # Vehicle details grid
        details_grid = QGridLayout()
        details_grid.setSpacing(10)
        details_grid.setColumnMinimumWidth(0, 70)

        # VIN
        vin_label = QLabel("VIN")
        vin_label.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1.2px; "
            "background: transparent; border: none;")
        details_grid.addWidget(vin_label, 0, 0)

        self.vin_label = QLabel("Not connected")
        self.vin_label.setStyleSheet(
            "color: #6B7D8F; font-size: 14px; font-family: 'SF Mono', monospace; "
            "background: transparent; border: none;")
        details_grid.addWidget(self.vin_label, 0, 1)

        # Model
        model_title = QLabel("MODEL")
        model_title.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1.2px; "
            "background: transparent; border: none;")
        details_grid.addWidget(model_title, 1, 0)

        self.model_label = QLabel("—")
        self.model_label.setStyleSheet(
            "color: #64B5F6; font-size: 14px; font-weight: bold; "
            "background: transparent; border: none;")
        details_grid.addWidget(self.model_label, 1, 1)

        # Year / Plant
        extra_label = QLabel("INFO")
        extra_label.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1.2px; "
            "background: transparent; border: none;")
        details_grid.addWidget(extra_label, 2, 0)

        self.vehicle_details = QLabel("—")
        self.vehicle_details.setStyleSheet(
            "color: #506070; font-size: 12px; "
            "background: transparent; border: none;")
        self.vehicle_details.setWordWrap(True)
        details_grid.addWidget(self.vehicle_details, 2, 1)

        # iDrive version
        idrive_title = QLabel("iDRIVE")
        idrive_title.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1.2px; "
            "background: transparent; border: none;")
        details_grid.addWidget(idrive_title, 3, 0)

        self.idrive_label = QLabel("—")
        self.idrive_label.setStyleSheet(
            "color: #B388FF; font-size: 12px; font-weight: bold; "
            "background: transparent; border: none;")
        details_grid.addWidget(self.idrive_label, 3, 1)

        details_grid.setColumnStretch(1, 1)
        vehicle_layout.addLayout(details_grid)
        layout.addWidget(self.vehicle_card)

        # ── Quick Stats ──
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)

        self.stat_ecus = StatCard("ECUs Found", "—", "📡", "#2196F3")
        stats_row.addWidget(self.stat_ecus)

        self.stat_dtcs = StatCard("DTCs", "—", "🔧", "#FF5252")
        stats_row.addWidget(self.stat_dtcs)

        self.stat_fsc = StatCard("FSC Active", "—", "🔑", "#FFD740")
        stats_row.addWidget(self.stat_fsc)

        self.stat_coding = StatCard("Coding Params", "—", "⚙️", "#7C4DFF")
        stats_row.addWidget(self.stat_coding)

        layout.addLayout(stats_row)

        # ── Quick Actions ──
        actions_row = QHBoxLayout()
        actions_row.setSpacing(10)

        btn_scan = QPushButton("🔍  Scan ECUs")
        btn_scan.setObjectName("btn_blue")
        btn_scan.clicked.connect(self.scan_requested.emit)
        btn_scan.setMinimumWidth(140)
        actions_row.addWidget(btn_scan)

        actions_row.addStretch()
        layout.addLayout(actions_row)

        # ── Log Console ──
        log_header = QHBoxLayout()
        log_icon = QLabel("📋")
        log_icon.setStyleSheet("font-size: 14px;")
        log_header.addWidget(log_icon)
        log_label = QLabel("Activity Log")
        log_label.setStyleSheet(
            "font-size: 11px; font-weight: bold; color: #384858; "
            "text-transform: uppercase; letter-spacing: 1px;")
        log_header.addWidget(log_label)
        log_header.addStretch()

        btn_clear_log = QPushButton("Clear")
        btn_clear_log.setObjectName("btn_secondary")
        btn_clear_log.setFixedSize(60, 28)
        btn_clear_log.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid rgba(28, 45, 63, 0.5);
                border-radius: 6px; padding: 2px 8px;
                color: #384858; font-size: 10px;
            }
            QPushButton:hover {
                border-color: rgba(42, 69, 96, 0.6); color: #7B8D9F;
            }
        """)
        btn_clear_log.clicked.connect(lambda: self.log_console.clear())
        log_header.addWidget(btn_clear_log)
        layout.addLayout(log_header)

        self.log_console = LogConsole()
        layout.addWidget(self.log_console, stretch=1)

    def _on_auto_connect(self):
        self.auto_connect_requested.emit()

    def _on_manual_connect(self):
        self.connect_requested.emit(self.ip_input.text())

    def set_discovery_status(self, text: str):
        """Update the discovery status text."""
        self.discovery_status.setText(text)

    def set_connecting(self):
        """Set UI to connecting state."""
        self.conn_dot.set_color("#FFD740", pulse=True)
        self.conn_status.setText("Connecting...")
        self.conn_status.setStyleSheet(
            "color: #FFD740; font-size: 11px; font-weight: bold; "
            "background: rgba(255, 215, 64, 0.06); padding: 4px 14px; "
            "border-radius: 12px; border: 1px solid rgba(255, 215, 64, 0.12);")
        self.btn_auto_connect.setEnabled(False)
        self.btn_auto_connect.setText("🔍  Searching...")
        self.btn_manual.setEnabled(False)

    def set_connected(self, connected: bool, vin_info: dict = None):
        if connected:
            self.conn_dot.set_color("#00E676", pulse=True)
            self.conn_status.setText("Connected")
            self.conn_status.setStyleSheet(
                "color: #00E676; font-size: 11px; font-weight: bold; "
                "background: rgba(0, 230, 118, 0.06); padding: 4px 14px; "
                "border-radius: 12px; border: 1px solid rgba(0, 230, 118, 0.12);")
            self.btn_auto_connect.setEnabled(False)
            self.btn_auto_connect.setText("🚗  Connected")
            self.btn_manual.setEnabled(False)
            self.btn_disconnect.setEnabled(True)
            self.discovery_status.setText("")

            if vin_info:
                self.vin_label.setText(vin_info.get('vin', 'N/A'))
                self.vin_label.setStyleSheet(
                    "color: #F0F4F8; font-size: 14px; "
                    "font-family: 'SF Mono', monospace; "
                    "background: transparent; border: none;")

                model = vin_info.get('model', '')
                self.model_label.setText(f"{model}")

                plant = vin_info.get('plant', '')
                mfr = vin_info.get('manufacturer', 'BMW')
                year = vin_info.get('year', '')
                self.vehicle_details.setText(
                    f"Year: {year}  ·  Plant: {plant}  ·  {mfr}")

                # iDrive version
                hu_type = vin_info.get('head_unit', 'NBT')
                idrive_ver = vin_info.get('idrive_version', '4.x')
                self.idrive_label.setText(f"Version {idrive_ver} ({hu_type})")
                self.idrive_badge.setText(f"iDrive {idrive_ver}")
                self.idrive_badge.setStyleSheet(
                    "font-size: 9px; font-weight: bold; color: #B388FF; "
                    "background: rgba(124, 77, 255, 0.1); "
                    "padding: 3px 10px; border-radius: 8px; "
                    "border: 1px solid rgba(124, 77, 255, 0.2);")

                self.hu_badge.setText(f"{hu_type} HU")
                self.hu_badge.setVisible(True)

                # Update IP input with discovered IP
                discovered_ip = vin_info.get('discovered_ip', '')
                if discovered_ip:
                    self.ip_input.setText(discovered_ip)
        else:
            self.conn_dot.set_color("#FF5252", pulse=False)
            self.conn_status.setText("Disconnected")
            self.conn_status.setStyleSheet(
                "color: #FF5252; font-size: 11px; font-weight: bold; "
                "background: rgba(255, 82, 82, 0.06); padding: 4px 14px; "
                "border-radius: 12px; border: 1px solid rgba(255, 82, 82, 0.12);")
            self.btn_auto_connect.setEnabled(True)
            self.btn_auto_connect.setText("🚗  Auto Connect")
            self.btn_manual.setEnabled(True)
            self.btn_disconnect.setEnabled(False)
            self.vin_label.setText("Not connected")
            self.vin_label.setStyleSheet(
                "color: #6B7D8F; font-size: 14px; "
                "font-family: 'SF Mono', monospace; "
                "background: transparent; border: none;")
            self.model_label.setText("—")
            self.vehicle_details.setText("—")
            self.idrive_label.setText("—")
            self.hu_badge.setVisible(False)
            self.idrive_badge.setText("iDrive —")
            self.idrive_badge.setStyleSheet(
                "font-size: 9px; font-weight: bold; color: #506070; "
                "background: rgba(80, 96, 112, 0.08); "
                "padding: 3px 10px; border-radius: 8px; "
                "border: 1px solid rgba(80, 96, 112, 0.12);")
            self.discovery_status.setText("")

    def update_stats(self, ecus=None, dtcs=None, fsc=None, coding=None):
        if ecus is not None:
            self.stat_ecus.set_value(ecus)
        if dtcs is not None:
            self.stat_dtcs.set_value(dtcs)
        if fsc is not None:
            self.stat_fsc.set_value(fsc)
        if coding is not None:
            self.stat_coding.set_value(coding)

    def log(self, message: str):
        self.log_console.log(message)
