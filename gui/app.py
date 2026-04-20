"""
BimmerTools Main Window — Premium sidebar navigation + content panels.
Features auto-discovery and auto-connect like BimmerCode/Bootmod3.
"""

import sys
import os
import threading
from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                              QStackedWidget, QPushButton, QLabel, QFrame,
                              QFileDialog, QApplication)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, pyqtSlot, QThread
from PyQt5.QtGui import QFont

from gui.theme import DARK_THEME
from gui.dashboard import DashboardPanel
from gui.coding_panel import CodingPanel
from gui.fsc_panel import FSCPanel
from gui.dtc_panel import DTCPanel
from gui.ecu_panel import ECUPanel, BackupPanel

from core.connection import ConnectionManager, ConnectionState
from core.discovery import ENETDiscovery
from bmw.vehicle import VehicleScanner
from bmw.coding import CodingManager
from bmw.fsc import FSCManager
from bmw.dtc import DTCManager
from bmw.ecu_db import IDriveVersion


class WorkerThread(QThread):
    """Generic worker thread for long-running operations."""
    finished = pyqtSignal(object)
    progress = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """BimmerTools main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("BimmerTools — BMW Coding & Diagnostics")
        self.setMinimumSize(1100, 700)
        self.resize(1320, 820)

        # Apply theme
        self.setStyleSheet(DARK_THEME)

        # Core components (lazy init on connect)
        self.conn_mgr = None
        self.vehicle_scanner = None
        self.coding_mgr = None
        self.fsc_mgr = None
        self.dtc_mgr = None
        self._worker = None
        self._idrive_version = IDriveVersion.NBT
        self._discovery = ENETDiscovery()

        self._build_ui()
        self._connect_signals()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ═══ Sidebar ═══
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # App title
        title = QLabel("BimmerTools")
        title.setObjectName("app_title")
        sidebar_layout.addWidget(title)

        subtitle = QLabel("BMW Coding & Diagnostics")
        subtitle.setObjectName("app_subtitle")
        sidebar_layout.addWidget(subtitle)

        # Separator
        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.HLine)
        sidebar_layout.addWidget(sep)

        # Nav buttons
        self.nav_buttons = []
        nav_items = [
            ("🏠   Dashboard", 0),
            ("⚙️   Coding", 1),
            ("🔑   FSC Codes", 2),
            ("🔧   DTCs", 3),
            ("📋   ECU Info", 4),
            ("💾   Backup", 5),
        ]

        for label, index in nav_items:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=index: self._switch_panel(i))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        self.nav_buttons[0].setChecked(True)
        sidebar_layout.addStretch()

        # Version
        ver = QLabel("v2.1.0 — Auto-Connect")
        ver.setObjectName("sidebar_version")
        sidebar_layout.addWidget(ver)

        main_layout.addWidget(sidebar)

        # ═══ Content Area ═══
        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)

        # Top bar
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(20, 0, 20, 0)

        self.conn_indicator = QLabel("● Disconnected")
        self.conn_indicator.setObjectName("conn_status")
        self.conn_indicator.setProperty("state", "disconnected")
        topbar_layout.addWidget(self.conn_indicator)

        topbar_layout.addStretch()

        self.vin_display = QLabel("")
        self.vin_display.setStyleSheet(
            "color: #384858; font-size: 11px; font-family: 'SF Mono', monospace;")
        topbar_layout.addWidget(self.vin_display)

        content.addWidget(topbar)

        # Stacked panels
        self.panel_stack = QStackedWidget()

        self.dashboard = DashboardPanel()
        self.coding_panel = CodingPanel()
        self.fsc_panel = FSCPanel()
        self.dtc_panel = DTCPanel()
        self.ecu_panel = ECUPanel()
        self.backup_panel = BackupPanel()

        self.panel_stack.addWidget(self.dashboard)      # 0
        self.panel_stack.addWidget(self.coding_panel)    # 1
        self.panel_stack.addWidget(self.fsc_panel)       # 2
        self.panel_stack.addWidget(self.dtc_panel)       # 3
        self.panel_stack.addWidget(self.ecu_panel)       # 4
        self.panel_stack.addWidget(self.backup_panel)     # 5

        content.addWidget(self.panel_stack)
        main_layout.addLayout(content, stretch=1)

    def _connect_signals(self):
        # Dashboard
        self.dashboard.connect_requested.connect(self._on_connect)
        self.dashboard.auto_connect_requested.connect(self._on_auto_connect)
        self.dashboard.disconnect_requested.connect(self._on_disconnect)
        self.dashboard.scan_requested.connect(self._on_scan_ecus)

        # Coding
        self.coding_panel.read_coding.connect(self._on_read_coding)
        self.coding_panel.write_coding.connect(self._on_write_param)

        # FSC
        self.fsc_panel.scan_requested.connect(self._on_scan_fsc)
        self.fsc_panel.backup_requested.connect(self._on_backup_fsc)

        # DTC
        self.dtc_panel.read_requested.connect(self._on_read_dtc)
        self.dtc_panel.read_all_requested.connect(self._on_read_all_dtc)
        self.dtc_panel.clear_requested.connect(self._on_clear_dtc)

        # ECU
        self.ecu_panel.scan_requested.connect(self._on_scan_ecus)

        # Backup
        self.backup_panel.backup_requested.connect(self._on_full_backup)

    def _switch_panel(self, index):
        self.panel_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

    def _log(self, msg):
        self.dashboard.log(msg)

    # ═══ Auto-Connect ═══

    def _on_auto_connect(self):
        """Auto-discover BMW on the network and connect."""
        self._log("🔍 Auto-discovering BMW vehicle...")
        self.dashboard.set_connecting()
        self.conn_indicator.setText("● Searching...")
        self.conn_indicator.setProperty("state", "connecting")
        self.conn_indicator.style().unpolish(self.conn_indicator)
        self.conn_indicator.style().polish(self.conn_indicator)

        def do_discover_and_connect():
            # Phase 1: Discover
            discovered_ip = self._discovery.quick_discover(
                callback=lambda msg: self._log_threadsafe(msg))

            if not discovered_ip:
                return None

            # Phase 2: Connect
            self.conn_mgr = ConnectionManager(discovered_ip)

            if not self.conn_mgr.connect():
                return None

            # Phase 3: Read vehicle info
            self.vehicle_scanner = VehicleScanner(self.conn_mgr)
            vehicle_data = self.vehicle_scanner.read_vehicle_info()
            hu_info = self.vehicle_scanner.detect_head_unit()

            return discovered_ip, vehicle_data, hu_info

        self._run_worker(do_discover_and_connect, self._on_auto_connected)

    def _log_threadsafe(self, msg):
        """Thread-safe logging via QTimer."""
        QTimer.singleShot(0, lambda: self._log(msg))

    def _on_auto_connected(self, result):
        if result is None:
            self.conn_indicator.setText("● Not Found")
            self.conn_indicator.setProperty("state", "disconnected")
            self.conn_indicator.style().unpolish(self.conn_indicator)
            self.conn_indicator.style().polish(self.conn_indicator)
            self.dashboard.set_connected(False)
            self._log("❌ No BMW vehicle found. Check ENET cable connection.")
            self._log("💡 Tip: Make sure the cable is plugged in and ignition is on")
            return

        discovered_ip, vehicle_data, hu_info = result

        self._log(f"✅ Auto-connected to BMW at {discovered_ip}")
        self._finalize_connection(hu_info, discovered_ip)

    # ═══ Manual Connection ═══

    def _on_connect(self, ip):
        self._log(f"🔌 Connecting to {ip}...")
        self.dashboard.set_connecting()
        self.conn_indicator.setText("● Connecting...")
        self.conn_indicator.setProperty("state", "connecting")
        self.conn_indicator.style().unpolish(self.conn_indicator)
        self.conn_indicator.style().polish(self.conn_indicator)

        self.conn_mgr = ConnectionManager(ip)
        self.conn_mgr.log_message.connect(self._log)

        def do_connect():
            if not self.conn_mgr.connect():
                return None
            self.vehicle_scanner = VehicleScanner(self.conn_mgr)
            vehicle_data = self.vehicle_scanner.read_vehicle_info()
            hu_info = self.vehicle_scanner.detect_head_unit()
            return ip, vehicle_data, hu_info

        self._run_worker(do_connect, self._on_manual_connected)

    def _on_manual_connected(self, result):
        if result is None:
            self.conn_indicator.setText("● Connection Failed")
            self.conn_indicator.setProperty("state", "disconnected")
            self.conn_indicator.style().unpolish(self.conn_indicator)
            self.conn_indicator.style().polish(self.conn_indicator)
            self.dashboard.set_connected(False)
            return

        ip, vehicle_data, hu_info = result
        self._finalize_connection(hu_info, ip)

    def _finalize_connection(self, hu_info, ip):
        """Shared post-connection setup for both auto and manual connect."""
        self.conn_indicator.setText("● Connected")
        self.conn_indicator.setProperty("state", "connected")
        self.conn_indicator.style().unpolish(self.conn_indicator)
        self.conn_indicator.style().polish(self.conn_indicator)

        vin_info = getattr(self.vehicle_scanner, 'vin_info', {})

        # Enrich with head unit info
        vin_info['head_unit'] = hu_info.get('type', 'NBT')
        vin_info['idrive_version'] = hu_info.get('idrive_version', '4.x')
        vin_info['hu_address'] = hu_info.get('address', 0x63)
        vin_info['discovered_ip'] = ip

        # Store iDrive version for managers
        self._idrive_version = hu_info.get('idrive_enum', IDriveVersion.NBT)

        self.dashboard.set_connected(True, vin_info)

        # Update FSC panel with iDrive info
        self.fsc_panel.set_idrive_info(vin_info['head_unit'],
                                        vin_info['idrive_version'])

        vin = vin_info.get('vin', 'N/A')
        model = vin_info.get('model', '')
        hu_type = hu_info.get('type', 'NBT')
        self.vin_display.setText(f"VIN: {vin}  ·  {model}  ·  {hu_type}  ·  {ip}")

        # Init managers with correct head unit address and iDrive version
        hu_addr = hu_info.get('address', 0x63)
        self.coding_mgr = CodingManager(self.conn_mgr)
        self.coding_mgr.set_idrive_version(self._idrive_version)
        self.fsc_mgr = FSCManager(self.conn_mgr, hu_addr, self._idrive_version)
        self.dtc_mgr = DTCManager(self.conn_mgr)

        self._log(f"✅ Vehicle info loaded — {hu_type} Head Unit detected at {ip}")

    def _on_disconnect(self):
        if self.conn_mgr:
            self.conn_mgr.disconnect()
        self.conn_indicator.setText("● Disconnected")
        self.conn_indicator.setProperty("state", "disconnected")
        self.conn_indicator.style().unpolish(self.conn_indicator)
        self.conn_indicator.style().polish(self.conn_indicator)
        self.dashboard.set_connected(False)
        self.vin_display.setText("")

    # ═══ ECU Scan ═══

    def _on_scan_ecus(self):
        if not self.vehicle_scanner:
            self._log("❌ Not connected")
            return
        self._log("🔍 Scanning ECUs...")

        def do_scan():
            return self.vehicle_scanner.scan_ecus()

        def on_done(ecus):
            hu_addr = getattr(self.vehicle_scanner, 'head_unit_addr', 0x63)
            self.ecu_panel.populate_ecus(ecus, hu_addr)
            self.dashboard.update_stats(ecus=len(ecus))
            self._log(f"✅ Found {len(ecus)} ECUs")

        self._run_worker(do_scan, on_done)

    # ═══ Coding ═══

    def _on_read_coding(self, ecu_name):
        if not self.coding_mgr:
            self._log("❌ Not connected")
            return
        self._log(f"📖 Reading coding from {ecu_name}...")

        def do_read():
            blocks = self.coding_mgr.read_coding(ecu_name)
            params = self.coding_mgr.get_parameter_values(ecu_name)
            return blocks, params

        def on_done(result):
            blocks, params = result
            self.coding_panel.populate_params(params)
            self.coding_panel.set_expert_data(blocks)
            available = sum(1 for p in params if p.get("available"))
            self.dashboard.update_stats(coding=available)
            self._log(f"✅ {ecu_name}: {len(blocks)} CAFD blocks, {available} params")

        self._run_worker(do_read, on_done)

    def _on_write_param(self, ecu_name, param_name, value):
        if not self.coding_mgr:
            return
        self._log(f"💾 Writing {param_name} = {value}...")
        from bmw.coding import PARAMS_BY_ECU
        params = PARAMS_BY_ECU.get(ecu_name, [])
        param = next((p for p in params if p.name == param_name), None)
        if param:
            def do_write():
                return self.coding_mgr.write_parameter(ecu_name, param, value)

            def on_done(result):
                ok, msg = result
                if ok:
                    self._log(f"✅ {param_name} written: {msg}")
                else:
                    self._log(f"❌ Write failed: {msg}")

            self._run_worker(do_write, on_done)

    # ═══ FSC ═══

    def _on_scan_fsc(self):
        if not self.fsc_mgr:
            self._log("❌ Not connected")
            return
        self._log("🔑 Scanning FSC codes...")

        def do_scan():
            return self.fsc_mgr.scan_fsc_status()

        def on_done(entries):
            self.fsc_panel.populate_fsc(entries)
            summary = self.fsc_mgr.get_summary()
            self.dashboard.update_stats(fsc=summary["active"])
            self._log(f"✅ FSC: {summary['active']} active, "
                     f"{summary['inactive']} inactive")

        self._run_worker(do_scan, on_done)

    def _on_backup_fsc(self):
        if not self.fsc_mgr:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save FSC Backup", "fsc_backup.json", "JSON (*.json)")
        if path:
            self.fsc_mgr.backup_fsc(path)
            self._log(f"💾 FSC backup saved: {path}")

    # ═══ DTC ═══

    def _on_read_dtc(self, addr):
        if not self.dtc_mgr:
            return
        self._log(f"🔧 Reading DTCs from 0x{addr:02X}...")

        def do_read():
            dtcs = self.dtc_mgr.read_dtcs(addr)
            return {addr: dtcs}

        def on_done(result):
            self.dtc_panel.populate_dtcs(result)
            total = sum(len(d) for d in result.values())
            self.dashboard.update_stats(dtcs=total)
            self._log(f"✅ {total} DTCs found")

        self._run_worker(do_read, on_done)

    def _on_read_all_dtc(self):
        if not self.dtc_mgr or not self.vehicle_scanner:
            return
        self._log("🔧 Reading DTCs from all ECUs...")

        def do_read():
            ecus = self.vehicle_scanner.alive_ecus
            if not ecus:
                ecus = [{"address": 0x63}]
            return self.dtc_mgr.read_all_ecus(ecus)

        def on_done(result):
            self.dtc_panel.populate_dtcs(result)
            total = sum(len(d) for d in result.values())
            self.dashboard.update_stats(dtcs=total)
            self._log(f"✅ {total} DTCs across {len(result)} ECUs")

        self._run_worker(do_read, on_done)

    def _on_clear_dtc(self, addr):
        if not self.dtc_mgr:
            return
        ok = self.dtc_mgr.clear_dtcs(addr if addr else None)
        if ok:
            self._log("✅ DTCs cleared")
        else:
            self._log("❌ Failed to clear DTCs")

    # ═══ Backup ═══

    def _on_full_backup(self):
        if not self.coding_mgr:
            self._log("❌ Not connected")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Full Backup", "bimmertools_backup.json", "JSON (*.json)")
        if path:
            self.coding_mgr.save_backup(path)
            self._log(f"💾 Full backup saved: {path}")

    # ═══ Worker Thread Helper ═══

    def _run_worker(self, func, callback):
        self._worker = WorkerThread(func)
        self._worker.finished.connect(callback)
        self._worker.error.connect(lambda e: self._log(f"❌ Error: {e}"))
        self._worker.start()
