"""
Custom widgets for BimmerTools GUI.
Premium toggle switch, stat cards, ECU cards, log console with color coding.
Enhanced with animations, glow effects, and glassmorphism.
"""

from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                              QFrame, QPushButton, QSizePolicy, QGraphicsDropShadowEffect)
from PyQt5.QtCore import (Qt, pyqtSignal, QPropertyAnimation, QEasingCurve,
                           QSize, QTimer, pyqtProperty, QRect, QSequentialAnimationGroup)
from PyQt5.QtGui import (QPainter, QColor, QFont, QPen, QBrush,
                          QLinearGradient, QRadialGradient)


class ToggleSwitch(QWidget):
    """Premium toggle switch widget with smooth animation and glow."""

    toggled = pyqtSignal(bool)

    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self._checked = checked
        self._handle_x = 24.0 if checked else 3.0
        self._glow_opacity = 1.0 if checked else 0.0
        self.setFixedSize(50, 28)
        self.setCursor(Qt.PointingHandCursor)

        # Handle animation
        self._anim = QPropertyAnimation(self, b"handle_x")
        self._anim.setDuration(220)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

        # Glow animation
        self._glow_anim = QPropertyAnimation(self, b"glow_opacity")
        self._glow_anim.setDuration(300)
        self._glow_anim.setEasingCurve(QEasingCurve.OutQuad)

    def get_handle_x(self):
        return self._handle_x

    def set_handle_x(self, x):
        self._handle_x = x
        self.update()

    handle_x = pyqtProperty(float, get_handle_x, set_handle_x)

    def get_glow_opacity(self):
        return self._glow_opacity

    def set_glow_opacity(self, v):
        self._glow_opacity = v
        self.update()

    glow_opacity = pyqtProperty(float, get_glow_opacity, set_glow_opacity)

    @property
    def checked(self):
        return self._checked

    @checked.setter
    def checked(self, value):
        self._checked = value
        self._animate(value)

    def _animate(self, checked):
        target = 24.0 if checked else 3.0
        self._anim.stop()
        self._anim.setStartValue(self._handle_x)
        self._anim.setEndValue(target)
        self._anim.start()

        self._glow_anim.stop()
        self._glow_anim.setStartValue(self._glow_opacity)
        self._glow_anim.setEndValue(1.0 if checked else 0.0)
        self._glow_anim.start()

    def mousePressEvent(self, event):
        self._checked = not self._checked
        self._animate(self._checked)
        self.toggled.emit(self._checked)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()

        # Track gradient — blend between off/on states
        if self._glow_opacity > 0.01:
            grad = QLinearGradient(0, 0, w, 0)
            grad.setColorAt(0, QColor(30, 136, 229, int(255 * self._glow_opacity)))
            grad.setColorAt(1, QColor(124, 77, 255, int(255 * self._glow_opacity)))
            # Draw off state first
            off_brush = QBrush(QColor("#1C2D3F"))
            p.setBrush(off_brush)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)
            # Overlay on state
            p.setBrush(QBrush(grad))
            p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)
        else:
            p.setBrush(QBrush(QColor("#1C2D3F")))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)

        # Handle with subtle glow
        handle_size = 22
        handle_y = (h - handle_size) / 2

        if self._glow_opacity > 0.1:
            # Glow effect ring
            glow = QRadialGradient(self._handle_x + handle_size / 2,
                                   handle_y + handle_size / 2, handle_size)
            glow.setColorAt(0, QColor(100, 181, 246, int(50 * self._glow_opacity)))
            glow.setColorAt(1, QColor(100, 181, 246, 0))
            p.setBrush(QBrush(glow))
            p.drawEllipse(int(self._handle_x) - 4, int(handle_y) - 4,
                         handle_size + 8, handle_size + 8)

        # Handle
        handle_grad = QLinearGradient(0, handle_y, 0, handle_y + handle_size)
        handle_grad.setColorAt(0, QColor("#FFFFFF"))
        handle_grad.setColorAt(1, QColor("#E0E0E0"))
        p.setBrush(QBrush(handle_grad))
        p.setPen(Qt.NoPen)
        p.drawEllipse(int(self._handle_x), int(handle_y), handle_size, handle_size)

        p.end()


