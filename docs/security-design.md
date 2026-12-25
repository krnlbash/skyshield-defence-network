# Security design

## Layers

| Layer | Control |
|---|---|
| Internet edge | ASA 5506-X, default deny. Only HTTP and HTTPS to the DMZ web server are allowed in. Every site leaves through HQ. |
| DMZ | Public server on its own interface. It cannot open connections to any `10.0.0.0/8` network. |
| Site edge | Every site has its own ASA 5506-X between its WAN router and its LAN. |
| WAN | IPsec on every link: AES-256, SHA HMAC, DH group 5, PFS, a different pre-shared key per link. WAN ACLs accept only ESP, IKE and OSPF from the known peer. |
| Routing | OSPF with MD5 authentication, a different key per link, passive by default. |
| Segmentation | One VLAN per role, filtered inbound at the core switch. |
| Port login | 802.1X on the five HQ user ports. A PC gets no network until its login is accepted by a separate RADIUS server. |
| Access ports | Port security, DHCP snooping, BPDU guard, storm control. The core switch refuses addresses that DHCP does not hand out. Dynamic ARP inspection is configured, but Packet Tracer does not enforce it. Unused ports are shut down in VLAN 999. |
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

## If an HQ router, firewall or switch fails

Normally everything uses `HQ-RTR-01`, `HQ-FW-01` and `HQ-CORE-01`. The standby devices take over, and hand back, without any action.

| Failure | What happens |
|---|---|
| `HQ-RTR-01` | `HQ-RTR-02` always advertises HQ, but with a worse OSPF metric (100). Once `HQ-RTR-01` is gone, sites use it. |
| `HQ-CORE-01` | `HQ-CORE-02` takes over the shared gateway address of every VLAN (HSRP), so PCs change nothing. It also hands out addresses from its own half of each range. It sends Internet traffic through `HQ-FW-02`, and traffic to other sites through `HQ-FW-01`. The standby servers, which are connected to it, are used. |
| `HQ-SRV-SW-01` | The main servers disappear from `HQ-CORE-01`, so it follows the route that `HQ-CORE-02` announces for the standby servers. They have the same addresses, so nobody changes anything. |
| `HQ-FW-01` | Both core switches and `HQ-RTR-02` hold a backup route to the failed firewall's address that leads to `HQ-FW-02`. Every route that pointed at the old firewall follows it. `HQ-RTR-01` passes its traffic to `HQ-RTR-02`. |

HQ traffic can take six paths: either core switch, combined with either router through `HQ-FW-01`, or with `HQ-FW-02`. Each firewall port and both core switches apply the same rules, and the checker tests all six.

`HQ-FW-02` does not share live sessions with `HQ-FW-01`, so open connections must be started again. The standby servers are separate copies: mail, files and logs saved on them during an outage are not copied back. The public website is attached to `HQ-FW-01` only and goes offline with it.

If a base stays cut off after a router returns, its router is holding an old encryption key. On that base's router, enter `interface Serial0/0/0`, `no crypto map`, then `crypto map CM-HQ`. This was needed once, after several outages in a row.

## Packet Tracer workarounds

These rules exist because the simulated ASA behaves differently from real hardware:

