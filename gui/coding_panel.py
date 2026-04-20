"""
Coding Panel — Premium BimmerCode-style Normal + Expert mode.
With risk indicators, NBT Evo availability badges, and collapsible categories.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QPushButton, QScrollArea, QComboBox,
                              QTabWidget, QTextEdit, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve
from gui.widgets import CodingRow, ToggleSwitch, InfoBadge
from bmw.coding import PARAMS_BY_ECU, PARAMS_BY_CATEGORY, ECU_TARGETS


class CollapsibleCategory(QFrame):
    """Collapsible category header for grouping parameters."""

    def __init__(self, title, count=0, parent=None):
        super().__init__(parent)
        self._expanded = True
        self._items = []
        self.setCursor(Qt.PointingHandCursor)

        self.setStyleSheet(
            "background: transparent; border: none; margin-top: 6px;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self.arrow = QLabel("▼")
        self.arrow.setStyleSheet(
            "font-size: 8px; color: #384858; background: transparent; "
            "border: none; padding-right: 4px;")
        layout.addWidget(self.arrow)

        self.title_label = QLabel(f"  {title}")
        self.title_label.setStyleSheet(
            "font-size: 12px; font-weight: bold; color: #64B5F6; "
            "letter-spacing: 0.5px; background: transparent; border: none;")
        layout.addWidget(self.title_label)

        self.count_label = QLabel(f"{count}")
        self.count_label.setStyleSheet(
            "font-size: 10px; color: #2A3848; "
            "background: rgba(28, 45, 63, 0.4); "
            "padding: 1px 8px; border-radius: 8px; border: none;")
        layout.addWidget(self.count_label)
        layout.addStretch()

    def mousePressEvent(self, event):
        self._expanded = not self._expanded
        self.arrow.setText("▼" if self._expanded else "▶")
        for item in self._items:
            item.setVisible(self._expanded)

    def add_item(self, widget):
        self._items.append(widget)


class CodingPanel(QWidget):
    """CAFD Coding interface with Normal and Expert modes."""

    read_coding = pyqtSignal(str)     # ecu_name
    write_coding = pyqtSignal(str, str, object)  # ecu, param_name, value

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._current_ecu = None

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # ── Header ──
        header = QHBoxLayout()
        title = QLabel("⚙️  Coding")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #F0F4F8; "
            "letter-spacing: 0.5px;")
        header.addWidget(title)

        header.addStretch()

        # ECU selector
        ecu_label = QLabel("TARGET ECU")
        ecu_label.setStyleSheet(
            "color: #384858; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1px;")
        header.addWidget(ecu_label)

        self.ecu_combo = QComboBox()
        for name in ECU_TARGETS.keys():
            addr = ECU_TARGETS[name]
            self.ecu_combo.addItem(f"{name} (0x{addr:02X})", name)
        self.ecu_combo.currentIndexChanged.connect(self._on_ecu_changed)
        header.addWidget(self.ecu_combo)

        self.btn_read = QPushButton("📖  Read Coding")
        self.btn_read.setObjectName("btn_blue")
        self.btn_read.clicked.connect(self._on_read)
        header.addWidget(self.btn_read)

        layout.addLayout(header)

        # ── Tabs: Normal / Expert ──
        self.tabs = QTabWidget()

        # Normal Mode
        self.normal_tab = QWidget()
        self._build_normal_tab()
        self.tabs.addTab(self.normal_tab, "🎛️  Normal Mode")

        # Expert Mode
        self.expert_tab = QWidget()
        self._build_expert_tab()
        self.tabs.addTab(self.expert_tab, "🔧  Expert Mode")

        layout.addWidget(self.tabs, stretch=1)

        # ── Bottom Actions ──
        actions = QHBoxLayout()
        actions.setSpacing(10)

        self.btn_write = QPushButton("💾  Write Coding")
        self.btn_write.setObjectName("btn_green")
        self.btn_write.clicked.connect(self._on_write_all)
        actions.addWidget(self.btn_write)

        self.btn_restore = QPushButton("↩️  Restore Backup")
        self.btn_restore.setObjectName("btn_secondary")
        actions.addWidget(self.btn_restore)

        actions.addStretch()

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #384858; font-size: 11px;")
        actions.addWidget(self.status_label)

        layout.addLayout(actions)

    def _build_normal_tab(self):
        layout = QVBoxLayout(self.normal_tab)
        layout.setContentsMargins(0, 8, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self.normal_content = QWidget()
        self.normal_layout = QVBoxLayout(self.normal_content)
        self.normal_layout.setSpacing(6)
        self.normal_layout.setAlignment(Qt.AlignTop)

        # Placeholder
        self.normal_placeholder = QLabel(
            "Select an ECU and click 'Read Coding' to load parameters")
        self.normal_placeholder.setStyleSheet(
            "color: #2A3848; font-size: 14px; padding: 40px;")
        self.normal_placeholder.setAlignment(Qt.AlignCenter)
        self.normal_layout.addWidget(self.normal_placeholder)

        scroll.setWidget(self.normal_content)
        layout.addWidget(scroll)

    def _build_expert_tab(self):
        layout = QVBoxLayout(self.expert_tab)
        layout.setContentsMargins(0, 8, 0, 0)

        info = QLabel("⚠️  Expert Mode — Edit raw CAFD hex data. Use with caution!")
        info.setStyleSheet(
            "color: #FFD740; font-size: 12px; padding: 10px 14px; "
            "background: rgba(255, 215, 64, 0.05); border-radius: 10px; "
            "border: 1px solid rgba(255, 215, 64, 0.12);")
        layout.addWidget(info)

        self.expert_text = QTextEdit()
        self.expert_text.setStyleSheet("""
            QTextEdit {
                background-color: rgba(8, 12, 20, 0.95); 
                border: 1px solid rgba(28, 45, 63, 0.5);
                border-radius: 12px; padding: 14px; color: #64B5F6;
                font-family: 'SF Mono', 'Fira Code', 'JetBrains Mono', monospace;
                font-size: 12px;
            }
        """)
        self.expert_text.setPlaceholderText("CAFD hex data will appear here after reading coding...")
        layout.addWidget(self.expert_text)

    def _on_ecu_changed(self, index):
        self._current_ecu = self.ecu_combo.currentData()

    def _on_read(self):
        ecu = self.ecu_combo.currentData()
        if ecu:
            self.read_coding.emit(ecu)

    def _on_write_all(self):
        reply = QMessageBox.warning(
            self, "Write Coding",
            "⚠️ Writing coding data to ECU.\n\n"
            "This will modify your vehicle's configuration.\n"
            "A backup will be created automatically.\n\n"
            "Are you sure?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.status_label.setText("Writing...")

    def populate_params(self, param_data: list):
        """Fill Normal Mode with parameter rows grouped in collapsible categories."""
        # Clear existing
        while self.normal_layout.count():
            child = self.normal_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        if not param_data:
            label = QLabel("No coding parameters found for this ECU")
            label.setStyleSheet("color: #2A3848; padding: 40px;")
            label.setAlignment(Qt.AlignCenter)
            self.normal_layout.addWidget(label)
            return

        # Count stats
        available = sum(1 for pd in param_data if pd.get("available"))
        evo_only = sum(1 for pd in param_data if pd.get("evo_only"))

        # Stats bar
        stats_parts = [f"📊  {available} available", f"{len(param_data)} total"]
        if evo_only:
            stats_parts.append(f"{evo_only} NBT Evo only")
        stats = QLabel("  ·  ".join(stats_parts))
        stats.setStyleSheet(
            "color: #506070; font-size: 11px; padding: 8px 14px; "
            "background: rgba(15, 25, 35, 0.7); border-radius: 8px; "
            "border: 1px solid rgba(28, 45, 63, 0.4);")
        self.normal_layout.addWidget(stats)

        # Group by category
        categories = {}
        for pd in param_data:
            cat = pd["param"].category
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(pd)

        for cat_name, items in categories.items():
            # Collapsible category header
            cat_header = CollapsibleCategory(cat_name, len(items))
            self.normal_layout.addWidget(cat_header)

            for pd in items:
                row = CodingRow(pd)
                row.value_changed.connect(
                    lambda name, val: self.write_coding.emit(
                        self._current_ecu, name, val))
                self.normal_layout.addWidget(row)
                cat_header.add_item(row)

        self.normal_layout.addStretch()
        self.status_label.setText(f"Loaded {available}/{len(param_data)} parameters")

    def set_expert_data(self, coding_blocks: dict):
        """Show raw hex data in Expert Mode."""
        lines = []
        for did, data in sorted(coding_blocks.items()):
            lines.append(f"═══ DID 0x{did:04X} ({len(data)} bytes) ═══")
            for i in range(0, len(data), 16):
                chunk = data[i:i+16]
                hex_str = ' '.join(f'{b:02X}' for b in chunk)
                ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
                lines.append(f"  {i:04X}  {hex_str:<48}  |{ascii_str}|")
            lines.append("")
        self.expert_text.setText('\n'.join(lines))
