"""Plant one fault at a time in a copy of configs/ and confirm the checker reports it.

Usage: python tools/test_verify_policy.py
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FAULTS = [   # what is broken, file, text to find, replacement, words expected in the report
    ("weapons workshop given Internet access", "VEC-CORE-01", "ip access-list extended WEAPONS-MFG-IN\n", "ip access-list extended WEAPONS-MFG-IN\n permit ip any any\n", "VEC/WEAPONS-MFG"),
    ("guests allowed into the internal network", "RAB-CORE-01", " ip access-group WELFARE-IN in\n", "", "RAB-CORE-01: ACL WELFARE-IN defined but not used"),
    ("Internet allowed to reach the inside", "HQ-FW-01", "access-list OUTSIDE-IN extended deny ip any any", "access-list OUTSIDE-IN extended permit ip any any", "Internet -> "),
    ("hole on the backup HQ path only", "HQ-FW-01", "access-list WAN2-IN extended deny ip any 10.0.0.0 255.0.0.0", "access-list WAN2-IN extended permit ip any 10.0.0.0 255.0.0.0", "via HQ-CORE-01 HQ-FW-01 wan2"),
    ("hole on the standby firewall only", "HQ-FW-02", "access-list WAN-IN extended deny ip any 10.0.0.0 255.0.0.0", "access-list WAN-IN extended permit ip any 10.0.0.0 255.0.0.0", "via HQ-CORE-01 HQ-FW-02"),
    ("hand-set addresses accepted", "FAB-CORE-01", " permit ip 10.20.30.0 0.0.0.15 10.0.20.0", " permit ip 10.20.30.0 0.0.0.31 10.0.20.0", "outside the DHCP range"),
    ("different IPsec key at one end", "FAB-RTR-01", "HqFab-Psk-9142xQ", "SomethingElse", "pre-shared keys differ"),
    ("different OSPF key at one end", "FAB-RTR-01", "OspfHF-61", "SomethingElse", "OSPF key"),
    ("login lockout removed", "SAB-CORE-01", "login block-for 120 attempts 3 within 60\n", "", "no login lockout"),
    ("Telnet allowed", "ATB-ACC-01", "transport input ssh", "transport input all", "not limited to SSH"),
    ("port security removed", "FAB-ACC-01", " switchport port-security\n", "", "without port security"),
    ("802.1X login removed from a port", "HQ-ACC-01", " authentication port-control auto\n", "", "802.1X login"),
    ("HQ routers no longer share a MAC address", "HQ-RTR-02", " mac-address 0200.5ec0.0001\n", "", "share one MAC address"),
    ("HQ core switches no longer share a MAC address", "HQ-CORE-02", " mac-address 0200.5ec0.0002\n", "", "HQ-CORE-01 and HQ-CORE-02 must share"),
    ("hole on the standby core switch only", "HQ-CORE-02", "ip access-list extended INTELLIGENCE-IN\n", "ip access-list extended INTELLIGENCE-IN\n permit ip any any\n", "via HQ-CORE-02"),
    ("HQ and Internet traffic split over two IPsec agreements", "SAB-RTR-01", "VPN-H2\n permit ip 10.0.0.0 0.255.255.255 any\n", "VPN-H2\n permit ip any 10.0.0.0 0.255.255.255\n", "must cover HQ and Internet traffic together"),
    ("standby core switch missing from one gateway", "HQ-CORE-02", " standby 30 ip 10.10.30.1\n", "", "VLAN 30 does not share its gateway"),
    ("standby servers preferred over the main ones", "HQ-CORE-02", " ip address 10.10.50.9 255.255.255.240\n", " ip address 10.10.50.9 255.255.255.248\n", "must announce the main servers"),
    ("hole for the standby servers only", "HQ-CORE-02", "ip access-list extended SERVERS-IN\n", "ip access-list extended SERVERS-IN\n permit ip any any\n", "via HQ-CORE-02"),
    ("both core switches hand out the same addresses", "HQ-CORE-02", "ip dhcp excluded-address 10.10.20.1 10.10.20.9\n", "ip dhcp excluded-address 10.10.20.1 10.10.20.4\n", "could hand out the same address"),
]


def run(folder):
    r = subprocess.run([sys.executable, os.path.join(HERE, "verify_policy.py")], capture_output=True, text=True,
                       env={**os.environ, "SKYSHIELD_CONFIGS": folder})
    return r.returncode, r.stdout + r.stderr


def case(fault):
    what, device, old, new, words = fault
    with tempfile.TemporaryDirectory() as tmp:
        folder = os.path.join(tmp, "configs")
        shutil.copytree(os.path.join(HERE, "..", "configs"), folder)
        if device:
            path = glob.glob(os.path.join(folder, "*", device + ".cfg"))[0]
            text = open(path, encoding="utf8").read()
            assert old in text, f"{device}: text to break was not found"
            open(path, "w", encoding="utf8", newline="\n").write(text.replace(old, new))
        code, out = run(folder)
    return what, words in out and code == (1 if device else 0), out


def main():
    failed = 0
    with ThreadPoolExecutor(4) as pool:   # the cases are independent, so run four at a time
        for what, ok, out in pool.map(case, [("nothing", None, "", "", "0 problem(s)")] + FAULTS):
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  broken: {what}")
            if not ok:
                print(out)
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
