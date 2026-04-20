"""
BMW ENET Auto-Discovery — Finds BMW vehicles on the network automatically.
Scans link-local interfaces and probes HSFZ port 6801.
Works like BimmerCode/Bootmod3 — no IP input needed.
"""

import socket
import struct
import time
import logging
import threading
import subprocess
import re
from typing import List, Optional, Tuple

logger = logging.getLogger("bimmertools.discovery")

# HSFZ port
ENET_PORT = 6801

# Common BMW ENET IPs to try first (fast path)
COMMON_BMW_IPS = [
    "169.254.199.99",   # Most common default
    "169.254.0.1",      # Some configurations
    "169.254.1.1",
    "169.254.99.99",
    "169.254.10.10",
]

# HSFZ identification
CW_IDENT_REQ = 0x0010
CW_DIAG = 0x0001


def _build_hsfz_frame(cw, payload=b""):
    """Build HSFZ frame."""
    return struct.pack(">IH", len(payload), cw) + payload


def _probe_ip(ip: str, port: int = ENET_PORT, timeout: float = 1.5) -> bool:
    """Try to connect to a specific IP on HSFZ port. Returns True if alive."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        result = sock.connect_ex((ip, port))
        if result == 0:
            # Connected — send HSFZ ident to verify it's a BMW
            sock.sendall(_build_hsfz_frame(CW_IDENT_REQ))
            time.sleep(0.3)
            try:
                sock.settimeout(1.0)
                data = sock.recv(4096)
                if data and len(data) >= 6:
                    # Any valid HSFZ response = BMW confirmed
                    logger.info(f"BMW ENET found at {ip}:{port}")
                    sock.close()
                    return True
            except socket.timeout:
                # Connected but no HSFZ response — still might be BMW
                sock.close()
                return True
            except:
                pass
        sock.close()
    except:
        pass
    return False


def _get_link_local_interfaces() -> List[dict]:
    """Find network interfaces with link-local (169.254.x.x) addresses.
    This indicates an ENET cable is connected (BMW assigns link-local IPs).
    """
    interfaces = []
    try:
        import netifaces
        for iface in netifaces.interfaces():
            addrs = netifaces.ifaddresses(iface)
            if netifaces.AF_INET in addrs:
                for addr in addrs[netifaces.AF_INET]:
                    ip = addr.get('addr', '')
                    if ip.startswith('169.254.'):
                        interfaces.append({
                            'interface': iface,
                            'ip': ip,
                            'netmask': addr.get('netmask', '255.255.0.0'),
                        })
    except ImportError:
        # Fallback: parse ifconfig/ip output
        interfaces = _get_link_local_fallback()
    return interfaces


def _get_link_local_fallback() -> List[dict]:
    """Fallback method to detect link-local IPs without netifaces."""
    interfaces = []
    try:
        import sys
        if sys.platform == 'darwin':
            # macOS: use ifconfig
            output = subprocess.check_output(['ifconfig'], text=True, timeout=5)
            current_iface = None
            for line in output.split('\n'):
                iface_match = re.match(r'^(\w+):', line)
                if iface_match:
                    current_iface = iface_match.group(1)
                inet_match = re.search(r'inet (169\.254\.\d+\.\d+)', line)
                if inet_match and current_iface:
                    mask_match = re.search(r'netmask (0x[0-9a-f]+)', line)
                    interfaces.append({
                        'interface': current_iface,
                        'ip': inet_match.group(1),
                        'netmask': '255.255.0.0',
                    })
        elif sys.platform == 'linux':
            output = subprocess.check_output(['ip', 'addr'], text=True, timeout=5)
            current_iface = None
            for line in output.split('\n'):
                iface_match = re.match(r'\d+: (\w+):', line)
                if iface_match:
                    current_iface = iface_match.group(1)
                inet_match = re.search(r'inet (169\.254\.\d+\.\d+)', line)
                if inet_match and current_iface:
                    interfaces.append({
                        'interface': current_iface,
                        'ip': inet_match.group(1),
                        'netmask': '255.255.0.0',
                    })
        else:  # Windows
            output = subprocess.check_output(['ipconfig'], text=True, timeout=5)
            current_iface = None
            for line in output.split('\n'):
                if 'adapter' in line.lower():
                    current_iface = line.strip().rstrip(':')
                inet_match = re.search(r'(169\.254\.\d+\.\d+)', line)
                if inet_match and current_iface:
                    interfaces.append({
                        'interface': current_iface,
                        'ip': inet_match.group(1),
                        'netmask': '255.255.0.0',
                    })
    except Exception as e:
        logger.debug(f"Interface detection fallback error: {e}")
    return interfaces


def _scan_arp_table() -> List[str]:
    """Scan ARP table for 169.254.x.x entries (recently seen BMW devices)."""
    bmw_ips = []
    try:
        import sys
        if sys.platform in ('darwin', 'linux'):
            output = subprocess.check_output(['arp', '-a'], text=True, timeout=5)
            for line in output.split('\n'):
                match = re.search(r'(169\.254\.\d+\.\d+)', line)
                if match:
                    ip = match.group(1)
                    # Skip our own interface IPs
                    if ip not in [i['ip'] for i in _get_link_local_fallback()]:
                        bmw_ips.append(ip)
        else:  # Windows
            output = subprocess.check_output(['arp', '-a'], text=True, timeout=5)
            for line in output.split('\n'):
                match = re.search(r'(169\.254\.\d+\.\d+)', line)
                if match:
                    bmw_ips.append(match.group(1))
    except Exception as e:
        logger.debug(f"ARP scan error: {e}")
    return bmw_ips


def _ping_sweep_subnet(our_ip: str, callback=None) -> List[str]:
    """Quick ping sweep of nearby IPs in the link-local subnet.
    Only scans a small range around common BMW addresses.
    """
    found = []
    # BMW typically uses these ranges in 169.254.x.x
    # We don't scan the full /16 — just smart candidates
    candidate_ips = set()

    # Add common BMW IPs
    for ip in COMMON_BMW_IPS:
        candidate_ips.add(ip)

    # If we have a link-local IP, scan nearby range
    parts = our_ip.split('.')
    if len(parts) == 4:
        base = f"169.254.{parts[2]}"
        for last in range(1, 20):
            candidate_ips.add(f"{base}.{last}")
        # Also try the mirrored address (common pattern)
        candidate_ips.add(f"169.254.{parts[2]}.{255 - int(parts[3])}")

    # Remove our own IP
    candidate_ips.discard(our_ip)

    if callback:
        callback(f"🔍 Probing {len(candidate_ips)} candidate IPs...")

    for ip in candidate_ips:
        if _probe_ip(ip, timeout=0.8):
            found.append(ip)
            if callback:
                callback(f"✅ Found BMW at {ip}")

    return found


class ENETDiscovery:
    """BMW ENET Auto-Discovery — finds vehicles without manual IP input."""

    def __init__(self):
        self.discovered_vehicles = []
        self._scanning = False

    @property
    def scanning(self):
        return self._scanning

    def discover(self, callback=None, fast_only=False) -> List[dict]:
        """
        Auto-discover BMW vehicles on the network.
        
        Discovery phases:
        1. Quick probe of common BMW IPs (< 2 sec)
        2. Check ARP table for recent BMW devices
        3. Detect link-local interfaces (ENET cable plugged in)
        4. Smart subnet scan (if cable detected, < 10 sec)
        
        Returns list of discovered vehicles: [{"ip": str, "port": int, "method": str}]
        """
        self._scanning = True
        self.discovered_vehicles = []
        found_ips = set()

        if callback:
            callback("🔍 Starting BMW ENET auto-discovery...")

        # ── Phase 1: Quick probe common IPs ──
        if callback:
            callback("🔍 Phase 1: Probing known BMW IPs...")

        for ip in COMMON_BMW_IPS:
            if _probe_ip(ip, timeout=1.0):
                if ip not in found_ips:
                    found_ips.add(ip)
                    self.discovered_vehicles.append({
                        "ip": ip,
                        "port": ENET_PORT,
                        "method": "known_ip",
                    })
                    if callback:
                        callback(f"✅ BMW found at {ip} (known IP)")
                    # Fast path — found on first try
                    if fast_only:
                        self._scanning = False
                        return self.discovered_vehicles

        if self.discovered_vehicles:
            self._scanning = False
            return self.discovered_vehicles

        # ── Phase 2: Check ARP table ──
        if callback:
            callback("🔍 Phase 2: Checking ARP cache...")

        arp_ips = _scan_arp_table()
        for ip in arp_ips:
            if ip not in found_ips and _probe_ip(ip, timeout=1.0):
                found_ips.add(ip)
                self.discovered_vehicles.append({
                    "ip": ip,
                    "port": ENET_PORT,
                    "method": "arp_cache",
                })
                if callback:
                    callback(f"✅ BMW found at {ip} (ARP cache)")

        if self.discovered_vehicles:
            self._scanning = False
            return self.discovered_vehicles

        # ── Phase 3: Detect link-local interfaces ──
        if callback:
            callback("🔍 Phase 3: Scanning network interfaces...")

        interfaces = _get_link_local_interfaces()
        if not interfaces:
            interfaces = _get_link_local_fallback()

        if interfaces:
            for iface in interfaces:
                if callback:
                    callback(f"📡 Link-local interface: {iface['interface']} ({iface['ip']})")

            # ── Phase 4: Smart subnet scan ──
            if not fast_only:
                if callback:
                    callback("🔍 Phase 4: Scanning link-local subnet...")

                for iface in interfaces:
                    nearby = _ping_sweep_subnet(iface['ip'], callback)
                    for ip in nearby:
                        if ip not in found_ips:
                            found_ips.add(ip)
                            self.discovered_vehicles.append({
                                "ip": ip,
                                "port": ENET_PORT,
                                "method": "subnet_scan",
                                "interface": iface['interface'],
                            })
        else:
            if callback:
                callback("⚠️ No link-local (169.254.x.x) interfaces found")
                callback("💡 Make sure ENET cable is connected to your BMW")

        if not self.discovered_vehicles:
            if callback:
                callback("❌ No BMW vehicles found on the network")

        self._scanning = False
        return self.discovered_vehicles

    def quick_discover(self, callback=None) -> Optional[str]:
        """Quick discovery — returns first found IP or None."""
        results = self.discover(callback=callback, fast_only=True)
        if results:
            return results[0]["ip"]
        # Try full scan
        results = self.discover(callback=callback, fast_only=False)
        if results:
            return results[0]["ip"]
        return None
