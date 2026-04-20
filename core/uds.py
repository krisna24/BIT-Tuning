"""
UDS (Unified Diagnostic Services) protocol layer.
Provides high-level UDS service methods over any transport.
"""

import struct
import logging
from typing import Optional, Tuple, Dict, Any

logger = logging.getLogger("bimmertools.uds")

# NRC (Negative Response Code) names
NRC_NAMES = {
    0x10: "generalReject",
    0x11: "serviceNotSupported",
    0x12: "subFunctionNotSupported",
    0x13: "incorrectMessageLength",
    0x14: "responseTooLong",
    0x21: "busyRepeatRequest",
    0x22: "conditionsNotCorrect",
    0x24: "requestSequenceError",
    0x25: "noResponseFromSubnet",
    0x26: "failurePreventsExecution",
    0x31: "requestOutOfRange",
    0x33: "securityAccessDenied",
    0x35: "invalidKey",
    0x36: "exceededAttempts",
    0x37: "requiredTimeDelayNotExpired",
    0x70: "uploadDownloadNotAccepted",
    0x71: "transferDataSuspended",
    0x72: "generalProgrammingFailure",
    0x73: "wrongBlockSequenceCounter",
    0x78: "responsePending",
    0x7E: "subFunctionNotSupportedInActiveSession",
    0x7F: "serviceNotSupportedInActiveSession",
}


class UDSClient:
    """High-level UDS service interface."""

    def __init__(self, transport):
        """
        Args:
            transport: Object with send_uds(bytes, timeout) -> bytes method
                       (e.g., HSFZTransport)
        """
        self.transport = transport

    def tester_present(self, suppress=False) -> bool:
        """Send TesterPresent (0x3E)."""
        sub = 0x80 if suppress else 0x00
        resp = self.transport.send_uds(bytes([0x3E, sub]), timeout=2)
        if suppress:
            return True
        return resp is not None and len(resp) > 0 and resp[0] == 0x7E

    def diagnostic_session(self, session: int) -> Tuple[bool, str]:
        """DiagnosticSessionControl (0x10)."""
        resp = self.transport.send_uds(bytes([0x10, session]), timeout=5)
        if resp and resp[0] == 0x50:
            return True, "ok"
        if resp and resp[0] == 0x7F and len(resp) >= 3:
            nrc = NRC_NAMES.get(resp[2], f"0x{resp[2]:02X}")
            return False, nrc
        return False, "no_response"

    def read_did(self, did: int) -> Optional[bytes]:
        """ReadDataByIdentifier (0x22). Returns data bytes or None."""
        uds = bytes([0x22, (did >> 8) & 0xFF, did & 0xFF])
        resp = self.transport.send_uds(uds, timeout=3)
        if resp is None:
            return None
        if resp[0] == 0x62 and len(resp) >= 3:
            resp_did = (resp[1] << 8) | resp[2]
            if resp_did == did:
                return resp[3:]
        if resp[0] == 0x7F:
            return None
        return None

    def write_did(self, did: int, data: bytes) -> Tuple[bool, str]:
        """WriteDataByIdentifier (0x2E)."""
        uds = bytes([0x2E, (did >> 8) & 0xFF, did & 0xFF]) + data
        resp = self.transport.send_uds(uds, timeout=5)
        if resp and resp[0] == 0x6E:
            return True, "ok"
        if resp and resp[0] == 0x7F and len(resp) >= 3:
            nrc = NRC_NAMES.get(resp[2], f"0x{resp[2]:02X}")
            return False, nrc
        return False, "no_response"

    def routine_control(self, sub: int, routine_id: int,
                        params: bytes = b"") -> Optional[bytes]:
        """RoutineControl (0x31). Returns full response or None."""
        uds = bytes([0x31, sub, (routine_id >> 8) & 0xFF,
                     routine_id & 0xFF]) + params
        resp = self.transport.send_uds(uds, timeout=5)
        if resp and resp[0] == 0x71:
            return resp
        return None

    def security_access_seed(self, level: int) -> Optional[bytes]:
        """SecurityAccess (0x27) — request seed."""
        resp = self.transport.send_uds(bytes([0x27, level]), timeout=5)
        if resp and resp[0] == 0x67 and len(resp) >= 2:
            return resp[2:]  # seed bytes
        return None

    def security_access_key(self, level: int, key: bytes) -> Tuple[bool, str]:
        """SecurityAccess (0x27) — send key."""
        resp = self.transport.send_uds(bytes([0x27, level + 1]) + key, timeout=5)
        if resp and resp[0] == 0x67:
            return True, "unlocked"
        if resp and resp[0] == 0x7F and len(resp) >= 3:
            nrc = NRC_NAMES.get(resp[2], f"0x{resp[2]:02X}")
            return False, nrc
        return False, "no_response"

    def read_dtc(self, sub: int, mask: bytes = b"\xFF") -> Optional[bytes]:
        """ReadDTCInformation (0x19)."""
        uds = bytes([0x19, sub]) + mask
        resp = self.transport.send_uds(uds, timeout=5)
        if resp and resp[0] == 0x59:
            return resp
        return None

    def clear_dtc(self, group: bytes = b"\xFF\xFF\xFF") -> bool:
        """ClearDiagnosticInformation (0x14)."""
        uds = bytes([0x14]) + group
        resp = self.transport.send_uds(uds, timeout=5)
        return resp is not None and resp[0] == 0x54

    def read_memory(self, addr: int, size: int,
                    addr_fmt: int = 0x24) -> Optional[bytes]:
        """ReadMemoryByAddress (0x23)."""
        if addr_fmt == 0x14:
            uds = bytes([0x23, 0x14]) + struct.pack(">I", addr) + bytes([size & 0xFF])
        elif addr_fmt == 0x24:
            uds = bytes([0x23, 0x24]) + struct.pack(">I", addr) + struct.pack(">H", size)
        elif addr_fmt == 0x44:
            uds = bytes([0x23, 0x44]) + struct.pack(">I", addr) + struct.pack(">I", size)
        else:
            return None

        resp = self.transport.send_uds(uds, timeout=5)
        if resp and resp[0] == 0x63:
            return resp[1:]
        return None

    def ecu_reset(self, reset_type: int = 0x01) -> bool:
        """ECUReset (0x11). 0x01=hard, 0x02=keyOffOnReset, 0x03=soft."""
        resp = self.transport.send_uds(bytes([0x11, reset_type]), timeout=3)
        return resp is not None and resp[0] == 0x51

    @staticmethod
    def format_data(data: bytes) -> str:
        """Smart format: ASCII if printable, else hex."""
        if not data:
            return ""
        try:
            if all(32 <= b < 127 for b in data):
                return data.decode('ascii').strip('\x00')
        except:
            pass
        return data.hex()

    @staticmethod
    def nrc_name(code: int) -> str:
        return NRC_NAMES.get(code, f"0x{code:02X}")