class StatusDot(QWidget):
    """Animated status dot with pulse effect."""

    def __init__(self, color="#00E676", size=10, pulse=False, parent=None):
        super().__init__(parent)
        self._color = color
        self._size = size
        self._pulse_opacity = 0.0
        self._pulse_active = pulse
        self.setFixedSize(size + 10, size + 10)

        if pulse:
            self._pulse_timer = QTimer(self)
            self._pulse_timer.timeout.connect(self._update_pulse)
            self._pulse_timer.start(50)
            self._pulse_phase = 0.0

    def set_color(self, color, pulse=False):
        self._color = color
        self._pulse_active = pulse
        self.update()

    def _update_pulse(self):
        import math
        self._pulse_phase += 0.08
        self._pulse_opacity = abs(math.sin(self._pulse_phase)) * 0.6
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        cx = self.width() / 2
        cy = self.height() / 2

        # Outer glow
        if self._pulse_active:
            glow = QRadialGradient(cx, cy, self._size)
            glow_color = QColor(self._color)
            glow_color.setAlphaF(0.15)
            glow.setColorAt(0, glow_color)
            glow.setColorAt(1, QColor(0, 0, 0, 0))
            p.setBrush(QBrush(glow))
            p.setPen(Qt.NoPen)
            p.drawEllipse(int(cx - self._size), int(cy - self._size),
                         self._size * 2, self._size * 2)

        # Pulse ring
        if self._pulse_active and self._pulse_opacity > 0:
            pulse_color = QColor(self._color)
            pulse_color.setAlphaF(self._pulse_opacity)
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(pulse_color, 1.5))
            pulse_r = self._size / 2 + 3
            p.drawEllipse(int(cx - pulse_r), int(cy - pulse_r),
                         int(pulse_r * 2), int(pulse_r * 2))

        # Main dot with gradient
        grad = QRadialGradient(cx - 1, cy - 1, self._size / 2)
        grad.setColorAt(0, QColor(self._color).lighter(140))
        grad.setColorAt(0.7, QColor(self._color))
        grad.setColorAt(1, QColor(self._color).darker(110))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.NoPen)
        r = self._size / 2
        p.drawEllipse(int(cx - r), int(cy - r), self._size, self._size)

        p.end()


class StatCard(QFrame):
    """Premium statistics card with gradient accent and animated value."""

    def __init__(self, title="", value="0", icon="📊", accent_color="#2196F3",
                 parent=None):
        super().__init__(parent)
        self._accent = accent_color
        self._target_value = value
        self.setObjectName("stat_card")
        self.setStyleSheet(f"""
            QFrame#stat_card {{
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(15, 25, 35, 0.95), stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid rgba(28, 45, 63, 0.5);
                border-radius: 16px;
                border-top: 2px solid {accent_color};
            }}
            QFrame#stat_card:hover {{
                border-color: {accent_color};
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
            }}
        """)
        self.setMinimumHeight(105)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        # Icon + Title row
        header = QHBoxLayout()
        header.setSpacing(8)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        header.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "color: #506070; font-size: 10px; font-weight: bold; "
            "text-transform: uppercase; letter-spacing: 1.2px; "
            "background: transparent; border: none;")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)

        # Value
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            f"color: #F0F4F8; font-size: 30px; font-weight: bold; "
            f"background: transparent; border: none; "
            f"padding-left: 2px;")
        layout.addWidget(self.value_label)

        # Subtle accent bar at bottom
        accent_bar = QFrame()
        accent_bar.setFixedHeight(2)
        accent_bar.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            f"stop:0 {accent_color}, stop:0.5 transparent); "
            f"border: none; border-radius: 1px;")
        layout.addWidget(accent_bar)

    def set_value(self, value):
        self.value_label.setText(str(value))


