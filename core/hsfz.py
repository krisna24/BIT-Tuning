"""
HSFZ Transport Layer for BMW ENET communication.
Handles TCP framing, async response buffering, and keepalive.
Refactored from bmw_fsc_reader_v14.
"""

import socket
import struct
import time
import threading
import logging

logger = logging.getLogger("bimmertools.hsfz")

# HSFZ Control Words
CW_DIAG = 0x0001
CW_ALIVE_REQ = 0x0002
CW_ALIVE_ACK = 0x0003
CW_IDENT_REQ = 0x0010
CW_ERR_ADDR = 0x0040
CW_STATUS_ACK = 0x0041

DEFAULT_IP = "169.254.199.99"
DEFAULT_PORT = 6801
DEFAULT_TIMEOUT = 10


class HSFZTransport:
    """Low-level HSFZ/ENET transport over TCP."""

    def __init__(self, ip=DEFAULT_IP, port=DEFAULT_PORT, timeout=DEFAULT_TIMEOUT):
        self.ip = ip
        self.port = port
        self.timeout = timeout
        self.sock = None
        self.source = 0xF4  # Tester address
        self.target = 0x63  # Default: HU_NBT
        self._lock = threading.Lock()
        self._connected = False
        self.response_buffer = []
        self.stats = {"tx": 0, "rx": 0, "errors": 0}

    @property
    def connected(self):
        return self._connected

    def connect(self) -> bool:
        """Establish TCP connection to BMW ENET."""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.timeout)
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.sock.connect((self.ip, self.port))
            self._connected = True

            # Send identification request
            self.sock.sendall(self._frame(CW_IDENT_REQ))
            time.sleep(0.5)
            self._drain()

            logger.info(f"Connected to {self.ip}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            self._connected = False
            return False

    def disconnect(self):
        """Close TCP connection."""
        self._connected = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
            self.sock = None
        self.response_buffer.clear()
        logger.info("Disconnected")

    def set_target(self, target: int):
        """Set target ECU address."""
        self.target = target
        self.response_buffer.clear()

    def send_uds(self, uds_data: bytes, timeout: float = 3.0) -> bytes:
        """
        Send UDS request and get matching response.
        Returns raw UDS response bytes, or None on failure.
        """
        if not self._connected:
            return None

        expected_pos = uds_data[0] + 0x40
        expected_did = None
        if uds_data[0] == 0x22 and len(uds_data) >= 3:
            expected_did = (uds_data[1] << 8) | uds_data[2]

        # Check buffer first
        with self._lock:
            for i, r in enumerate(self.response_buffer):
                if self._matches(r, expected_pos, expected_did, uds_data[0]):
                    return self.response_buffer.pop(i)

        # Send request
        payload = bytes([self.source, self.target]) + uds_data
        with self._lock:
            try:
                self.sock.sendall(self._frame(CW_DIAG, payload))
                self.stats["tx"] += 1
            except Exception as e:
                logger.error(f"Send error: {e}")
                self.stats["errors"] += 1
                return None

        time.sleep(0.15)

        # Flush with TesterPresent (suppress response)
        tp = bytes([self.source, self.target, 0x3E, 0x80])
        try:
            self.sock.sendall(self._frame(CW_DIAG, tp))
        except:
            pass
        time.sleep(0.1)

        # Collect responses
        all_resp = self._collect(timeout=timeout)

        # Handle responsePending (NRC 0x78)
        pending_count = 0
        while any(self._is_pending(r) for r in all_resp):
            pending_count += 1
            if pending_count > 10:
                break
            more = self._collect(timeout=5)
            all_resp.extend(more)
            if any(r[0] != 0x7F and r[0] != 0x7E for r in more):
                break
            if any(r[0] == 0x7F and len(r) >= 3 and r[2] != 0x78 for r in more):
                break

        # Find matching response
        match = None
        for r in all_resp:
            if self._matches(r, expected_pos, expected_did, uds_data[0]):
                match = r
                break

        # Buffer unmatched responses
        if match:
            with self._lock:
                for r in all_resp:
                    if r is not match and r[0] != 0x7E and not self._is_pending(r):
                        self.response_buffer.append(r)
            return match

        # No match — buffer everything useful
        with self._lock:
            for r in all_resp:
                if r[0] != 0x7E and not self._is_pending(r):
                    self.response_buffer.append(r)
        return None

    def keepalive(self):
        """Send TesterPresent (suppress response)."""
        if not self._connected:
            return
        p = bytes([self.source, self.target, 0x3E, 0x80])
        try:
            self.sock.sendall(self._frame(CW_DIAG, p))
        except:
            pass
        time.sleep(0.05)

    # ── Internal helpers ──

    def _frame(self, cw, payload=b""):
        """Build HSFZ frame: [4B length][2B control_word][payload]"""
        return struct.pack(">IH", len(payload), cw) + payload

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                return None
            buf += chunk
        return buf

    def _recv_frame(self, timeout=None):
        old = self.sock.gettimeout()
        if timeout is not None:
            self.sock.settimeout(timeout)
        try:
            header = self._recv_exact(6)
            if not header:
                return None, None
            plen, cw = struct.unpack(">IH", header)
            payload = self._recv_exact(plen) if plen > 0 else b""
            return cw, payload or b""
        except socket.timeout:
            return None, None
        except:
            return None, None
        finally:
            self.sock.settimeout(old)

    def _drain(self):
        self.sock.settimeout(0.3)
        try:
            while True:
                self.sock.recv(4096)
        except:
            pass
        self.sock.settimeout(self.timeout)

    def _collect(self, timeout=2.0):
        responses = []
        deadline = time.time() + timeout
        while time.time() < deadline:
            remaining = max(0.3, deadline - time.time())
            cw, payload = self._recv_frame(timeout=remaining)
            if cw is None:
                break
            if cw == CW_ALIVE_REQ:
                try:
                    self.sock.sendall(self._frame(CW_ALIVE_ACK))
                except:
                    pass
                continue
            if cw in (CW_STATUS_ACK, CW_ERR_ADDR):
                continue
            if cw == CW_DIAG and payload and len(payload) >= 3:
                uds = payload[2:]
                if len(uds) > 0:
                    responses.append(uds)
                    self.stats["rx"] += 1
        return responses

    def _matches(self, resp, expected_pos, expected_did, service_id):
        if resp[0] == expected_pos:
            if expected_did and len(resp) >= 3:
                return (resp[1] << 8 | resp[2]) == expected_did
            return True
        if resp[0] == 0x7F and len(resp) >= 3 and resp[1] == service_id and resp[2] != 0x78:
            return True
        return False

    @staticmethod
    def _is_pending(resp):
        return resp[0] == 0x7F and len(resp) >= 3 and resp[2] == 0x78
