"""
Vehicle information — VIN decoder, ECU scanner, vehicle profile.
Supports auto-detection of head unit type (NBT vs NBT Evo vs CIC).
"""

import logging
import time
from typing import Dict, List, Optional

from core.uds import UDSClient
from bmw.ecu_db import (ECU_DATABASE, VEHICLE_DIDS, SCAN_ORDER,
                         get_ecu_info, IDriveVersion)

logger = logging.getLogger("bimmertools.vehicle")

# BMW model codes from VIN position 4-7
BMW_MODELS = {
    "FG31": "3 Series (F30)", "FG32": "3 Series (F31)", "FG33": "3 Series GT (F34)",
    "FG34": "3 Series (F35)", "FH31": "4 Series (F32)", "FH32": "4 Series (F33)",
    "FH33": "4 Series GC (F36)", "FK31": "5 Series (F10)", "FK32": "5 Series (F11)",
    "FL31": "5 Series GT (F07)", "FN31": "6 Series (F12)", "FN32": "6 Series (F13)",
    "FN33": "6 Series GC (F06)", "FP31": "7 Series (F01)", "FP32": "7 Series (F02)",
    "FS31": "X1 (F48)", "FS32": "X2 (F39)", "FT31": "X3 (F25)",
    "FU31": "X4 (F26)", "FV31": "X5 (F15)", "FW31": "X6 (F16)",
}

# BMW plant codes (VIN position 1)
PLANT_CODES = {
    "A": "Munich", "B": "Dingolfing", "C": "Munich",
    "E": "Regensburg", "F": "Graz (Magna)", "G": "Graz",
    "H": "Rosslyn (SA)", "K": "Leipzig", "L": "Leipzig",
    "M": "Munich", "N": "Rosslyn", "P": "Spartanburg",
    "W": "Wackersdorf",
}

# Head unit types and their characteristics
HEAD_UNIT_TYPES = {
    "NBT_EVO": {
        "address": 0x63,
        "name": "NBT Evo",
        "idrive_version": "5+",
        "idrive_enum": IDriveVersion.NBT_EVO,
        "features": ["carplay", "touchscreen", "gesture", "vim_dvd", "vim_tv",
                      "sport_display", "wifi"],
    },
    "NBT": {
        "address": 0x63,
        "name": "NBT",
        "idrive_version": "4.x",
        "idrive_enum": IDriveVersion.NBT,
        "features": ["vim_dvd", "vim_tv", "sport_display", "wifi",
                      "enhanced_bt"],
    },
    "CIC": {
        "address": 0x60,
        "name": "CIC",
        "idrive_version": "3.x",
        "idrive_enum": IDriveVersion.CIC,
        "features": ["vim_dvd", "vim_tv", "sport_display"],
    },
}


class VINDecoder:
    """Decode BMW VIN into meaningful information."""

    @staticmethod
    def decode(vin: str) -> Dict:
        info = {
            "vin": vin,
            "valid": len(vin) == 17,
            "manufacturer": "BMW" if vin[:3] in ("WBA", "WBS", "WBY", "WBX", "5UX", "5UE") else "Unknown",
        }

        if len(vin) >= 7:
            model_code = vin[3:7]
            info["model_code"] = model_code
            info["model"] = BMW_MODELS.get(model_code, f"Unknown ({model_code})")

        if len(vin) >= 11:
            info["plant_code"] = vin[10]
            info["plant"] = PLANT_CODES.get(vin[10], "Unknown")

        if len(vin) >= 10:
            year_code = vin[9]
            year_map = {chr(i): 2010 + (i - ord('A'))
                        for i in range(ord('A'), ord('Z')+1) if chr(i) != 'I' and chr(i) != 'O' and chr(i) != 'Q' and chr(i) != 'U' and chr(i) != 'Z'}
            year_map.update({str(i): 2030 + i for i in range(0, 10)})
            info["year"] = year_map.get(year_code, "Unknown")

        return info