class ECUCard(QFrame):
    """Premium ECU information card with status indicator."""

    clicked = pyqtSignal(int)  # emits address

    def __init__(self, name, address, desc="", sw="", alive=True,
                 is_head_unit=False, parent=None):
        super().__init__(parent)
        self.address = address
        self.setCursor(Qt.PointingHandCursor)

        if is_head_unit:
            accent = "rgba(33, 150, 243, 0.4)"
            hover_accent = "rgba(100, 181, 246, 0.6)"
            bg_start = "rgba(15, 25, 45, 0.95)"
        elif alive:
            accent = "rgba(28, 45, 63, 0.5)"
            hover_accent = "rgba(42, 69, 96, 0.6)"
            bg_start = "rgba(15, 25, 35, 0.9)"
        else:
            accent = "rgba(15, 25, 35, 0.5)"
            hover_accent = "rgba(28, 45, 63, 0.4)"
            bg_start = "rgba(12, 21, 32, 0.8)"

        self.setStyleSheet(f"""
            ECUCard {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {bg_start}, stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid {accent};
                border-radius: 14px;
            }}
            ECUCard:hover {{
                border-color: {hover_accent};
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)

        # Status dot
        dot = StatusDot("#00E676" if alive else "#384858", 8,
                       pulse=(alive and is_head_unit))
        layout.addWidget(dot)

        # Info
        info = QVBoxLayout()
        info.setSpacing(3)

        name_text = f"{name} (0x{address:02X})"
        if is_head_unit:
            name_text = f"⭐ {name_text}"
        name_label = QLabel(name_text)
        name_label.setStyleSheet(
            f"font-weight: bold; font-size: 13px; "
            f"color: {'#64B5F6' if is_head_unit else '#F0F4F8'}; "
            f"background: transparent; border: none;")
        info.addWidget(name_label)

        desc_label = QLabel(desc)
        desc_label.setStyleSheet(
            "font-size: 11px; color: #506070; "
            "background: transparent; border: none;")
        info.addWidget(desc_label)

        if sw and sw != "N/A":
            sw_label = QLabel(f"SW: {sw}")
            sw_label.setStyleSheet(
                "font-size: 10px; color: #2A3848; "
                "background: transparent; border: none;")
            info.addWidget(sw_label)

        layout.addLayout(info)
        layout.addStretch()

        # Badge for head unit
        if is_head_unit:
            badge = QLabel("HEAD UNIT")
            badge.setStyleSheet(
                "font-size: 9px; font-weight: bold; color: #64B5F6; "
                "background: rgba(33, 150, 243, 0.1); "
                "padding: 4px 10px; border-radius: 8px; "
                "border: 1px solid rgba(33, 150, 243, 0.2);")
            layout.addWidget(badge)

    def mousePressEvent(self, event):
        self.clicked.emit(self.address)


class CodingRow(QFrame):
    """Premium coding parameter row with toggle/value display."""

    value_changed = pyqtSignal(str, object)  # param_name, new_value

    def __init__(self, param_info: dict, parent=None):
        super().__init__(parent)
        p = param_info["param"]
        self.param = p
        self.param_info = param_info
        available = param_info.get("available", False)
        evo_only = param_info.get("evo_only", False)

        # Risk-based border accent
        risk_colors = {
            "low": "rgba(28, 45, 63, 0.5)",
            "medium": "rgba(255, 215, 64, 0.15)",
            "high": "rgba(255, 82, 82, 0.2)",
        }
        border_color = risk_colors.get(p.risk, "rgba(28, 45, 63, 0.5)")
        if not available:
            border_color = "rgba(15, 25, 35, 0.6)"

        self.setStyleSheet(f"""
            CodingRow {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(15, 25, 35, 0.9), stop:1 rgba(12, 21, 32, 0.85));
                border: 1px solid {border_color};
                border-radius: 12px;
            }}
            CodingRow:hover {{
                border-color: rgba(42, 69, 96, 0.6);
                background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
                    stop:0 rgba(20, 34, 49, 0.95), stop:1 rgba(15, 25, 35, 0.9));
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)

        # Icon
        icon = QLabel(p.icon)
        icon.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        icon.setFixedWidth(28)
        layout.addWidget(icon)

        # Name + description
        info = QVBoxLayout()
        info.setSpacing(2)

        name = QLabel(p.display_name)
        name.setStyleSheet(
            f"font-weight: bold; font-size: 13px; "
            f"color: {'#F0F4F8' if available else '#2A3848'}; "
            f"background: transparent; border: none;")
        info.addWidget(name)

        desc = QLabel(p.description)
        desc.setStyleSheet(
            f"font-size: 10px; color: {'#506070' if available else '#1C2D3F'}; "
            f"background: transparent; border: none;")
        desc.setWordWrap(True)
        info.addWidget(desc)
        layout.addLayout(info, stretch=1)

        # Evo-only badge
        if evo_only:
            evo_badge = QLabel("EVO ONLY")
            evo_badge.setStyleSheet(
                "font-size: 8px; font-weight: bold; color: #7C4DFF; "
                "background: rgba(124, 77, 255, 0.08); "
                "padding: 2px 6px; border-radius: 4px; "
                "border: 1px solid rgba(124, 77, 255, 0.15);")
            layout.addWidget(evo_badge)

        # Risk badge
        if available and p.risk != "low":
            risk_badge_colors = {
                "medium": ("⚠️", "#FFD740", "rgba(255, 215, 64, 0.08)"),
                "high": ("🔴", "#FF5252", "rgba(255, 82, 82, 0.08)"),
            }
            emoji, color, bg = risk_badge_colors.get(p.risk, ("", "", ""))
            risk_label = QLabel(f"{emoji} {p.risk.upper()}")
            risk_label.setStyleSheet(
                f"font-size: 9px; font-weight: bold; color: {color}; "
                f"background: {bg}; padding: 2px 6px; border-radius: 4px; "
                f"border: none;")
            layout.addWidget(risk_label)

        # Current value display
        val_text = param_info.get("display_value", "N/A")
        self.value_label = QLabel(val_text)

        if not available:
            self.value_label.setStyleSheet(
                "color: #1C2D3F; font-size: 11px; padding: 4px 8px; "
                "background: transparent; border: none;")
            layout.addWidget(self.value_label)
        elif p.param_type == "bool":
            # Toggle switch
            self.toggle = ToggleSwitch(bool(param_info.get("raw_value", False)))
            self.toggle.toggled.connect(
                lambda v: self.value_changed.emit(p.name, v))
            layout.addWidget(self.toggle)
        else:
            self.value_label.setStyleSheet(
                "color: #64B5F6; font-size: 12px; padding: 4px 10px; "
                "background: rgba(33, 150, 243, 0.06); border-radius: 6px; "
                "border: 1px solid rgba(33, 150, 243, 0.12);")
            layout.addWidget(self.value_label)


