"""
DTC (Diagnostic Trouble Code) Manager — Read, clear, decode.
"""

import time
import logging
from typing import Dict, List, Optional

logger = logging.getLogger("bimmertools.dtc")

# DTC type prefixes
DTC_TYPES = {
    0x00: "P",  # Powertrain
    0x40: "C",  # Chassis
    0x80: "B",  # Body
    0xC0: "U",  # Network
}

# DTC Status bit meanings
DTC_STATUS_BITS = {
    0: "testFailed",
    1: "testFailedThisMonitoringCycle",
    2: "pendingDTC",
    3: "confirmedDTC",
    4: "testNotCompletedSinceLastClear",
    5: "testFailedSinceLastClear",
    6: "testNotCompletedThisMonitoringCycle",
    7: "warningIndicatorRequested",
}


class DTCEntry:
    """Single DTC entry."""

    def __init__(self, code: int, status: int):
        self.code = code
        self.status = status
        self.text = self._format_code()
        self.status_text = self._format_status()
        self.severity = self._get_severity()

    def _format_code(self) -> str:
        high = (self.code >> 16) & 0xFF
        mid = (self.code >> 8) & 0xFF
        low = self.code & 0xFF

        # Determine type
        type_prefix = "U"
        for mask, prefix in DTC_TYPES.items():
            if (high & 0xC0) == mask:
                type_prefix = prefix
                break

        return f"{type_prefix}{high & 0x3F:X}{mid:02X}{low:02X}"

    def _format_status(self) -> str:
        bits = []
        for bit, name in DTC_STATUS_BITS.items():
            if self.status & (1 << bit):
                bits.append(name)
        return ", ".join(bits) if bits else "none"

    def _get_severity(self) -> str:
        if self.status & 0x08:
            return "confirmed"
        elif self.status & 0x04:
            return "pending"
        elif self.status & 0x01:
            return "active"
        return "stored"

    @property
    def severity_icon(self):
        icons = {
            "confirmed": "🔴",
            "pending": "🟡",
            "active": "🟠",
            "stored": "⚪",
        }
        return icons.get(self.severity, "⚪")


class DTCManager:
    """Read and clear DTCs from ECUs."""

    def __init__(self, connection_mgr):
        self.conn = connection_mgr
        self.dtc_cache = {}  # {ecu_addr: [DTCEntry]}

    def read_dtcs(self, ecu_addr: int = None) -> List[DTCEntry]:
        """Read all DTCs from ECU. If no addr, use current target."""
        if ecu_addr is not None:
            self.conn.set_target_ecu(ecu_addr)

        dtcs = []

        # UDS ReadDTCInformation — reportDTCByStatusMask
        resp = self.conn.uds.read_dtc(0x02, b"\xFF")
        if resp and resp[0] == 0x59 and len(resp) > 3:
            # Parse: [59, sub, statusMask, DTC_high, DTC_mid, DTC_low, status, ...]
            i = 3
            while i + 3 < len(resp):
                dtc_code = (resp[i] << 16) | (resp[i+1] << 8) | resp[i+2]
                dtc_status = resp[i+3]
                dtcs.append(DTCEntry(dtc_code, dtc_status))
                i += 4

        target = ecu_addr or self.conn.transport.target
        self.dtc_cache[target] = dtcs
        logger.info(f"Read {len(dtcs)} DTCs from ECU 0x{target:02X}")
        return dtcs

    def clear_dtcs(self, ecu_addr: int = None) -> bool:
        """Clear all DTCs from ECU."""
        if ecu_addr is not None:
            self.conn.set_target_ecu(ecu_addr)

        ok = self.conn.uds.clear_dtc()
        if ok:
            target = ecu_addr or self.conn.transport.target
            self.dtc_cache[target] = []
            logger.info(f"DTCs cleared on ECU 0x{target:02X}")
        return ok

    def read_all_ecus(self, ecu_list: list, callback=None) -> Dict[int, List[DTCEntry]]:
        """Read DTCs from multiple ECUs."""
        all_dtcs = {}
        for ecu in ecu_list:
            addr = ecu.get("address", ecu) if isinstance(ecu, dict) else ecu
            dtcs = self.read_dtcs(addr)
            all_dtcs[addr] = dtcs
            if callback:
                callback(addr, dtcs)
            time.sleep(0.2)
        return all_dtcs

    def get_summary(self) -> Dict:
        """Get DTC summary across all scanned ECUs."""
        total = sum(len(dtcs) for dtcs in self.dtc_cache.values())
        confirmed = sum(1 for dtcs in self.dtc_cache.values()
                       for d in dtcs if d.severity == "confirmed")
        pending = sum(1 for dtcs in self.dtc_cache.values()
                     for d in dtcs if d.severity == "pending")
        return {
            "total": total,
            "confirmed": confirmed,
            "pending": pending,
            "ecus_scanned": len(self.dtc_cache),
        }
