"""
FSC (Freischaltcode) Manager — Read status, backup, import.
Supports NBT, NBT Evo, and CIC head units with auto-detect address.
Filters FSC apps based on iDrive version compatibility.
"""

import struct
import time
import logging
from typing import Dict, List, Optional

from bmw.ecu_db import (FSC_APPS, FSC_DISPLAY_NAMES, FSC_ICONS,
                         get_fsc_display_name, get_fsc_icon,
                         get_fsc_apps_for_idrive, IDriveVersion)

logger = logging.getLogger("bimmertools.fsc")


class FSCStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNKNOWN = "unknown"
    ERROR = "error"


class FSCEntry:
    """Single FSC application entry."""

    def __init__(self, app_id: int, name: str = None):
        self.app_id = app_id
        self.name = name or get_fsc_display_name(app_id)
        self.icon = get_fsc_icon(app_id)
        self.status = FSCStatus.UNKNOWN
        self.data = None
        self.raw_response = None
        self.routine_format = None

    @property
    def status_icon(self):
        if self.status == FSCStatus.ACTIVE:
            return "✅"
        elif self.status == FSCStatus.INACTIVE:
            return "❌"
        elif self.status == FSCStatus.ERROR:
            return "⚠️"
        return "❓"


class FSCManager:
    """Manage FSC activation codes."""

    # RoutineControl formats to try
    ROUTINE_FORMATS = [
        (0x0203, "RC_0203"),
        (0xDF01, "RC_DF01"),
        (0xDF02, "RC_DF02"),
        (0xDF03, "RC_DF03"),
        (0xDF04, "RC_DF04"),
        (0xDF05, "RC_DF05"),
    ]

    def __init__(self, connection_mgr, hu_address: int = 0x63,
                 idrive_version: IDriveVersion = IDriveVersion.NBT):
        self.conn = connection_mgr
        self.hu_address = hu_address
        self.idrive_version = idrive_version
        self.fsc_entries = {}

    def scan_fsc_status(self, ecu_addr: int = None,
                        callback=None) -> List[FSCEntry]:
        """Scan all known FSC applications and get their status.
        
        Filters apps based on detected iDrive version to avoid
        scanning unsupported features (e.g., CarPlay on CIC).
        """
        target_addr = ecu_addr or self.hu_address
        self.conn.set_target_ecu(target_addr)
        self.conn.enter_session(0x03)  # Extended session
        time.sleep(0.3)

        # Get version-appropriate FSC apps
        fsc_apps = get_fsc_apps_for_idrive(self.idrive_version)
        logger.info(f"Scanning {len(fsc_apps)} FSC apps on ECU 0x{target_addr:02X} "
                    f"(iDrive: {self.idrive_version.value})")

        entries = []
        for app_id, app_name in fsc_apps.items():
            entry = FSCEntry(app_id, get_fsc_display_name(app_id))
            app_bytes = struct.pack(">H", app_id)

            # Try each routine format
            found = False
            for rid, fmt_name in self.ROUTINE_FORMATS:
                uds = bytes([0x31, 0x01, (rid >> 8) & 0xFF,
                            rid & 0xFF]) + app_bytes
                resp = self.conn.transport.send_uds(uds, timeout=2)

                if resp and resp[0] == 0x71:
                    entry.status = FSCStatus.ACTIVE
                    entry.data = resp
                    entry.raw_response = resp.hex()
                    entry.routine_format = fmt_name
                    found = True

                    # Try to get results
                    uds_r = bytes([0x31, 0x03, (rid >> 8) & 0xFF,
                                  rid & 0xFF]) + app_bytes
                    resp_r = self.conn.transport.send_uds(uds_r, timeout=2)
                    if resp_r and resp_r[0] == 0x71:
                        entry.data = resp_r

                    break
                elif resp and resp[0] == 0x7F and len(resp) >= 3:
                    if resp[2] == 0x33:  # securityAccessDenied
                        entry.status = FSCStatus.ERROR
                        found = True
                        break
                    elif resp[2] == 0x31:  # requestOutOfRange → not available
                        entry.status = FSCStatus.INACTIVE
                        found = True
                        break

                time.sleep(0.1)

            if not found:
                entry.status = FSCStatus.INACTIVE

            entries.append(entry)
            self.fsc_entries[app_id] = entry

            if callback:
                callback(entry)

            self.conn.transport.keepalive()
            time.sleep(0.1)

        return entries

    def backup_fsc(self, filepath: str):
        """Save FSC scan results to file."""
        import json
        data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hu_address": f"0x{self.hu_address:02X}",
            "idrive_version": self.idrive_version.value,
            "entries": [],
        }
        for app_id, entry in self.fsc_entries.items():
            data["entries"].append({
                "app_id": f"0x{app_id:04X}",
                "name": entry.name,
                "status": entry.status,
                "data_hex": entry.raw_response,
                "routine_format": entry.routine_format,
            })

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"FSC backup saved to {filepath}")

    def get_summary(self) -> Dict:
        """Get FSC scan summary."""
        total = len(self.fsc_entries)
        active = sum(1 for e in self.fsc_entries.values()
                     if e.status == FSCStatus.ACTIVE)
        inactive = sum(1 for e in self.fsc_entries.values()
                      if e.status == FSCStatus.INACTIVE)
        errors = sum(1 for e in self.fsc_entries.values()
                    if e.status == FSCStatus.ERROR)
        return {
            "total": total,
            "active": active,
            "inactive": inactive,
            "errors": errors,
        }