class VehicleScanner:
    """Scan vehicle for ECU info and capabilities."""

    def __init__(self, connection_mgr):
        self.conn = connection_mgr
        self.vin = None
        self.vin_info = {}
        self.ecu_info = {}
        self.alive_ecus = []
        self.vehicle_data = {}
        self.head_unit_type = None
        self.head_unit_addr = 0x63  # Default to NBT
        self.idrive_version = IDriveVersion.NBT

    def read_vehicle_info(self) -> Dict:
        """Read basic vehicle info from primary ECU."""
        data = {}
        for did, name in VEHICLE_DIDS.items():
            raw = self.conn.uds.read_did(did)
            if raw:
                data[name] = {
                    "raw": raw,
                    "hex": raw.hex(),
                    "text": UDSClient.format_data(raw),
                    "did": f"0x{did:04X}",
                }
                if name == "VIN":
                    try:
                        self.vin = raw.decode('ascii').strip('\x00')
                        self.vin_info = VINDecoder.decode(self.vin)
                    except:
                        self.vin = raw.hex()
            time.sleep(0.1)

        self.vehicle_data = data
        return data

    def detect_head_unit(self) -> Dict:
        """
        Auto-detect head unit type by probing known addresses.
        
        Detection logic:
        1. Probe 0x63 (NBT/NBT Evo) — if alive, check for Evo features
        2. Probe 0x60 (CIC) — fallback for older vehicles
        3. Determine iDrive version based on HW/SW identification
        
        For F32 2014 with Harman NBT HU → NBT (non-Evo), iDrive 4.x
        """
        original_target = self.conn.transport.target
        hu_info = {
            "type": "Unknown",
            "address": 0x63,
            "idrive_version": "Unknown",
            "idrive_enum": IDriveVersion.NBT,
            "features": [],
            "is_evo": False,
        }

        # ── Try NBT (0x63) first ──
        self.conn.transport.set_target(0x63)
        resp = self.conn.transport.send_uds(bytes([0x3E, 0x00]), timeout=2)

        if resp and len(resp) > 0 and resp[0] == 0x7E:
            logger.info("Head Unit at 0x63 (NBT family) alive")
            hu_info["address"] = 0x63
            self.head_unit_addr = 0x63

            # Read System Name (DID F197) to distinguish NBT vs NBT Evo
            sys_name = self.conn.uds.read_did(0xF197)
            sw_version = self.conn.uds.read_did(0xF189)

            sys_name_str = ""
            sw_ver_str = ""
            if sys_name:
                sys_name_str = UDSClient.format_data(sys_name).upper()
            if sw_version:
                sw_ver_str = UDSClient.format_data(sw_version).upper()

            logger.info(f"HU SystemName: {sys_name_str}")
            logger.info(f"HU SW Version: {sw_ver_str}")

            # NBT Evo detection:
            # - System name contains "EVO", "NBT2", "ID5", "ID6", "ENTRYNAV2"
            # - Or SW version indicates Evo firmware
            is_evo = False
            evo_markers = ["EVO", "NBT2", "ID5", "ID6", "ENTRYNAV2", "HU_H",
                          "NBTEVO", "MGU"]
            for marker in evo_markers:
                if marker in sys_name_str or marker in sw_ver_str:
                    is_evo = True
                    break

            if is_evo:
                hu_info["type"] = "NBT Evo"
                hu_info["idrive_version"] = "5+"
                hu_info["idrive_enum"] = IDriveVersion.NBT_EVO
                hu_info["is_evo"] = True
                hu_info["features"] = HEAD_UNIT_TYPES["NBT_EVO"]["features"]
                self.head_unit_type = "NBT_EVO"
                self.idrive_version = IDriveVersion.NBT_EVO
                logger.info("Detected: NBT Evo (iDrive 5+)")
            else:
                hu_info["type"] = "NBT"
                hu_info["idrive_version"] = "4.x"
                hu_info["idrive_enum"] = IDriveVersion.NBT
                hu_info["is_evo"] = False
                hu_info["features"] = HEAD_UNIT_TYPES["NBT"]["features"]
                self.head_unit_type = "NBT"
                self.idrive_version = IDriveVersion.NBT
                logger.info("Detected: NBT (iDrive 4.x)")

            hu_info["system_name"] = sys_name_str
            hu_info["sw_version"] = sw_ver_str

        else:
            # ── Try CIC (0x60) ──
            self.conn.transport.set_target(0x60)
            resp = self.conn.transport.send_uds(bytes([0x3E, 0x00]), timeout=2)

            if resp and len(resp) > 0 and resp[0] == 0x7E:
                hu_info["type"] = "CIC"
                hu_info["address"] = 0x60
                hu_info["idrive_version"] = "3.x"
                hu_info["idrive_enum"] = IDriveVersion.CIC
                hu_info["features"] = HEAD_UNIT_TYPES["CIC"]["features"]
                self.head_unit_addr = 0x60
                self.head_unit_type = "CIC"
                self.idrive_version = IDriveVersion.CIC
                logger.info("Detected: CIC (iDrive 3.x)")

                # Try to read CIC system name
                sys_name = self.conn.uds.read_did(0xF197)
                if sys_name:
                    hu_info["system_name"] = UDSClient.format_data(sys_name)
            else:
                logger.warning("No head unit detected at 0x63 or 0x60")
                hu_info["type"] = "NBT"
                hu_info["idrive_version"] = "4.x"
                hu_info["idrive_enum"] = IDriveVersion.NBT
                self.head_unit_type = "NBT"
                self.idrive_version = IDriveVersion.NBT

        # Restore original target
        self.conn.transport.set_target(original_target)
        return hu_info

    def scan_ecus(self, callback=None) -> List[Dict]:
        """Probe all known ECU addresses to find alive ones."""
        original_target = self.conn.transport.target
        self.alive_ecus = []

        for addr in SCAN_ORDER:
            if addr == 0x00:
                continue

            self.conn.transport.set_target(addr)
            resp = self.conn.transport.send_uds(bytes([0x3E, 0x00]), timeout=1.5)

            if resp and len(resp) > 0 and resp[0] == 0x7E:
                ecu = get_ecu_info(addr)
                ecu["address"] = addr

                # Mark if this is the detected head unit
                ecu["is_head_unit"] = (addr == self.head_unit_addr)

                # Try to read basic info
                vin_resp = self.conn.uds.read_did(0xF190)
                sw_resp = self.conn.uds.read_did(0xF189)
                hw_resp = self.conn.uds.read_did(0xF191)

                ecu["sw_version"] = UDSClient.format_data(sw_resp) if sw_resp else "N/A"
                ecu["hw_version"] = UDSClient.format_data(hw_resp) if hw_resp else "N/A"

                self.alive_ecus.append(ecu)
                if callback:
                    callback(ecu)

                logger.info(f"ECU 0x{addr:02X} ({ecu['name']}) alive")
            time.sleep(0.15)

        # Restore original target
        self.conn.transport.set_target(original_target)
        return self.alive_ecus
