"""Check the access policy against the configuration files in configs/.

Follows a first packet and its reply from every user VLAN to every other VLAN,
the DMZ, the Internet and the WAN routers, through each ACL on the path.
It models ACLs only, not routing, NAT or IPsec, so it complements live tests.
It also checks that both ends of each link match and that every device is hardened.

Usage: python tools/verify_policy.py [--matrix]
"""
import glob
import ipaddress as ip
import os
import re
import sys

ROOT = os.environ.get("SKYSHIELD_CONFIGS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "configs")
PORT = {"domain": 53, "www": 80, "smtp": 25, "pop3": 110, "ftp": 21, "bootpc": 68,
        "bootps": 67, "isakmp": 500}
num = lambda p: PORT.get(p) or int(p)
val = lambda a: int(ip.ip_address(a))


def rule(text, asa):
    """Parse one ACE into (permit, proto, src, sport, dst, dport, extra)."""
    t = text.split()
    act, proto, t = t[0] == "permit", t[1], t[2:]

    def addr():
        a = t.pop(0)
        if a == "any":
            return 0, 0
        if a == "host":
            return val(t.pop(0)), 0xFFFFFFFF
        m = val(t.pop(0))
        m = m if asa else m ^ 0xFFFFFFFF
        return val(a) & m, m

    def port():
        if t and t[0] in ("eq", "gt"):
            return t.pop(0), num(t.pop(0))

    s = addr(); sp = port(); d = addr(); dp = port()
    return act, proto, s, sp, d, dp, " ".join(t)


def load():
    acl, bind, vlans = {}, {}, {}
    for f in glob.glob(os.path.join(ROOT, "*", "*.cfg")):
        h = os.path.basename(f)[:-4]
        cur = iface = None
        for l in open(f, encoding="utf8"):
            l = l.rstrip()
            if m := re.match(r"ip access-list extended (\S+)", l):
                cur = m[1]; acl[h, cur] = []
            elif m := re.match(r"access-list (\S+) extended (.*)", l):
                acl.setdefault((h, m[1]), []).append(rule(m[2], True))
            elif cur and re.match(r" (permit|deny) ", l):
                acl[h, cur].append(rule(l.strip(), False))
            elif not l.startswith(" "):
                cur = None
            if m := re.match(r"interface (\S+)", l):
                iface = m[1]
            elif m := re.match(r" description (\S+)$", l):
                name = m[1]
            elif (m := re.match(r" ip address (\S+) (\S+)", l)) and iface and iface.startswith("Vlan") and "CORE" in h and (h, iface) not in (("HQ-CORE-01", "Vlan50"),):   # the standby copy holds the whole server subnet
                vlans[h[:3].strip("-"), int(iface[4:])] = (name, ip.ip_network(f"{m[1]}/{m[2]}", False))
            elif m := re.match(r" ip access-group (\S+) in", l):
                bind[h, iface] = m[1]
            elif m := re.match(r"access-group (\S+) in interface (\S+)", l):
                bind[h, m[2]] = m[1]
    return acl, bind, vlans


ACL, BIND, VLANS = load()
# HQ firewall, its WAN interface, and the HQ core switch in use, with every combination of main and standby
PATHS = [(f, w, c) for c in ("HQ-CORE-01", "HQ-CORE-02") for f, w in (("HQ-FW-01", "wan1"), ("HQ-FW-01", "wan2"), ("HQ-FW-02", "wan"))]
FW, WAN, CORE = PATHS[0]


def consistency():
    """Compare both ends of every link, and every reference to an ACL or VLAN."""
    bad, ends, psk = [], {}, {}
    for f in glob.glob(os.path.join(ROOT, "*", "*.cfg")):
        h = os.path.basename(f)[:-4]
        t = open(f, encoding="utf8").read()
        for peer_key, peer in re.findall(r"^crypto isakmp key (\S+) address (\S+)", t, re.M):
            psk[h, peer] = peer_key
        for name, body in re.findall(r"^interface (\S+)\n((?: .*\n)+)", t, re.M):
            if m := re.search(r"^ ip address (\S+) (255\.255\.255\.252)", body, re.M):
                net = str(ip.ip_network(f"{m[1]}/{m[2]}", False))
                g = lambda rx: (re.search(rx, body) or [None, None])[1]
                ends.setdefault(net, []).append((h, name, m[1], g(r"md5 (\S+)"), g(r"ospf cost (\d+)"), g(r"hello-interval (\d+)"), bool(g(r"(crypto map)"))))
        used = set(re.findall(r"(?:ip access-group|match address|access-group|source list) (\S+)", t))
        have = set(re.findall(r"^ip access-list extended (\S+)|^access-list (\S+) extended", t, re.M))
        have = {x or y for x, y in have}
        bad += [f"{h}: ACL {a} used but not defined" for a in used - have] + [f"{h}: ACL {a} defined but not used" for a in have - used]
        names = re.findall(r"^ nameif (\S+)", t, re.M)
        bad += [f"{h}: interface name {a} is a prefix of {b}, so Packet Tracer applies its commands to {b}"
                for a in names for b in names if a != b and b.startswith(a)]
        bad += [f"{h}: firewall interface {n} has no access list" for n in names if n not in ("inside", "core2") and (h, n) not in BIND]
        if "switchport" in t:
            vl = set(re.findall(r"^vlan (\d+)", t, re.M))
            for v in set(re.findall(r"(?:access|native) vlan (\d+)", t)) | {v for l in re.findall(r"allowed vlan (\S+)", t) for v in l.split(",")}:
                if v not in vl:
                    bad.append(f"{h}: VLAN {v} used but not created")
    for f in glob.glob(os.path.join(ROOT, "*", "*-RTR-0?.cfg")):
        h = os.path.basename(f)[:-4]
        for peer, src in re.findall(r"^ip access-list extended VPN-(\S+)\n permit ip (\S+)", open(f, encoding="utf8").read(), re.M):
            if h.startswith("HQ-") or peer in ("HQ", "H2"):
                if (src == "any") != h.startswith("HQ-"):
                    bad.append(f"{h}: the first rule of VPN-{peer} must cover HQ and Internet traffic together, or Internet access can fail after a failover")
    for net, e in ends.items():
        if len(e) != 2:
            bad.append(f"{net}: expected two ends, found {[x[0] for x in e]}")
            continue
        a, b = e
        if a[2] == b[2]:
            bad.append(f"{net}: same address on {a[0]} and {b[0]}")
        if a[3:] != b[3:]:
            bad.append(f"{net}: OSPF key, cost, timer or encryption differs between {a[0]} and {b[0]}")
        if net.startswith("172.31.") and (not a[6] or psk.get((a[0], b[2])) is None or psk.get((a[0], b[2])) != psk.get((b[0], a[2]))):
            bad.append(f"{net}: IPsec missing or pre-shared keys differ between {a[0]} and {b[0]}")
    if len(set(psk.values())) != len(psk) // 2:
        bad.append("a pre-shared key is reused on more than one link")
    return bad, len([n for n in ends if n.startswith("172.31.")])


def hardening():
    """Check the management and access-port settings every device must have."""
    bad, macs, hsrp, servers = [], {"RTR": set(), "CORE": set()}, {}, {}
    for f in glob.glob(os.path.join(ROOT, "*", "*.cfg")):
        h = os.path.basename(f)[:-4]
        t = open(f, encoding="utf8").read()
        if m := re.match(r"HQ-(RTR|CORE)-", h):
            macs[m[1]].add((re.search(r"^ mac-address (\S+)", t, re.M) or [None, h])[1])
        if h.startswith("HQ-CORE"):
            hsrp[h] = re.findall(r"^interface (Vlan\d+)\n(?: .*\n)*? standby \d+ ip (\S+)", t, re.M)
            pools = re.findall(r"^ip dhcp excluded-address (\S+) (\S+)", t, re.M)
            servers[h] = (re.search(r"^interface Vlan50\n(?: .*\n)*? ip address (\S+ \S+)", t, re.M) or [None, ""])[1]
            if not re.search(r"^ network 10\.10\.50\.9 0\.0\.0\.0 area 0", t, re.M):
                bad.append(f"{h}: does not tell the other core switch about its servers")
            hsrp[h, "dhcp"] = [(val(a), val(b)) for a, b in pools]
        need = lambda rx, what: None if re.search(rx, t, re.M) else bad.append(f"{h}: {what}")
        if h.startswith("ISP"):
            continue   # the simulated Internet provider is outside our control
        if t.startswith("ASA") or "ASA Version" in t:
            need(r"^ssh 10\.10\.60\.0 255\.255\.255\.240 ", "SSH is not limited to the SOC")
            need(r"^ntp authenticate", "NTP is not authenticated")
            if any(not l.startswith("ssh 10.10.60.0 255.255.255.240 ") for l in re.findall(r"^ssh \d.*", t, re.M)) or re.search(r"^telnet \d", t, re.M):
                bad.append(f"{h}: management is open to more than the SOC")
            continue
        need(r"^enable secret", "no enable secret")
        for vty in re.findall(r"^line vty .*\n((?: .*\n)+)", t, re.M):
            if "transport input none" not in vty and ("transport input ssh" not in vty or "access-class 10 in" not in vty):
                bad.append(f"{h}: remote login is not limited to SSH from the SOC")
        if "DMZ" not in h:
            need(r"^logging 10\.10\.50\.13", "logs are not sent to the central server")
            need(r"^ntp authenticate", "NTP is not authenticated")
            need(r"^aaa authentication login default group tacacs\+ local", "logins do not use TACACS+")
        if "RTR" in h or "CORE" in h:
            need(r"^login block-for", "no login lockout")
            need(r"^login on-failure log", "failed logins are not logged")
        for name, body in re.findall(r"^interface ((?:Fast|Gigabit)\S+)\n((?: .*\n)+)", t, re.M):
            if re.search(r"^ description TO \S*-FW-", body, re.M):
                continue   # uplink to a firewall, not a user port
            user = "switchport mode access" in body and " shutdown\n" not in body.replace("violation shutdown\n", "")
            if user and not ("switchport port-security\n" in body and "bpduguard enable" in body):
                bad.append(f"{h}: {name} is a live access port without port security or BPDU guard")
            if h == "HQ-ACC-01" and user and "vlan 70\n" not in body and "authentication port-control auto" not in body:
                bad.append(f"{h}: {name} does not ask for an 802.1X login")
    for k, m in macs.items():
        if len(m) != 1:
            bad.append(f"HQ-{k}-01 and HQ-{k}-02 must share one MAC address, or HQ-FW-01 loses them after a failover")
    for (s, v), (_, n) in VLANS.items():
        if s != "HQ" or v == 50:   # each core switch has its own set of servers, so VLAN 50 is not shared
            continue
        for h in ("HQ-CORE-01", "HQ-CORE-02"):
            if (f"Vlan{v}", str(n.network_address + 1)) not in hsrp[h]:
                bad.append(f"{h}: VLAN {v} does not share its gateway address with the other core switch")
        if v != 99:
            free = [{a for a in map(val, n.hosts()) if not any(x <= a <= y for x, y in hsrp[h, "dhcp"])} for h in ("HQ-CORE-01", "HQ-CORE-02")]
            if free[0] & free[1] or not all(free):
                bad.append(f"HQ VLAN {v}: the two core switches could hand out the same address")
    if servers != {"HQ-CORE-01": "10.10.50.9 255.255.255.248", "HQ-CORE-02": "10.10.50.9 255.255.255.240"}:
        bad.append("HQ-CORE-01 must announce the main servers with a longer mask than HQ-CORE-02 uses for the standby set")
    return bad


def hit(dev, iface, p):
    """True if packet p may enter the interface. No ACL means permitted."""
    name = BIND.get((dev, iface))
    if not name:
        return True
    proto, s, sp, d, dp, kind = p
    for act, pr, (sa, sm), so, (da, dm), do, extra in ACL[dev, name]:
        if pr != "ip" and pr != proto:
            continue
        if val(s) & sm != sa or val(d) & dm != da:
            continue
        ok = lambda o, x: o is None or (x == o[1] if o[0] == "eq" else x > o[1])
        if not ok(so, sp) or not ok(do, dp):
            continue
        if extra == "established" and kind != "reply":
            continue
        if extra in ("echo", "echo-reply") and (proto != "icmp" or extra != ("echo-reply" if kind == "reply" else "echo")):
            continue
        return act
    return False


def site(a):
    o = a.split(".")
    if o[0] == "10":
        for (s, v), (_, n) in VLANS.items():
            if ip.ip_address(a) in n:
                return s, v
    return ("DMZ", 0) if a.startswith("172.16.") else ("WAN", 0) if a.startswith("172.31.") else ("INET", 0)


def oneway(p, stateful):
    (ss, sv), (ds, dv) = site(p[1]), site(p[3])
    if ss in ("INET", "DMZ"):
        if not stateful and not hit(FW, "outside" if ss == "INET" else "dmz", p):
            return False
    else:
        if not hit(CORE if ss == "HQ" else f"{ss}-CORE-01", f"Vlan{sv}", p):
            return False
        if ss == ds:
            return True
        if ss != "HQ" and ds in ("HQ", "DMZ", "INET") and not stateful and not hit(FW, WAN, p):
            return False
    if ds in ("INET", "DMZ", "WAN", "HQ"):
        return True
    return stateful or hit(f"{ds}-FW-01", "outside", p)


def flow(src, dst, proto, dport=0):
    """Session allowed: first packet passes, and so does the reply."""
    out = (proto, src, 40000 if dport else 0, dst, dport, "first")
    back = (proto, dst, dport, src, out[2], "reply")
    if not oneway(out, False):
        return False
    if site(dst)[0] == "DMZ" and site(src)[0] != "HQ":
        # Packet Tracer keeps no state for sessions entering an interface that has an ACL
        return hit("HQ-FW-01", "dmz", back)
    return site(dst)[0] in ("INET", "DMZ", "WAN") or oneway(back, True)


TESTS = [("icmp", 0), ("tcp", 22), ("tcp", 80), ("tcp", 445), ("udp", 5000)]
host = lambda n: str(n.network_address + 9)
SERVERS = {"dns": "10.10.50.10", "mail": "10.10.50.11", "files": "10.10.50.12", "aaa": "10.10.50.13"}


def reach(src, dst):
    return [f"{p}{'/' + str(d) if d else ''}" for p, d in TESTS if flow(src, dst, p, d)]


def check():
    bad = []

    def expect(ok, msg):
        if not ok:
            bad.append(msg)

    H = {k: host(n) for k, (_, n) in VLANS.items()}
    role = lambda k: VLANS[k][0]
    OPS = {"OPERATIONS", "FLIGHT-OPS"}
    MISSION = {k for k in VLANS if k[0] != "HQ" and 30 <= k[1] < 40}
    sup = [((("VEC", 31)), ("FAB", 30)), (("VEC", 31), ("RAB", 30)), (("VEC", 32), ("FAB", 30)),
           (("VEC", 32), ("RAB", 30)), (("VEC", 33), ("SAB", 30)), (("VEC", 34), ("SAB", 30))]
    sup = set(sup) | {(b, a) for a, b in sup} | {(("HQ", 40), ("ATB", 30)), (("ATB", 30), ("HQ", 40))}

    def allowed(a, b):
        ra, rb = role(a), role(b)
        if ra == "SOC":
            return rb != "WELFARE-WIFI"   # guest devices are fully isolated
        if ra == "COMMAND":
            return rb == "COMMAND" or rb in OPS
        if ra in OPS:
            return rb in OPS or b == ("SAB", 30)
        if a in MISSION:
            return (a, b) in sup or (rb in OPS and a[0] != "VEC")
        return (a, b) in sup

    for a in VLANS:
        for b in VLANS:
            if a == b or b[1] == 50:
                continue
            r = reach(H[a], H[b])
            if "--matrix" in sys.argv and r:
                print(f"{a[0]}/{role(a):15} -> {b[0]}/{role(b):15} {' '.join(r)}")
            expect(bool(r) == allowed(a, b), f"{a[0]}/{role(a)} -> {b[0]}/{role(b)}: expected {'allow' if allowed(a, b) else 'deny'}, got {r or 'deny'}")
        ra = role(a)
        user = ra not in ("WELFARE-WIFI", "SERVERS", "MGMT", "SOC")
        for name, d, p, prt, want in (
                ("DNS", "dns", "udp", 53, user), ("intranet", "dns", "tcp", 80, user), ("FTP", "files", "tcp", 21, user),
                ("mail", "mail", "tcp", 25, user and ra != "WEAPONS-MFG"), ("TACACS+", "aaa", "tcp", 49, ra == "MGMT"),
                ("server SSH", "dns", "tcp", 22, False), ("AAA web", "aaa", "tcp", 80, False)):
            if ra in ("SERVERS", "SOC"):
                continue
            got = flow(H[a], SERVERS[d], p, prt)
            expect(got == want, f"{a[0]}/{ra} -> {name}: expected {'allow' if want else 'deny'}, got {'allow' if got else 'deny'}")
        inet = ra in OPS | {"COMMAND", "LOGISTICS", "WELFARE-WIFI", "SOC"}
        got = bool(reach(H[a], "198.51.100.10"))
        expect(got == inet, f"{a[0]}/{ra} -> Internet: expected {inet}, got {got}")
        if ra != "SOC":
            expect(not flow(H[a], "172.16.10.10", "tcp", 22), f"{a[0]}/{ra} -> DMZ server SSH: should be denied")
            web = inet and ra != "WELFARE-WIFI" and a[0] == "HQ"
            if FW == "HQ-FW-01":   # the public server hangs off the main firewall only
                expect(flow(H[a], "172.16.10.10", "tcp", 80) == web, f"{a[0]}/{ra} -> DMZ web: expected {web}")
            expect(not reach(H[a], "172.31.0.1"), f"{a[0]}/{ra} -> WAN router links: should be denied")
        if ra not in ("SOC", "COMMAND", "WELFARE-WIFI") and not inet:
            leak = [k for k in ("icmp", "tcp") if oneway((k, H[a], 80 if k == "tcp" else 0, "198.51.100.10", 4000, "reply"), False)]
            expect(not leak, f"{a[0]}/{ra} -> Internet with forged reply packets: {leak}")
    for dst in ("10.20.254.6", "10.20.99.2", "172.31.0.2", "10.10.254.6", "10.10.254.14", "10.10.254.22"):   # devices to AAA, as the HQ firewall sees them
        for proto, port in (("tcp", 49), ("udp", 123), ("udp", 514)):
            expect(hit(FW, WAN, (proto, dst, 40000, SERVERS["aaa"], port, "first")), f"{dst} -> AAA {port}: should be allowed")
            if proto == "tcp" or port == 123:
                expect(hit(CORE, "Vlan50", (proto, SERVERS["aaa"], port, dst, 40000, "reply")), f"AAA {port} reply -> {dst}: should be allowed")
    expect(not hit(FW, WAN, ("tcp", "10.20.20.9", 40000, SERVERS["aaa"], 49, "first")), "User PC -> TACACS+: HQ firewall should deny")
    for k, h in H.items():
        expect(not reach("198.51.100.66", h), f"Internet -> {k}: should be denied")
        if FW == "HQ-FW-01":
            expect(not reach("172.16.10.10", h), f"DMZ -> {k}: should be denied")
        if role(k) != "WELFARE-WIFI" and VLANS[k][1].prefixlen < 28:   # .20 is never handed out by DHCP
            fake = str(VLANS[k][1].network_address + 20)
            expect(not any(reach(fake, H[b]) for b in VLANS if b != k) and not reach(fake, "198.51.100.10"), f"{k}: an address outside the DHCP range should be refused")
    if FW == "HQ-FW-01":
        expect(flow("198.51.100.66", "172.16.10.10", "tcp", 80), "Internet -> public web: should be allowed")
    expect(not flow("198.51.100.66", "172.16.10.10", "tcp", 22), "Internet -> DMZ SSH: should be denied")
    return bad


def main():
    global FW, WAN, CORE
    bad, links = consistency()
    bad += hardening()
    for FW, WAN, CORE in PATHS:
        bad += [f"via {CORE} {FW} {WAN}: {b}" for b in check()]
    print(f"{len(VLANS)} VLANs on all {len(PATHS)} HQ paths and {links} encrypted links checked: {len(bad)} problem(s)")
    for b in bad:
        print("  " + b)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