class LogConsole(QFrame):
    """Premium log console with color-coded messages and timestamp."""

    def __init__(self, parent=None):
        super().__init__(parent)
        from PyQt5.QtWidgets import QTextEdit

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setStyleSheet("""
            QTextEdit {
                background-color: rgba(8, 12, 20, 0.95);
                border: 1px solid rgba(28, 45, 63, 0.5);
                border-radius: 12px;
                padding: 12px;
                color: #8899AA;
                font-family: 'SF Mono', 'Fira Code', 'JetBrains Mono', monospace;
                font-size: 11px;
                selection-background-color: rgba(33, 150, 243, 0.3);
            }
        """)
        layout.addWidget(self.text)

    def log(self, message: str):
        """Append a color-coded log message."""
        # Color-code based on message content
        if "✅" in message or "success" in message.lower():
            color = "#00E676"
        elif "❌" in message or "error" in message.lower() or "failed" in message.lower():
            color = "#FF5252"
        elif "⚠️" in message or "warning" in message.lower():
            color = "#FFD740"
        elif "🔍" in message or "🔌" in message or "scanning" in message.lower():
            color = "#64B5F6"
        elif "💾" in message:
            color = "#B388FF"
        elif "🔑" in message:
            color = "#FFD740"
        elif "📖" in message:
            color = "#80DEEA"
        else:
            color = "#7B8D9F"

        import time
        timestamp = time.strftime("%H:%M:%S")
        html = (f'<span style="color: #2A3848; font-size: 10px;">[{timestamp}]</span> '
                f'<span style="color: {color};">{message}</span>')
        self.text.append(html)

        # Auto-scroll to bottom
        cursor = self.text.textCursor()
        cursor.movePosition(cursor.End)
        self.text.setTextCursor(cursor)

    def clear(self):
        self.text.clear()


class InfoBadge(QLabel):
    """Small informational badge widget."""

    def __init__(self, text="", color="#2196F3", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(
            f"font-size: 9px; font-weight: bold; color: {color}; "
            f"background: rgba({self._hex_to_rgb(color)}, 0.1); "
            f"padding: 3px 10px; border-radius: 8px; "
            f"border: 1px solid rgba({self._hex_to_rgb(color)}, 0.2);")

    @staticmethod
    def _hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return f"{r}, {g}, {b}"


class GlowButton(QPushButton):
    """Button with hover glow effect."""

    def __init__(self, text="", color="#2196F3", parent=None):
        super().__init__(text, parent)
        self._color = color
        self._glow = QGraphicsDropShadowEffect(self)
        self._glow.setBlurRadius(0)
        self._glow.setColor(QColor(color))
        self._glow.setOffset(0, 0)
        self.setGraphicsEffect(self._glow)

    def enterEvent(self, event):
        anim = QPropertyAnimation(self._glow, b"blurRadius")
        anim.setDuration(200)
        anim.setStartValue(0)
        anim.setEndValue(20)
        anim.start()
        self._enter_anim = anim
        super().enterEvent(event)

    def leaveEvent(self, event):
        anim = QPropertyAnimation(self._glow, b"blurRadius")
        anim.setDuration(200)
        anim.setStartValue(20)
        anim.setEndValue(0)
        anim.start()
        self._leave_anim = anim
        super().leaveEvent(event)
