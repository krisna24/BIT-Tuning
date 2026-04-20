"""
CAFD Coding Engine — Read/Write coding parameters.
Supports Normal Mode (human-friendly toggles) and Expert Mode (raw hex).
Includes NBT, NBT Evo, and CIC specific parameters.
"""

import json
import os
import logging
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from bmw.ecu_db import IDriveVersion

logger = logging.getLogger("bimmertools.coding")

# CAFD DID range
CAFD_DID_START = 0x3000
CAFD_DID_END = 0x3020


class CodingParameter:
    """Single coding parameter definition."""

    def __init__(self, name: str, display_name: str, ecu: str,
                 did: int, byte_pos: int, bit_pos: int = None,
                 param_type: str = "bool", values: dict = None,
                 category: str = "General", description: str = "",
                 icon: str = "⚙️", risk: str = "low",
                 requires_evo: bool = False,
                 min_idrive: IDriveVersion = None):
        self.name = name
        self.display_name = display_name
        self.ecu = ecu
        self.did = did
        self.byte_pos = byte_pos
        self.bit_pos = bit_pos
        self.param_type = param_type  # "bool", "enum", "byte"
        self.values = values or {}
        self.category = category
        self.description = description
        self.icon = icon
        self.risk = risk  # "low", "medium", "high"
        self.requires_evo = requires_evo  # True = NBT Evo only
        self.min_idrive = min_idrive  # Minimum iDrive version required

    def read_value(self, coding_data: bytes):
        """Extract current value from coding data bytes."""
        if self.byte_pos >= len(coding_data):
            return None

        byte_val = coding_data[self.byte_pos]

        if self.param_type == "bool" and self.bit_pos is not None:
            return bool(byte_val & (1 << self.bit_pos))
        elif self.param_type == "enum":
            return byte_val
        elif self.param_type == "byte":
            return byte_val
        return byte_val

    def write_value(self, coding_data: bytearray, value) -> bytearray:
        """Set value in coding data bytes."""
        if self.byte_pos >= len(coding_data):
            return coding_data

        if self.param_type == "bool" and self.bit_pos is not None:
            if value:
                coding_data[self.byte_pos] |= (1 << self.bit_pos)
            else:
                coding_data[self.byte_pos] &= ~(1 << self.bit_pos)
        elif self.param_type in ("enum", "byte"):
            coding_data[self.byte_pos] = int(value) & 0xFF

        return coding_data

    def display_value(self, raw_value) -> str:
        """Get human-readable display value."""
        if self.param_type == "bool":
            return "Active" if raw_value else "Inactive"
        elif self.param_type == "enum" and self.values:
            return self.values.get(raw_value, f"0x{raw_value:02X}")
        return f"0x{raw_value:02X}" if isinstance(raw_value, int) else str(raw_value)

    def is_available_for(self, idrive_version: IDriveVersion) -> bool:
        """Check if this parameter is available for the given iDrive version."""
        if self.requires_evo and idrive_version != IDriveVersion.NBT_EVO:
            return False
        if self.min_idrive:
            version_order = [IDriveVersion.CIC, IDriveVersion.NBT,
                           IDriveVersion.NBT_EVO, IDriveVersion.MGU]
            if version_order.index(idrive_version) < version_order.index(self.min_idrive):
                return False
        return True


# ══════════════════════════════════════════════════════════════
# F-Series Coding Parameters Database
# Based on BMW_Coding repo FDL data + BimmerCode known options
# Updated for CIC + NBT (non-Evo) + NBT Evo distinction
# ══════════════════════════════════════════════════════════════

