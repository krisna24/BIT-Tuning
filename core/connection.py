"""
Connection Manager — handles auto-detect, state, and reconnection.
Emits PyQt signals for GUI updates.
"""

import logging
import threading
import time
from PyQt5.QtCore import QObject, pyqtSignal

from core.hsfz import HSFZTransport
from core.uds import UDSClient

logger = logging.getLogger("bimmertools.connection")


class ConnectionState:
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    SESSION_ACTIVE = "session_active"
    ERROR = "error"


class ConnectionManager(QObject):
    """Manages BMW ENET connection lifecycle with Qt signals."""

    state_changed = pyqtSignal(str)       # ConnectionState
    log_message = pyqtSignal(str)         # log text
    ecu_found = pyqtSignal(str, int)      # (name, address)

    def __init__(self, ip="169.254.199.99", port=6801):
        super().__init__()
        self.ip = ip
        self.port = port
        self.transport = HSFZTransport(ip, port)
        self.uds = UDSClient(self.transport)
        self._state = ConnectionState.DISCONNECTED
        self._keepalive_thread = None
        self._keepalive_active = False

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        self._state = value
        self.state_changed.emit(value)

    @property
    def connected(self):
        return self._state in (ConnectionState.CONNECTED,
                               ConnectionState.SESSION_ACTIVE)

    def connect(self) -> bool:
        """Connect to BMW via ENET."""
        self.state = ConnectionState.CONNECTING
        self.log_message.emit(f"Connecting to {self.ip}:{self.port}...")

        if not self.transport.connect():
            self.state = ConnectionState.ERROR
            self.log_message.emit("❌ Connection failed")
            return False

        # Test with TesterPresent
        if self.uds.tester_present():
            self.log_message.emit("✅ UDS TesterPresent OK")
        self.transport.response_buffer.clear()

        self.state = ConnectionState.CONNECTED
        self.log_message.emit("✅ Connected to BMW")
        self._start_keepalive()
        return True

    def disconnect(self):
        """Disconnect from BMW."""
        self._stop_keepalive()
        try:
            self.uds.diagnostic_session(0x01)  # Back to default
        except:
            pass
        self.transport.disconnect()
        self.state = ConnectionState.DISCONNECTED
        self.log_message.emit("📡 Disconnected")

    def enter_session(self, session: int) -> bool:
        """Enter diagnostic session (0x01=default, 0x02=prog, 0x03=extended)."""
        ok, msg = self.uds.diagnostic_session(session)
        if ok:
            self.state = ConnectionState.SESSION_ACTIVE
            session_names = {0x01: "Default", 0x02: "Programming", 0x03: "Extended"}
            name = session_names.get(session, f"0x{session:02X}")
            self.log_message.emit(f"✅ {name} Session active")
        else:
            self.log_message.emit(f"⚠️ Session 0x{session:02X} failed: {msg}")
        return ok

    def set_target_ecu(self, address: int):
        """Switch communication to different ECU."""
        self.transport.set_target(address)

    def _start_keepalive(self):
        """Start background TesterPresent keepalive."""
        self._keepalive_active = True

        def keepalive_loop():
            while self._keepalive_active:
                try:
                    self.transport.keepalive()
                except:
                    pass
                time.sleep(2.0)

        self._keepalive_thread = threading.Thread(
            target=keepalive_loop, daemon=True)
        self._keepalive_thread.start()

    def _stop_keepalive(self):
        self._keepalive_active = False
        if self._keepalive_thread:
            self._keepalive_thread.join(timeout=3)
            self._keepalive_thread = None