1. **Proxy ARP is left on for the links facing each firewall.** The simulated ASA sends ARP for the final destination rather than the next hop on static routes. Proxy ARP is off on every user VLAN.
2. **HQ-FW-01 allows replies to its NAT address** (ping replies, source ports 80, 443 and 53). The simulator does not track sessions that arrive through an interface with its own ACL. Remove these on real hardware.
3. **The web rules list both the public and private address.** The simulator checks the public one; a real ASA 8.3 or later checks the private one.
4. **DMZ-IN allows replies from ports 80 and 443** for the same reason as 2. Replies to internal networks stay blocked, which is why only HQ users can open the public site from inside: allowing other sites would let a compromised web server start connections inward.
5. **HQ-RTR-02 translates Internet traffic before the firewall.** The simulated ASA uses only the first NAT rule for a subnet and ignores `(any,outside)`, so it cannot translate a site from two interfaces. Isolated units are left out, so the firewall still sees and blocks their real addresses. On real hardware, use one `(any,outside)` rule instead.
6. **Firewall interface names must not be prefixes of each other.** With `wan` and `wan2`, every `wan` command was applied to `wan2`, which left a port with no access list. They are named `wan1` and `wan2`, and the checker tests for this.
7. **Both HQ routers use the same MAC address towards HQ-FW-01.** The simulated ASA remembers which MAC address each remote PC was behind and has no command to clear that. Without a shared address, it kept sending replies to `HQ-RTR-02` after `HQ-RTR-01` returned, and traffic stayed dead. The two core switches share one for the same reason.
8. **Backup routes point at the next hop, not at a port.** Packet Tracer refuses a route with both a port and a distance, and a route with only a port makes it ask the firewall for addresses the firewall will not answer for.
9. **HQ and Internet traffic share one IPsec agreement.** Each link has two encryption rules. The first rule used to match only HQ traffic, so Internet traffic needed a second agreement on the same link. After a failover that one sometimes never completed, and the bases lost the Internet while HQ still answered. The end farther from HQ now lists its outbound rule first, which covers both.
10. **Standby servers instead of a second network card.** Real servers are often connected to two switches. A simulated server keeps using its first card even when that cable is dead, so a complete second set of servers is used instead.
11. **The two server sets use different network addresses, `10.10.50.8/29` and `10.10.50.0/28`.** Packet Tracer ignores a learned route that starts at the same address as its own network. With `/28` and `/27`, `HQ-CORE-02` used the standby servers all the time, and its failed logins never reached the main log.
12. **Replies from the standby servers can return through a different port of HQ-FW-01** than the request used. The simulated ASA accepts that. A real one needs both ports in one traffic zone.

## Known limits

- **ARP inspection does nothing in Packet Tracer 9.0.1**, here and in Cisco's own sample file, on both the 2960 and the 3560. The core switch refuses hand-set addresses outside the DHCP range, but a PC could still take an unused address inside it, or disturb PCs in its own VLAN. The setting is kept for real switches.
- **Firewalls send no logs.** The simulated ASA has no logging command. On real hardware, use `logging host`, because firewall logs are the most useful ones.
- **Access switches have no login lockout.** The simulated 2960 does not support it. They still accept SSH from the SOC only.
- **802.1X runs at HQ only.** At a base, a login would depend on the link to HQ, so PCs could be locked out whenever that link is down. Real sites keep a local RADIUS server.
- Packet Tracer supports at most DH group 5, and SHA-1 here. Both are dated: use IKEv2, SHA-256 and group 14 or higher on real equipment.
- Core switch ACLs are stateless. They accept TCP packets marked as replies, but only to internal networks, so isolated units cannot use them to leak data to the Internet.
- There is no intrusion detection or prevention. Packet Tracer routers have a basic IPS, which was not added.
- The firewalls use local accounts, not TACACS+.
- Every router and switch shares one enable password and one break-glass account.
- OSPF uses MD5, and OSPF packets themselves travel outside IPsec. They are authenticated, not encrypted.
- `HQ-ACC-01` is the single switch left at HQ: every HQ PC is connected to it. Each base also has one firewall, router and core switch, so a failure there takes that base down.
- **An HQ PC sometimes gets no address when the file is opened.** If its first 802.1X login is lost while the network starts, the switch waits a minute before the next one, and the PC may stop asking for an address first. Run `ipconfig /renew` on it. The simulated switch has no setting for this wait.
- Only the failure of a whole HQ device was tested, not of single cables inside HQ.
- A base reaches the Internet through HQ, so it loses Internet if HQ is down.
- FTP, HTTP and POP3 are clear text inside the LAN. They are encrypted between sites.