F_SERIES_PARAMS = [
    # ═══════════════════════════════════════
    # HU_NBT (0x63) — Both NBT and NBT Evo
    # ═══════════════════════════════════════

    # -- Infotainment (Available on both NBT and NBT Evo) --
    CodingParameter("VIM_DVD", "Video in Motion (DVD)", "HU_NBT",
                     0x3000, 5, 3, "bool", category="Infotainment",
                     icon="🎬", description="Enable DVD playback while driving",
                     risk="medium"),
    CodingParameter("VIM_TV", "Video in Motion (TV)", "HU_NBT",
                     0x3000, 5, 4, "bool", category="Infotainment",
                     icon="📺", description="Enable TV while driving",
                     risk="medium"),
    CodingParameter("LEGAL_DISCLAIMER", "Legal Disclaimer", "HU_NBT",
                     0x3000, 2, 0, "bool", category="Infotainment",
                     icon="⚠️", description="Show iDrive safety warnings on startup"),
    CodingParameter("SPORT_DISPLAY", "Sport Displays", "HU_NBT",
                     0x3000, 8, 2, "bool", category="Infotainment",
                     icon="🏎️", description="Enable sport performance displays"),
    CodingParameter("SPORT_DISPLAY_FES", "Sport Display FES", "HU_NBT",
                     0x3000, 8, 3, "bool", category="Infotainment",
                     icon="🏎️", description="Enable sport display with driving mode"),
    CodingParameter("ACOUSTIC_LOCK", "Acoustic Lock Confirm", "HU_NBT",
                     0x3000, 20, 5, "bool", category="Comfort",
                     icon="🔊", description="Sound confirmation when locking"),
    CodingParameter("REVERSE_GONG", "Reverse Gear Warning", "HU_NBT",
                     0x3000, 21, 2, "bool", category="Safety",
                     icon="🔔", description="Acoustic warning in reverse gear"),
    CodingParameter("LDW_HU", "Lane Departure Warning", "HU_NBT",
                     0x3000, 15, 0, "enum",
                     {0x00: "Inactive", 0x01: "Generation 1"},
                     category="ADAS", icon="🛣️",
                     description="Lane departure warning system"),
    CodingParameter("PEDESTRIAN_WARN", "Pedestrian Warning", "HU_NBT",
                     0x3000, 14, 0, "bool", category="ADAS",
                     icon="🚶", description="Pedestrian collision warning"),

    # -- NBT-specific (iDrive 4.x) --
    CodingParameter("NBT_VOICE_VOL", "Navigation Voice Volume", "HU_NBT",
                     0x3000, 18, None, "byte", category="Infotainment",
                     icon="🔊", description="Default navigation voice guidance volume"),
    CodingParameter("NBT_STARTUP_ANIM", "Startup Animation", "HU_NBT",
                     0x3000, 4, 0, "bool", category="Infotainment",
                     icon="✨", description="iDrive startup animation on boot"),
    CodingParameter("NBT_SEATBELT_GONG", "Seatbelt Warning Gong", "HU_NBT",
                     0x3000, 21, 0, "bool", category="Safety",
                     icon="🔔", description="Seatbelt reminder acoustic warning"),

    # -- NBT Evo ONLY (Not available on NBT non-Evo) --
    CodingParameter("HMI_VERSION", "iDrive UI Version", "HU_NBT",
                     0x3000, 12, None, "enum",
                     {0x02: "iDrive 5++", 0x03: "iDrive 6 Lite"},
                     category="Infotainment", icon="🎨",
                     description="HMI visual theme version (NBT Evo only)",
                     requires_evo=True),
    CodingParameter("CARPLAY", "Apple CarPlay", "HU_NBT",
                     0x3001, 2, 0, "bool", category="Connectivity",
                     icon="📱", description="Enable Apple CarPlay (NBT Evo only)",
                     requires_evo=True),
    CodingParameter("JCW_RING", "JCW Ring Effect", "HU_NBT",
                     0x3000, 22, 0, "bool", category="Infotainment",
                     icon="🏁", description="Sport ring gauge animation (NBT Evo only)",
                     requires_evo=True),

    # ═══════════════════════════════════════
    # HU_CIC (0x60) — CIC Head Unit
    # iDrive 3.x specific parameters
    # ═══════════════════════════════════════
    CodingParameter("CIC_VIM_DVD", "Video in Motion (DVD)", "HU_CIC",
                     0x3000, 4, 3, "bool", category="Infotainment",
                     icon="🎬", description="Enable DVD playback while driving (CIC)",
                     risk="medium"),
    CodingParameter("CIC_VIM_TV", "Video in Motion (TV)", "HU_CIC",
                     0x3000, 4, 4, "bool", category="Infotainment",
                     icon="📺", description="Enable TV while driving (CIC)",
                     risk="medium"),
    CodingParameter("CIC_LEGAL_DISCLAIMER", "Legal Disclaimer", "HU_CIC",
                     0x3000, 2, 0, "bool", category="Infotainment",
                     icon="⚠️", description="Show iDrive safety warnings on startup"),
    CodingParameter("CIC_SPORT_DISPLAY", "Sport Displays", "HU_CIC",
                     0x3000, 6, 2, "bool", category="Infotainment",
                     icon="🏎️", description="Enable sport performance displays (CIC)"),
    CodingParameter("CIC_ENHANCED_BT", "Enhanced Bluetooth", "HU_CIC",
                     0x3000, 8, 0, "bool", category="Connectivity",
                     icon="📶", description="Enable enhanced Bluetooth audio streaming"),
    CodingParameter("CIC_NAV_VOICE_VOL", "Navigation Voice Volume", "HU_CIC",
                     0x3000, 12, None, "byte", category="Infotainment",
                     icon="🔊", description="Default navigation voice guidance volume"),
    CodingParameter("CIC_STARTUP_ANIM", "Startup Animation", "HU_CIC",
                     0x3000, 3, 0, "bool", category="Infotainment",
                     icon="✨", description="iDrive startup animation on boot"),
    CodingParameter("CIC_ACOUSTIC_LOCK", "Acoustic Lock Confirm", "HU_CIC",
                     0x3000, 16, 5, "bool", category="Comfort",
                     icon="🔊", description="Sound confirmation when locking (CIC)"),

    # ═══════════════════════════════════════
    # KOMBI (0x70) — Instrument Cluster
    # ═══════════════════════════════════════
    CodingParameter("DIGITAL_SPEED", "Digital Speedometer", "KOMBI",
                     0x3000, 0, 4, "bool", category="Instrument Cluster",
                     icon="🔢", description="Show digital speed readout in cluster"),
    CodingParameter("SPEED_LIMIT", "Speed Limit Display", "KOMBI",
                     0x3000, 3, 0, "bool", category="Instrument Cluster",
                     icon="⚠️", description="Display detected speed limit in cluster"),
    CodingParameter("SPORT_DISPLAY_K", "Sport Display (Cluster)", "KOMBI",
                     0x3003, 1, 2, "bool", category="Instrument Cluster",
                     icon="🏎️", description="Sport mode display in instrument cluster"),
    CodingParameter("FARBSET_NEU", "New Color Set", "KOMBI",
                     0x3000, 6, 0, "enum",
                     {0x00: "Classic (alt)", 0x01: "New (neu)"},
                     category="Instrument Cluster", icon="🎨",
                     description="Instrument cluster color theme"),
    CodingParameter("NAVI_COLOR", "Navigation Color Table", "KOMBI",
                     0x3000, 7, None, "enum",
                     {0x02: "iDrive 5 Colors", 0x03: "2021 Colors"},
                     category="Instrument Cluster", icon="🎨",
                     description="Navigation map color scheme"),
    CodingParameter("LDW_KOMBI", "LDW Display (TLC)", "KOMBI",
                     0x3000, 10, 0, "bool", category="ADAS",
                     icon="🛣️", description="Lane departure display in cluster"),
    CodingParameter("R_GANG_AKUSTIK", "Reverse Gear Sound", "KOMBI",
                     0x3000, 16, 3, "bool", category="Safety",
                     icon="🔔", description="Reverse gear acoustic indicator in cluster"),

    # ═══════════════════════════════════════
    # BDC / FRM (0x40 / 0x18) — Body Domain
    # ═══════════════════════════════════════
    CodingParameter("MIRROR_FOLD", "Auto-Fold Mirrors on Lock", "BDC",
                     0x3056, 0, None, "byte", category="Comfort",
                     icon="🪞", description="Auto fold mirrors when locking (0x00=instant)"),
    CodingParameter("DRL_BRIGHTNESS", "DRL Brightness", "BDC",
                     0x3000, 4, None, "byte", category="Lighting",
                     icon="💡", description="Daytime running light brightness level"),
    CodingParameter("PEDESTRIAN_WARN_BDC", "Pedestrian Warning", "BDC",
                     0x3000, 12, 0, "bool", category="ADAS",
                     icon="🚶", description="Daytime pedestrian collision warning"),
    CodingParameter("LDW_VIBRATION", "LDW Steering Vibration", "BDC",
                     0x3000, 18, 0, "bool", category="ADAS",
                     icon="🛣️", description="Steering wheel vibration for lane departure"),
    CodingParameter("LDW_WARNING", "LDW Warning Active", "BDC",
                     0x3000, 19, 0, "bool", category="ADAS",
                     icon="🛣️", description="Enable lane departure warning system"),
    CodingParameter("FES_LAST_MODE", "Remember Drive Mode", "BDC",
                     0x3000, 25, 0, "bool", category="Comfort",
                     icon="🏎️", description="Remember last selected driving mode"),
    CodingParameter("AMBIENT_LAYER", "Ambient Light Layer", "BDC",
                     0x3000, 30, None, "enum",
                     {0x00: "Inactive", 0x01: "Layer 1"},
                     category="Lighting", icon="💡",
                     description="Ambient interior lighting configuration"),

    # ═══════════════════════════════════════
    # FRM (0x18) — Footwell Module (F32 specific)
    # ═══════════════════════════════════════
    CodingParameter("NEEDLE_SWEEP", "Needle Sweep on Start", "FRM",
                     0x3000, 0, 0, "bool", category="Instrument Cluster",
                     icon="🎯", description="Gauge needle sweep animation on engine start"),
    CodingParameter("WELCOME_LIGHT", "Welcome Light", "FRM",
                     0x3000, 2, 0, "bool", category="Lighting",
                     icon="💡", description="Exterior welcome light on unlock"),
    CodingParameter("EXIT_LIGHT", "Pathway Lighting", "FRM",
                     0x3000, 2, 1, "bool", category="Lighting",
                     icon="💡", description="Exterior pathway light delay after lock"),

    # ═══════════════════════════════════════
    # KAFAS (0x5D) — Camera ADAS
    # ═══════════════════════════════════════
    CodingParameter("SLI_ENABLE", "Speed Limit Info", "KAFAS",
                     0x3000, 2, 0, "enum",
                     {0x00: "Off", 0x01: "Enabled"},
                     category="ADAS", icon="⚠️",
                     description="Camera-based speed limit detection"),
    CodingParameter("NPI_ENABLE", "No-Pass Info", "KAFAS",
                     0x3000, 3, 0, "enum",
                     {0x00: "Off", 0x01: "Enabled"},
                     category="ADAS", icon="🚫",
                     description="No-passing zone detection and display"),
    CodingParameter("LDW_KAFAS", "Lane Departure Warning", "KAFAS",
                     0x3000, 5, None, "enum",
                     {0x00: "Off", 0x01: "On (F-series)"},
                     category="ADAS", icon="🛣️",
                     description="Camera-based lane departure warning"),
]

