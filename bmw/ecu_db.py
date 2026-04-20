"""
BMW ECU Database — addresses, names, capabilities.
Enhanced with iDrive version detection and CIC-specific FSC apps.
"""

from enum import Enum


class IDriveVersion(Enum):
    """iDrive system version."""
    CIC = "CIC"       # iDrive 3.x — older F-series / late E-series
    NBT = "NBT"       # iDrive 4.x — early F-series (2012-2016)
    NBT_EVO = "NBT_EVO"  # iDrive 5+/6 — later F-series (2016+)
    MGU = "MGU"        # iDrive 7+ — G-series


# ECU address → info mapping for F-series
ECU_DATABASE = {
    0x00: {"name": "Broadcast", "desc": "All ECUs", "coding": False, "fsc": False},
    0x10: {"name": "ZGW", "desc": "Central Gateway", "coding": True, "fsc": False},
    0x12: {"name": "EGS", "desc": "Electronic Transmission", "coding": True, "fsc": False},
    0x18: {"name": "FRM", "desc": "Footwell Module", "coding": True, "fsc": False},
    0x21: {"name": "CAS", "desc": "Car Access System", "coding": True, "fsc": False},
    0x28: {"name": "FLE", "desc": "Front Light Electronics", "coding": True, "fsc": False},
    0x2A: {"name": "FLA", "desc": "Headlight Left", "coding": True, "fsc": False},
    0x2B: {"name": "FLA_R", "desc": "Headlight Right", "coding": True, "fsc": False},
    0x30: {"name": "SAS", "desc": "Steering Angle Sensor", "coding": False, "fsc": False},
    0x37: {"name": "AMP", "desc": "HiFi Amplifier", "coding": True, "fsc": False},
    0x3C: {"name": "ACSM", "desc": "Airbag/Crash Module", "coding": True, "fsc": False},
    0x3F: {"name": "DDE/DME", "desc": "Engine ECU", "coding": True, "fsc": False},
    0x40: {"name": "BDC", "desc": "Body Domain Controller", "coding": True, "fsc": False},
    0x44: {"name": "EPS", "desc": "Electric Power Steering", "coding": True, "fsc": False},
    0x46: {"name": "DSC", "desc": "Dynamic Stability Control", "coding": True, "fsc": False},
    0x50: {"name": "PDC", "desc": "Park Distance Control", "coding": True, "fsc": False},
    0x53: {"name": "RFK", "desc": "Rear View Camera", "coding": True, "fsc": False},
    0x56: {"name": "IHKA", "desc": "Climate Control", "coding": True, "fsc": False},
    0x5D: {"name": "KAFAS", "desc": "Camera ADAS", "coding": True, "fsc": True},
    0x60: {"name": "HU_CIC", "desc": "Head Unit CIC (iDrive 3.x)", "coding": True, "fsc": True,
           "idrive": IDriveVersion.CIC},
    0x63: {"name": "HU_NBT", "desc": "Head Unit NBT/NBT Evo", "coding": True, "fsc": True,
           "idrive": IDriveVersion.NBT},
    0x70: {"name": "KOMBI", "desc": "Instrument Cluster", "coding": True, "fsc": False},
    0x72: {"name": "HUD", "desc": "Head-Up Display", "coding": True, "fsc": False},
    0x78: {"name": "AMPT", "desc": "Top HiFi Amplifier", "coding": True, "fsc": False},
    0x7F: {"name": "KAFAS2", "desc": "Camera ADAS 2", "coding": True, "fsc": True},
    0xA0: {"name": "TRSVC", "desc": "Telematics", "coding": True, "fsc": True},
    0xA8: {"name": "TCB", "desc": "Telematic Communication", "coding": True, "fsc": True},
}

# Default ECU scan order (most important first)
# First probe 0x63 (NBT), then 0x60 (CIC) for head unit detection
SCAN_ORDER = [
    0x63, 0x60, 0x70, 0x40, 0x3F, 0x21, 0x5D, 0x10, 0x56,
    0x44, 0x46, 0x50, 0x53, 0x18, 0x28, 0x37, 0x72,
    0x78, 0x7F, 0xA0, 0xA8, 0x30, 0x3C, 0x12,
]

# Vehicle DIDs — standard UDS
VEHICLE_DIDS = {
    0xF190: "VIN",
    0xF18C: "ECU_Serial",
    0xF186: "ActiveSession",
    0xF187: "SparePartNumber",
    0xF188: "ECU_SW_Number",
    0xF189: "ECU_SW_Version",
    0xF18A: "SystemSupplierID",
    0xF18B: "ECU_ManufDate",
    0xF191: "HW_Version",
    0xF192: "SupplierHW_Number",
    0xF193: "SupplierHW_Version",
    0xF194: "SupplierSW_Number",
    0xF195: "SupplierSW_Version",
    0xF197: "SystemName",
    0xF198: "RepairShopCode",
    0xF199: "ProgrammingDate",
    0xF19E: "TesterSerialNumber",
}

# iDrive version detection DIDs
IDRIVE_DETECTION_DIDS = {
    0xF197: "SystemName",      # Contains "NBT", "CIC", "EVO", etc.
    0xF189: "ECU_SW_Version",  # SW version for Evo detection
    0xF191: "HW_Version",      # HW version contains platform info
}

