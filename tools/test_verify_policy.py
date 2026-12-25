"""Plant one fault at a time in a copy of configs/ and confirm the checker reports it.

Usage: python tools/test_verify_policy.py
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FAULTS = [   # what is broken, file, text to find, replacement, words expected in the report
    ("weapons workshop given Internet access", "VEC-CORE-01", "ip access-list extended WEAPONS-MFG-IN\n", "ip access-list extended WEAPONS-MFG-IN\n permit ip any any\n", "VEC/WEAPONS-MFG"),
    ("guests allowed into the internal network", "RAB-CORE-01", " ip access-group WELFARE-IN in\n", "", "RAB-CORE-01: ACL WELFARE-IN defined but not used"),
    ("Internet allowed to reach the inside", "HQ-FW-01", "access-list OUTSIDE-IN extended deny ip any any", "access-list OUTSIDE-IN extended permit ip any any", "Internet -> "),
    ("hole on the backup HQ path only", "HQ-FW-01", "access-list WAN2-IN extended deny ip any 10.0.0.0 255.0.0.0", "access-list WAN2-IN extended permit ip any 10.0.0.0 255.0.0.0", "via HQ-FW-01 wan2"),
    ("hole on the standby firewall only", "HQ-FW-02", "access-list WAN-IN extended deny ip any 10.0.0.0 255.0.0.0", "access-list WAN-IN extended permit ip any 10.0.0.0 255.0.0.0", "via HQ-FW-02"),
    ("hand-set addresses accepted", "FAB-CORE-01", " permit ip 10.20.30.0 0.0.0.15 10.0.20.0", " permit ip 10.20.30.0 0.0.0.31 10.0.20.0", "outside the DHCP range"),
    ("different IPsec key at one end", "FAB-RTR-01", "HqFab-Psk-9142xQ", "SomethingElse", "pre-shared keys differ"),
    ("different OSPF key at one end", "FAB-RTR-01", "OspfHF-61", "SomethingElse", "OSPF key"),
    ("login lockout removed", "SAB-CORE-01", "login block-for 120 attempts 3 within 60\n", "", "no login lockout"),
    ("Telnet allowed", "ATB-ACC-01", "transport input ssh", "transport input all", "not limited to SSH"),
    ("port security removed", "FAB-ACC-01", " switchport port-security\n", "", "without port security"),
    ("802.1X login removed from a port", "HQ-ACC-01", " authentication port-control auto\n", "", "802.1X login"),
    ("HQ routers no longer share a MAC address", "HQ-RTR-02", " mac-address 0200.5ec0.0001\n", "", "share one MAC address"),
]


def run(folder):
    r = subprocess.run([sys.executable, os.path.join(HERE, "verify_policy.py")], capture_output=True, text=True,
                       env={**os.environ, "SKYSHIELD_CONFIGS": folder})
    return r.returncode, r.stdout + r.stderr


def main():
    failed = 0
    for what, device, old, new, words in [("nothing", None, "", "", "0 problem(s)")] + FAULTS:
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "configs")
            shutil.copytree(os.path.join(HERE, "..", "configs"), folder)
            if device:
                path = glob.glob(os.path.join(folder, "*", device + ".cfg"))[0]
                text = open(path, encoding="utf8").read()
                assert old in text, f"{device}: text to break was not found"
                open(path, "w", encoding="utf8", newline="\n").write(text.replace(old, new))
            code, out = run(folder)
        ok = words in out and code == (1 if device else 0)
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  broken: {what}")
        if not ok:
            print(out)
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
