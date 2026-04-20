"""
BimmerTools Dark Theme — Premium BMW-inspired styling.
Glassmorphism, M-color accents, micro-animations, glow effects.
"""

# BMW M-Sport color palette
BMW_BLUE = "#1E88E5"
BMW_BLUE_DARK = "#1565C0"
BMW_PURPLE = "#7C4DFF"
BMW_RED = "#E53935"
BMW_CYAN = "#00E5FF"

# Background palette
BG_DEEPEST = "#05080E"
BG_PRIMARY = "#0A0F1A"
BG_CARD = "#0F1923"
BG_CARD_HOVER = "#142231"
BG_ELEVATED = "#172A3A"
BG_HIGHLIGHT = "#1A3050"

# Text palette
TEXT_PRIMARY = "#F0F4F8"
TEXT_SECONDARY = "#8899AA"
TEXT_MUTED = "#506070"

# Accent palette
ACCENT_BLUE = "#2196F3"
ACCENT_GREEN = "#00E676"
ACCENT_RED = "#FF5252"
ACCENT_YELLOW = "#FFD740"
ACCENT_ORANGE = "#FF9100"

# Border
BORDER_DEFAULT = "#1C2D3F"
BORDER_HOVER = "#2A4560"
BORDER_ACTIVE = "#2196F3"