# BMW FSC Application IDs — Complete set
FSC_APPS = {
    0x0001: "FSC_BASE",
    0x0002: "FSC_NAVI_ENABLER",
    0x0003: "FSC_NAVI_UPDATE",
    0x0005: "FSC_USB_MAP_UPDATE",
    0x0006: "FSC_APPLE_CARPLAY",
    0x0007: "FSC_REAL_TIME_TRAFFIC",
    0x0008: "FSC_CONNECTED_DRIVE",
    0x0009: "FSC_REMOTE_SERVICES",
    0x000A: "FSC_CONCIERGE",
    0x000B: "FSC_INTERNET",
    0x000C: "FSC_ONLINE_SPEECH",
    0x000D: "FSC_ONLINE_NEWS",
    0x000E: "FSC_ONLINE_WEATHER",
    0x000F: "FSC_ENHANCED_BT",
    0x0010: "FSC_WIFI_HOTSPOT",
    0x0011: "FSC_MUSIC_STREAM",
    0x0012: "FSC_OFFICE",
    0x0013: "FSC_SOCIAL_MEDIA",
    0x0014: "FSC_VIDEO_PLAYBACK",
    0x0016: "FSC_TOUCHSCREEN",
    0x0017: "FSC_BMW_APPS",
    0x0018: "FSC_GESTURE_CTRL",
    0x0019: "FSC_VIM_DVD",
    0x001A: "FSC_VIM_TV",
    0x001B: "FSC_SPEED_LIMIT_INFO",
    0x001E: "FSC_LIFETIME_ACTIVATION",
    0x007E: "FSC_SPEED_LIMIT_INFO_7E",
    0x009C: "FSC_BMW_APP_9C",
    0x00BF: "FSC_PEDESTRIAN_WARN_BF",
    0x00DE: "FSC_APP_DE",
}

# FSC Apps available on CIC (subset — CIC doesn't support CarPlay, Touchscreen, Gesture, etc.)
FSC_APPS_CIC = {
    0x0001, 0x0002, 0x0003, 0x0005, 0x0007, 0x0008, 0x0009,
    0x000A, 0x000B, 0x000F, 0x0014, 0x0019, 0x001A, 0x001B,
    0x001E,
}

# FSC Apps that require NBT Evo
FSC_APPS_EVO_ONLY = {
    0x0006,  # CarPlay
    0x0016,  # Touchscreen
    0x0018,  # Gesture Control
}

# Human-friendly FSC names
FSC_DISPLAY_NAMES = {
    0x0001: "Base Package",
    0x0002: "Navigation Enabler",
    0x0003: "Navigation Update",
    0x0005: "USB Map Update",
    0x0006: "Apple CarPlay",
    0x0007: "Real Time Traffic",
    0x0008: "ConnectedDrive",
    0x0009: "Remote Services",
    0x000A: "Concierge",
    0x000B: "Internet",
    0x000C: "Online Speech",
    0x000D: "Online News",
    0x000E: "Online Weather",
    0x000F: "Enhanced Bluetooth",
    0x0010: "WiFi Hotspot",
    0x0011: "Music Streaming",
    0x0012: "Office",
    0x0013: "Social Media",
    0x0014: "Video Playback",
    0x0016: "Touchscreen",
    0x0017: "BMW Apps",
    0x0018: "Gesture Control",
    0x0019: "Video in Motion (DVD)",
    0x001A: "Video in Motion (TV)",
    0x001B: "Speed Limit Info",
    0x001E: "Lifetime Activation",
    0x007E: "Speed Limit Info (7E)",
    0x009C: "BMW App (9C)",
    0x00BF: "Pedestrian Warning",
    0x00DE: "App (DE)",
}

FSC_ICONS = {
    0x0001: "📦",
    0x0002: "🗺️",
    0x0003: "🗺️",
    0x0005: "💿",
    0x0006: "📱",
    0x0007: "🚦",
    0x0008: "🌐",
    0x0009: "📡",
    0x000A: "🎩",
    0x000B: "🌐",
    0x000C: "🗣️",
    0x000D: "📰",
    0x000E: "🌤️",
    0x000F: "📶",
    0x0010: "📶",
    0x0011: "🎵",
    0x0012: "💼",
    0x0013: "👥",
    0x0014: "🎥",
    0x0016: "👆",
    0x0017: "📲",
    0x0018: "🤏",
    0x0019: "🎬",
    0x001A: "📺",
    0x001B: "⚠️",
    0x001E: "♾️",
    0x007E: "⚠️",
    0x009C: "📲",
    0x00BF: "🚶",
    0x00DE: "📲",
}


def get_ecu_info(address: int) -> dict:
    """Get ECU info by address, with fallback."""
    if address in ECU_DATABASE:
        return ECU_DATABASE[address]
    return {
        "name": f"ECU_0x{address:02X}",
        "desc": f"Unknown ECU at 0x{address:02X}",
        "coding": False,
        "fsc": False,
    }


def get_fsc_display_name(app_id: int) -> str:
    return FSC_DISPLAY_NAMES.get(app_id, f"App 0x{app_id:04X}")


def get_fsc_icon(app_id: int) -> str:
    return FSC_ICONS.get(app_id, "🔑")


def is_fsc_supported(app_id: int, idrive_version: IDriveVersion) -> bool:
    """Check if an FSC app is supported on a given iDrive version."""
    if idrive_version == IDriveVersion.CIC:
        return app_id in FSC_APPS_CIC
    elif idrive_version == IDriveVersion.NBT:
        return app_id not in FSC_APPS_EVO_ONLY
    return True  # NBT Evo supports all


def get_fsc_apps_for_idrive(idrive_version: IDriveVersion) -> dict:
    """Get FSC apps filtered by iDrive version."""
    return {
        app_id: name for app_id, name in FSC_APPS.items()
        if is_fsc_supported(app_id, idrive_version)
    }
