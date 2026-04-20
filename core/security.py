"""
Security Access algorithms for BMW ECUs.
Combined from FSC Reader v14 + RFTX Flasher.
"""

import struct
import logging

logger = logging.getLogger("bimmertools.security")


def compute_key(seed: bytes, algorithm: str = "auto") -> bytes:
    """
    Compute security access key from seed.

    Algorithms:
        - "xor_add": (seed ^ 0x5A3C) + 0x7F1B  (BMW KWP2000 / MSD80/81)
        - "crc32":   CRC-32 polynomial 0x4C11DB7 (BMW UDS / MEVD17/MG1/MD1)
        - "xor_default": (seed ^ 0xA35C) + 0xF12B (fallback)
        - "auto":    Try CRC32 first (most common for F-series UDS)
    """
    if algorithm == "auto":
        # F-series UDS ECUs typically use CRC32 variant
        return _crc32_key(seed)

    if algorithm == "xor_add":
        return _xor_add_key(seed, 0x5A3C, 0x7F1B)

    if algorithm == "crc32":
        return _crc32_key(seed)

    if algorithm == "xor_default":
        return _xor_add_key(seed, 0xA35C, 0xF12B)

    # Brute-force: return list of candidates
    if algorithm == "brute":
        return _brute_force_keys(seed)

    logger.warning(f"Unknown algorithm: {algorithm}, using CRC32")
    return _crc32_key(seed)


def _xor_add_key(seed: bytes, xor_val: int, add_val: int) -> bytes:
    """XOR + ADD algorithm (KWP2000 style)."""
    if len(seed) == 2:
        s = struct.unpack(">H", seed)[0]
        k = ((s ^ xor_val) + add_val) & 0xFFFF
        return struct.pack(">H", k)
    elif len(seed) == 4:
        s = struct.unpack(">I", seed)[0]
        k = ((s ^ (xor_val << 16 | xor_val)) + (add_val << 16 | add_val)) & 0xFFFFFFFF
        return struct.pack(">I", k)
    else:
        # Generic: XOR each byte
        return bytes((b ^ (xor_val & 0xFF)) for b in seed)


def _crc32_key(seed: bytes) -> bytes:
    """CRC-32 polynomial 0x4C11DB7 (from RFTX Flasher)."""
    if len(seed) <= 2:
        s = int.from_bytes(seed, 'big')
        s = s << 16  # Pad to 32-bit
    else:
        s = int.from_bytes(seed, 'big')

    key = s
    for _ in range(32):
        if key & 0x80000000:
            key = ((key << 1) ^ 0x4C11DB7) & 0xFFFFFFFF
        else:
            key = (key << 1) & 0xFFFFFFFF

    if len(seed) <= 2:
        return struct.pack(">H", key & 0xFFFF)
    return struct.pack(">I", key)


def _brute_force_keys(seed: bytes) -> list:
    """Generate multiple key candidates for brute-force attempts."""
    keys = []

    # CRC32
    keys.append(_crc32_key(seed))

    # XOR+ADD variants
    for xor_val, add_val in [(0x5A3C, 0x7F1B), (0xA35C, 0xF12B),
                              (0xC5A3, 0x0000), (0xB9E7, 0x0000)]:
        keys.append(_xor_add_key(seed, xor_val, add_val))

    # Byte-level XOR
    for xor_byte in [0xC5, 0xA3, 0x5A, 0xFF]:
        keys.append(bytes(b ^ xor_byte for b in seed))

    # Complement
    keys.append(bytes(~b & 0xFF for b in seed))

    # Reverse
    keys.append(seed[::-1])

    return keys


def attempt_security_access(uds_client, level: int = 0x01,
                            algorithm: str = "auto") -> tuple:
    """
    Attempt full security access handshake.

    Returns: (success: bool, message: str)
    """
    # Request seed
    seed = uds_client.security_access_seed(level)
    if seed is None:
        return False, "no_response"

    # Check if already unlocked (all-zero seed)
    if all(b == 0 for b in seed):
        return True, "already_unlocked"

    logger.info(f"SA Level 0x{level:02X} seed: {seed.hex()}")

    if algorithm == "brute":
        # Try multiple keys
        candidates = _brute_force_keys(seed)
        for i, key in enumerate(candidates):
            ok, msg = uds_client.security_access_key(level, key)
            if ok:
                logger.info(f"SA unlocked with candidate #{i}")
                return True, f"unlocked (method {i})"
            if "exceededAttempts" in msg or "requiredTimeDelay" in msg:
                return False, msg
            # Re-request seed for next attempt
            if i < len(candidates) - 1:
                import time
                time.sleep(0.5)
                seed = uds_client.security_access_seed(level)
                if seed is None or all(b == 0 for b in seed):
                    return seed is not None, "unlocked_after_retry"
        return False, f"all_keys_rejected (seed={seed.hex()})"
    else:
        key = compute_key(seed, algorithm)
        ok, msg = uds_client.security_access_key(level, key)
        if ok:
            return True, "unlocked"
        return False, f"key_rejected: {msg} (seed={seed.hex()})"