DARK_THEME = """
/* ═══════════════════════════════════════════════ */
/* BimmerTools Premium Dark Theme v2              */
/* BMW M-Sport Inspired — Glassmorphism Edition   */
/* ═══════════════════════════════════════════════ */

QMainWindow {
    background-color: #05080E;
}

QWidget {
    color: #F0F4F8;
    font-family: 'SF Pro Display', 'Segoe UI', 'Helvetica Neue', sans-serif;
    font-size: 13px;
}

/* ── Sidebar ── */
#sidebar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0D1520, stop:0.5 #0A1018, stop:1 #080C14);
    border-right: 1px solid rgba(28, 45, 63, 0.6);
    min-width: 230px;
    max-width: 230px;
}

#sidebar QPushButton {
    text-align: left;
    padding: 13px 18px;
    border: none;
    border-radius: 10px;
    margin: 2px 12px;
    font-size: 13px;
    color: #6B7D8F;
    background: transparent;
    border-left: 3px solid transparent;
}

#sidebar QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(33, 150, 243, 0.1), stop:0.6 rgba(124, 77, 255, 0.04), stop:1 transparent);
    color: #C8D8E8;
    border-left: 3px solid rgba(33, 150, 243, 0.4);
}

#sidebar QPushButton:checked,
#sidebar QPushButton[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(33, 150, 243, 0.18), stop:0.5 rgba(124, 77, 255, 0.08), stop:1 transparent);
    color: #64B5F6;
    font-weight: bold;
    border-left: 3px solid qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2196F3, stop:1 #7C4DFF);
}

#app_title {
    color: #64B5F6;
    font-size: 21px;
    font-weight: bold;
    padding: 22px 18px 4px 18px;
    letter-spacing: 0.8px;
}

#app_subtitle {
    color: #384858;
    font-size: 9px;
    padding: 0 18px 18px 18px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

#sidebar_version {
    color: #2A3848;
    font-size: 9px;
    padding: 12px 18px;
    letter-spacing: 0.5px;
}

/* ── Top Bar ── */
#topbar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0D1520, stop:1 #0A1018);
    border-bottom: 1px solid rgba(28, 45, 63, 0.6);
    min-height: 54px;
    max-height: 54px;
}

#topbar QLabel {
    font-size: 12px;
}

#conn_status {
    font-weight: bold;
    font-size: 11px;
    padding: 6px 16px;
    border-radius: 16px;
    letter-spacing: 0.3px;
}

#conn_status[state="connected"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 230, 118, 0.14), stop:1 rgba(0, 230, 118, 0.06));
    color: #00E676;
    border: 1px solid rgba(0, 230, 118, 0.25);
}

#conn_status[state="disconnected"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(255, 82, 82, 0.14), stop:1 rgba(255, 82, 82, 0.06));
    color: #FF5252;
    border: 1px solid rgba(255, 82, 82, 0.25);
}

#conn_status[state="connecting"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(255, 215, 64, 0.14), stop:1 rgba(255, 215, 64, 0.06));
    color: #FFD740;
    border: 1px solid rgba(255, 215, 64, 0.25);
}

/* ── Cards — Glassmorphism ── */
.card, QFrame#card {
    background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
        stop:0 rgba(15, 25, 35, 0.95), stop:1 rgba(12, 21, 32, 0.9));
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-radius: 16px;
    padding: 18px;
}

.card:hover, QFrame#card:hover {
    border-color: rgba(42, 69, 96, 0.7);
    background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
        stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
}

/* ── Buttons ── */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #1E88E5, stop:1 #1565C0);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-weight: bold;
    font-size: 12px;
    letter-spacing: 0.3px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #42A5F5, stop:1 #1E88E5);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #1565C0, stop:1 #0D47A1);
}

QPushButton:disabled {
    background: #0F1923;
    color: #2A3848;
    border: 1px solid #1C2D3F;
}

QPushButton#btn_primary {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1E88E5, stop:0.5 #5C6BC0, stop:1 #7C4DFF);
}

QPushButton#btn_primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #42A5F5, stop:0.5 #7986CB, stop:1 #B388FF);
}

QPushButton#btn_danger {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #E53935, stop:1 #C62828);
}

QPushButton#btn_danger:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #FF5252, stop:1 #E53935);
}

QPushButton#btn_secondary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(20, 34, 49, 0.9), stop:1 rgba(15, 25, 35, 0.85));
    border: 1px solid rgba(28, 45, 63, 0.6);
    color: #7B8D9F;
}

QPushButton#btn_secondary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(26, 48, 80, 0.9), stop:1 rgba(20, 34, 49, 0.85));
    border-color: rgba(42, 69, 96, 0.8);
    color: #C8D8E8;
}

QPushButton#btn_green {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #00C853, stop:1 #00A843);
}

QPushButton#btn_green:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #00E676, stop:1 #00C853);
}

QPushButton#btn_blue {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1E88E5, stop:0.6 #5C6BC0, stop:1 #7C4DFF);
}

QPushButton#btn_blue:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #42A5F5, stop:0.6 #7986CB, stop:1 #B388FF);
}

/* ── Progress Bar ── */
QProgressBar {
    border: none;
    border-radius: 6px;
    background-color: #0F1923;
    text-align: center;
    height: 10px;
    color: #F0F4F8;
    font-size: 10px;
}

QProgressBar::chunk {
    border-radius: 6px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1E88E5, stop:0.5 #7C4DFF, stop:1 #00E5FF);
}

/* ── Scroll Area ── */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background-color: transparent;
    width: 5px;
    border-radius: 2px;
    margin: 4px 0;
}

QScrollBar::handle:vertical {
    background-color: rgba(28, 45, 63, 0.6);
    border-radius: 2px;
    min-height: 40px;
}

QScrollBar::handle:vertical:hover {
    background-color: rgba(42, 69, 96, 0.8);
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: transparent;
    height: 5px;
    border-radius: 2px;
}

QScrollBar::handle:horizontal {
    background-color: rgba(28, 45, 63, 0.6);
    border-radius: 2px;
    min-width: 40px;
}

QScrollBar::handle:horizontal:hover {
    background-color: rgba(42, 69, 96, 0.8);
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ── Text Areas / Log ── */
QTextEdit, QPlainTextEdit {
    background-color: #080C14;
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-radius: 12px;
    padding: 12px;
    color: #8899AA;
    font-family: 'SF Mono', 'Fira Code', 'JetBrains Mono', 'Consolas', monospace;
    font-size: 11px;
    selection-background-color: rgba(33, 150, 243, 0.3);
}

/* ── Combo Box ── */
QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
    border: 1px solid rgba(28, 45, 63, 0.6);
    border-radius: 8px;
    padding: 7px 14px;
    color: #F0F4F8;
    min-width: 140px;
    font-size: 12px;
}

QComboBox:hover {
    border-color: rgba(42, 69, 96, 0.8);
}

QComboBox:focus {
    border-color: #2196F3;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QComboBox QAbstractItemView {
    background-color: #0F1923;
    border: 1px solid rgba(28, 45, 63, 0.6);
    border-radius: 8px;
    selection-background-color: rgba(33, 150, 243, 0.25);
    selection-color: #64B5F6;
    padding: 4px;
}

QComboBox QAbstractItemView::item {
    padding: 6px 12px;
    border-radius: 4px;
}

/* ── Table / List ── */
QTableWidget, QListWidget {
    background-color: #080C14;
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-radius: 12px;
    gridline-color: rgba(15, 25, 35, 0.8);
    alternate-background-color: rgba(10, 16, 24, 0.8);
}

QTableWidget::item, QListWidget::item {
    padding: 10px 12px;
    border-bottom: 1px solid rgba(15, 25, 35, 0.8);
}

QTableWidget::item:selected, QListWidget::item:selected {
    background: rgba(33, 150, 243, 0.15);
    color: #64B5F6;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0F1923, stop:1 #0C1520);
    border: none;
    border-bottom: 1px solid rgba(28, 45, 63, 0.5);
    border-right: 1px solid rgba(15, 25, 35, 0.5);
    padding: 10px 12px;
    font-weight: bold;
    font-size: 10px;
    color: #506070;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── Tab Widget ── */
QTabWidget::pane {
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-radius: 12px;
    background: #080C14;
    top: -1px;
}

QTabBar::tab {
    background: rgba(15, 25, 35, 0.8);
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-bottom: none;
    padding: 10px 22px;
    margin-right: 2px;
    border-radius: 10px 10px 0 0;
    color: #506070;
    font-size: 12px;
}

QTabBar::tab:hover {
    color: #8899AA;
    background: rgba(20, 34, 49, 0.9);
}

QTabBar::tab:selected {
    background: #080C14;
    color: #64B5F6;
    font-weight: bold;
    border-bottom: 2px solid qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #2196F3, stop:1 #7C4DFF);
}

/* ── Group Box ── */
QGroupBox {
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-radius: 12px;
    margin-top: 8px;
    padding-top: 20px;
    font-weight: bold;
    color: #64B5F6;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 10px;
}

/* ── Line Edit ── */
QLineEdit {
    background-color: rgba(8, 12, 20, 0.9);
    border: 1px solid rgba(28, 45, 63, 0.6);
    border-radius: 8px;
    padding: 8px 14px;
    color: #F0F4F8;
    font-size: 13px;
    selection-background-color: rgba(33, 150, 243, 0.3);
}

QLineEdit:hover {
    border-color: rgba(42, 69, 96, 0.8);
}

QLineEdit:focus {
    border-color: #2196F3;
}

/* ── Tooltip ── */
QToolTip {
    background-color: rgba(20, 34, 49, 0.95);
    color: #F0F4F8;
    border: 1px solid rgba(28, 45, 63, 0.6);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 11px;
}

/* ── Separator ── */
#separator {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 transparent, stop:0.3 rgba(28, 45, 63, 0.3),
        stop:0.5 rgba(28, 45, 63, 0.5),
        stop:0.7 rgba(28, 45, 63, 0.3),
        stop:1 transparent);
    min-height: 1px;
    max-height: 1px;
}

/* ── Checkbox ── */
QCheckBox {
    spacing: 8px;
    color: #8899AA;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1px solid rgba(28, 45, 63, 0.6);
    background: rgba(8, 12, 20, 0.8);
}

QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #1E88E5, stop:1 #7C4DFF);
    border-color: rgba(33, 150, 243, 0.6);
}

/* ── Spin Box ── */
QSpinBox {
    background: rgba(8, 12, 20, 0.8);
    border: 1px solid rgba(28, 45, 63, 0.6);
    border-radius: 6px;
    padding: 4px 8px;
    color: #F0F4F8;
}

/* ── Custom Glass Card ── */
#glass_card {
    background: qlineargradient(x1:0, y1:0, x2:0.5, y2:1,
        stop:0 rgba(15, 25, 35, 0.85), stop:1 rgba(12, 21, 32, 0.75));
    border: 1px solid rgba(100, 181, 246, 0.08);
    border-radius: 16px;
}

#glass_card:hover {
    border-color: rgba(100, 181, 246, 0.15);
}

/* ── M-Accent Card ── */
#m_card {
    background: qlineargradient(x1:0, y1:0, x2:0.5, y2:1,
        stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85));
    border: 1px solid rgba(28, 45, 63, 0.5);
    border-top: 2px solid qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1E88E5, stop:0.5 #7C4DFF, stop:1 #E53935);
    border-radius: 16px;
}
"""