# Group parameters by ECU
PARAMS_BY_ECU = {}
for p in F_SERIES_PARAMS:
    if p.ecu not in PARAMS_BY_ECU:
        PARAMS_BY_ECU[p.ecu] = []
    PARAMS_BY_ECU[p.ecu].append(p)

# Group parameters by category
PARAMS_BY_CATEGORY = {}
for p in F_SERIES_PARAMS:
    if p.category not in PARAMS_BY_CATEGORY:
        PARAMS_BY_CATEGORY[p.category] = []
    PARAMS_BY_CATEGORY[p.category].append(p)

# ECU name → target address
ECU_TARGETS = {
    "HU_NBT": 0x63,
    "HU_CIC": 0x60,
    "KOMBI": 0x70,
    "BDC": 0x40,
    "KAFAS": 0x5D,
    "FRM": 0x18,
}


class CodingManager:
    """Read and write CAFD coding data."""

    def __init__(self, connection_mgr):
        self.conn = connection_mgr
        self.coding_cache = {}  # {(ecu_addr, did): bytes}
        self.backup_data = {}   # backup before any write
        self.is_nbt_evo = False  # Set by app based on vehicle detection
        self.idrive_version = IDriveVersion.NBT  # Default

    def set_nbt_evo(self, is_evo: bool):
        """Set whether the head unit is NBT Evo (affects parameter availability)."""
        self.is_nbt_evo = is_evo
        if is_evo:
            self.idrive_version = IDriveVersion.NBT_EVO

    def set_idrive_version(self, version: IDriveVersion):
        """Set the detected iDrive version."""
        self.idrive_version = version
        self.is_nbt_evo = (version == IDriveVersion.NBT_EVO)

    def read_coding(self, ecu_name: str) -> Dict[int, bytes]:
        """Read all CAFD blocks from an ECU."""
        addr = ECU_TARGETS.get(ecu_name)
        if addr is None:
            logger.error(f"Unknown ECU: {ecu_name}")
            return {}

        self.conn.set_target_ecu(addr)
        self.conn.enter_session(0x03)  # Extended
        time.sleep(0.2)

        blocks = {}
        for did in range(CAFD_DID_START, CAFD_DID_END):
            data = self.conn.uds.read_did(did)
            if data and len(data) > 0:
                blocks[did] = data
                self.coding_cache[(addr, did)] = data
                logger.info(f"{ecu_name} DID 0x{did:04X}: {len(data)}B")
            time.sleep(0.1)

        return blocks

    def get_parameter_values(self, ecu_name: str) -> List[Dict]:
        """Read current values of all known parameters for an ECU."""
        params = PARAMS_BY_ECU.get(ecu_name, [])
        addr = ECU_TARGETS.get(ecu_name)
        if not params or addr is None:
            return []

        results = []
        for param in params:
            # Check if param requires NBT Evo
            if param.requires_evo and not self.is_nbt_evo:
                results.append({
                    "param": param,
                    "raw_value": None,
                    "display_value": "Not available (NBT Evo only)",
                    "available": False,
                    "evo_only": True,
                })
                continue

            # Check iDrive version compatibility
            if not param.is_available_for(self.idrive_version):
                results.append({
                    "param": param,
                    "raw_value": None,
                    "display_value": f"Requires {param.min_idrive.value}",
                    "available": False,
                })
                continue

            cache_key = (addr, param.did)
            if cache_key not in self.coding_cache:
                # Need to read this DID
                self.conn.set_target_ecu(addr)
                data = self.conn.uds.read_did(param.did)
                if data:
                    self.coding_cache[cache_key] = data

            coding_data = self.coding_cache.get(cache_key)
            if coding_data:
                raw = param.read_value(coding_data)
                results.append({
                    "param": param,
                    "raw_value": raw,
                    "display_value": param.display_value(raw) if raw is not None else "N/A",
                    "available": raw is not None,
                })
            else:
                results.append({
                    "param": param,
                    "raw_value": None,
                    "display_value": "N/A",
                    "available": False,
                })
            time.sleep(0.05)

        return results

    def write_parameter(self, ecu_name: str, param: CodingParameter,
                        new_value) -> Tuple[bool, str]:
        """Write a single parameter value to ECU. Auto-backups first."""
        addr = ECU_TARGETS.get(ecu_name)
        if addr is None:
            return False, "Unknown ECU"

        # Block writes to Evo-only params on non-Evo
        if param.requires_evo and not self.is_nbt_evo:
            return False, "This parameter requires NBT Evo hardware"

        # Block writes for incompatible iDrive versions
        if not param.is_available_for(self.idrive_version):
            return False, f"This parameter requires {param.min_idrive.value}"

        cache_key = (addr, param.did)
        if cache_key not in self.coding_cache:
            return False, "Must read coding data first"

        # Backup original
        original = self.coding_cache[cache_key]
        backup_key = f"{ecu_name}_0x{param.did:04X}"
        if backup_key not in self.backup_data:
            self.backup_data[backup_key] = bytes(original)
            logger.info(f"Backed up {backup_key}: {original.hex()}")

        # Modify
        modified = bytearray(original)
        modified = param.write_value(modified, new_value)

        if modified == original:
            return True, "No change needed"

        # Write to ECU
        self.conn.set_target_ecu(addr)
        self.conn.enter_session(0x03)
        time.sleep(0.2)

        ok, msg = self.conn.uds.write_did(param.did, bytes(modified))
        if ok:
            self.coding_cache[cache_key] = bytes(modified)
            logger.info(f"Written {param.name} = {new_value}")
            return True, "Written successfully"
        else:
            logger.error(f"Write failed: {msg}")
            return False, msg

    def save_backup(self, filepath: str):
        """Save all backup data to JSON file."""
        backup = {
            "timestamp": datetime.now().isoformat(),
            "idrive_version": self.idrive_version.value,
            "data": {k: v.hex() for k, v in self.backup_data.items()},
            "cache": {f"0x{addr:02X}_0x{did:04X}": data.hex()
                      for (addr, did), data in self.coding_cache.items()},
        }
        with open(filepath, 'w') as f:
            json.dump(backup, f, indent=2)
        logger.info(f"Backup saved to {filepath}")

    def load_backup(self, filepath: str) -> Dict:
        """Load backup from JSON file."""
        with open(filepath, 'r') as f:
            return json.load(f)
