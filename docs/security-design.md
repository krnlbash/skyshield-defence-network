# Security design

## Layers

| Layer | Control |
|---|---|
| Internet edge | ASA 5506-X, default deny. Only HTTP and HTTPS to the DMZ web server are allowed in. Every site uses this one Internet exit. |
| DMZ | Public server on its own interface. It cannot open connections to any `10.0.0.0/8` network. |
| Site edge | Every site has its own ASA 5506-X between its WAN router and its LAN. |
| WAN | IPsec on every link: AES-256, SHA HMAC, DH group 5, PFS, a different pre-shared key per link. WAN ACLs accept only ESP, IKE and OSPF from the known peer. |
| Routing | OSPF with MD5 authentication, a different key per link, passive by default. |
| Segmentation | One VLAN per role, filtered inbound at the core switch. |
| Access ports | Port security, DHCP snooping, BPDU guard, storm control. Dynamic ARP inspection is configured, but Packet Tracer does not enforce it. Unused ports are shut down in VLAN 999. |
| Trunks | No DTP, explicit VLAN lists, unused native VLAN 999, root guard. |
| Management | SSH only, and only from the SOC subnet. 2048-bit SSH keys. TACACS+ with a local break-glass account. Firewalls have their own credentials. Two wrong passwords end a session, and three within a minute lock logins for two minutes on routers and core switches. |
| Monitoring | Routers and switches send logs to a central server. Routers and core switches report every login, failed login and lockout. Authenticated NTP keeps clocks in step. |
| Wi-Fi | WPA2-PSK with AES, a different key per site, Internet only. |

## Who can reach what

| From | Allowed | Blocked |
|---|---|---|
| Command | HQ services, command and operations at all sites, Internet | Everything else internal, including WAN router links |
| Operations / Flight Ops | HQ services, operations at all sites, Sentinel radar, Internet | Command, intelligence, guests |
| Intelligence | HQ services only | Internet and every other network |
| Hangar (Falcon, Raptor) | HQ services, flight ops, Vulcan aircraft and UAV workshops | Internet |
| Radar (Sentinel) | HQ services, flight ops, Vulcan radar and air defence workshops | Internet |
| Cargo (Atlas) | HQ services, flight ops, HQ logistics | Internet |
| Vulcan aircraft, UAV, radar, air defence | HQ services and the unit each one supports | Internet, and each other |
| Vulcan weapons manufacturing | DNS, intranet, file vault | Everything else, including mail |
| Welfare Wi-Fi | Internet | All internal networks |
| Servers | Replies only | Starting any connection |
| HQ command, operations, logistics | The public web site in the DMZ, ports 80 and 443 only | Every other DMZ port |
| Other sites | - | The DMZ |
| SOC | Everything, for administration | Guest devices do not answer it |

`python tools/verify_policy.py` checks this matrix, the link keys and the hardening of every device against the configuration files. GitHub runs it on every push.

## If an HQ WAN router fails

`HQ-RTR-01` carries all WAN traffic. `HQ-RTR-02` has its own links to Sentinel and Raptor and its own firewall port, `wan2`. Its routes to HQ and the Internet use distance 200, so it stays silent while it can hear `HQ-RTR-01`. When `HQ-RTR-01` disappears, `HQ-RTR-02` starts advertising HQ and the firewall switches to its own backup routes. Bases without a direct link to it go through Sentinel or Raptor.

Both firewall ports have the same access list.

## Packet Tracer workarounds

These rules exist because the simulated ASA behaves differently from real hardware:

1. **Proxy ARP is left on for the links facing each firewall.** The simulated ASA sends ARP for the final destination rather than the next hop on static routes. Proxy ARP is off on every user VLAN.
2. **HQ-FW-01 allows replies to its NAT address** (ping replies, source ports 80, 443 and 53). The simulator does not track sessions that arrive through an interface with its own ACL. Remove these on real hardware.
3. **The web rules list both the public and private address.** The simulator checks the public one; a real ASA 8.3 or later checks the private one.
4. **DMZ-IN allows replies from ports 80 and 443** for the same reason as 2. Replies to internal networks stay blocked, which is why only HQ users can open the public site from inside: allowing other sites would let a compromised web server start connections inward.
5. **HQ-RTR-02 translates Internet traffic before the firewall.** The simulated ASA uses only the first NAT rule for a subnet and ignores `(any,outside)`, so it cannot translate a site from two interfaces. Isolated units are left out, so the firewall still sees and blocks their real addresses. On real hardware, use one `(any,outside)` rule instead.
6. **Firewall interface names must not be prefixes of each other.** With `wan` and `wan2`, every `wan` command was applied to `wan2`, which left a port with no access list. They are named `wan1` and `wan2`, and the checker tests for this.

## Known limits

- **Traffic does not recover by itself when a failed router or link comes back.** Packet Tracer's IPsec does not rebuild the tunnel, and has no dead peer detection. Shorter key lifetimes, resetting the port and rebooting both routers did not help. Close the file without saving and open it again. On real hardware, enable `crypto isakmp keepalive`.
- **ARP inspection does nothing in Packet Tracer 9.0.1.** A PC with a hand-set address still reached its gateway, here and in Cisco's own sample file. The setting is kept for real switches.
- **Firewalls send no logs.** The simulated ASA has no logging command. On real hardware, use `logging host`, because firewall logs are the most useful ones.
- **Access switches have no login lockout.** The simulated 2960 does not support it. They still accept SSH from the SOC only.
- Packet Tracer supports at most DH group 5, and SHA-1 here. Both are dated: use IKEv2, SHA-256 and group 14 or higher on real equipment.
- Core switch ACLs are stateless. They accept TCP packets marked as replies, but only to internal networks, so isolated units cannot use them to leak data to the Internet.
- There is no intrusion detection or prevention.
- The firewalls use local accounts, not TACACS+.
- Every router and switch shares one enable password and one break-glass account.
- OSPF uses MD5, and OSPF packets themselves travel outside IPsec. They are authenticated, not encrypted.
- Each site has a single firewall, router and core switch, so a failure there takes that site down. Redundancy covers the WAN links and the HQ WAN router only. HQ-FW-01 and HQ-CORE-01 are the most important single points left: Packet Tracer does not support firewall failover pairs.
- A base reaches the Internet through HQ, so it loses Internet if HQ is down.
- FTP, HTTP and POP3 are clear text inside the LAN. They are encrypted between sites.
