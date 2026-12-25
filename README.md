![SKYSHIELD: fighter jets over a radar display](docs/images/banner.png)

# SKYSHIELD Defence Network

[![Check network policy](https://github.com/krnlbash/skyshield-defence-network/actions/workflows/check.yml/badge.svg)](https://github.com/krnlbash/skyshield-defence-network/actions/workflows/check.yml)

A network for a made-up air force, built in Cisco Packet Tracer 9.0.1. It has a headquarters and five sites joined by an encrypted WAN, with a firewall at each one.

It's a simulation, not a real deployment, and every name and site in it is fictional. All 39 live tests pass. Three of them failed at first, and how they were fixed is written up in the [project report](docs/SKYSHIELD-Project-Report.pdf). What Packet Tracer still can't do is listed in the [security design](docs/security-design.md#known-limits).

![Topology](docs/images/topology.png)

## Sites

| Code | Site | Role |
|---|---|---|
| HQ | Citadel Air Headquarters | Command, intelligence, servers, security operations centre |
| FAB | Falcon Air Base | Fighter operations, 1st wing |
| SAB | Sentinel Air Base | Radar and air defence |
| ATB | Atlas Air Base | Air mobility and logistics |
| RAB | Raptor Air Base | Fighter operations, 2nd wing |
| VEC | Vulcan Aerospace Engineering Complex | Aircraft, UAV, radar, air defence and weapons manufacture, repair and rebuild |

## What's in it

- Seven Cisco ASA 5506-X firewalls, one at each site plus a standby at HQ, and a separate DMZ
- IPsec AES-256 on all 11 WAN links, with automatic rerouting over OSPF
- A standby router, firewall, core switch and set of servers at HQ, which take over and hand back by themselves
- A VLAN per role, with default-deny rules for sensitive units
- SSH from the security operations centre only, with TACACS+, syslog and authenticated NTP
- Login lockout on routers and core switches, with failed logins sent to the central log
- 802.1X at HQ, so a PC has to log in before its port works
- Port security, DHCP snooping and BPDU guard on user ports, tested with rogue devices
- A simulated Internet and an attacker PC to test it with

## Open it

Open `SKYSHIELD-Defence-Network.pkt` in Packet Tracer 9.0.1 or later. Press fast forward a few times, then follow the [demo guide](docs/demo-guide.md). The first few pings or DNS lookups to any new destination time out; this is normal. If an HQ PC shows a `169.254` address, run `ipconfig /renew` on it.

## Documents

| Document | What it is |
|---|---|
| [Presentation](docs/SKYSHIELD-Presentation.pdf) ([PowerPoint](docs/SKYSHIELD-Presentation.pptx)) | 16 slides with speaker notes |
| [Project report](docs/SKYSHIELD-Project-Report.pdf) | Design, testing, problems and limits |
| [Study guide](docs/SKYSHIELD-Study-Guide.pdf) | Each concept explained, with labs, questions and answers |

## Contents

| Path | What it is |
|---|---|
| `SKYSHIELD-Defence-Network.pkt` | The Packet Tracer project |
| `configs/` | Configuration of each router, switch and firewall, by site |
| `tools/verify_policy.py` | Checks the access policy, link keys, VLANs and device hardening in the configs (Python 3.8+) |
| `tools/test_verify_policy.py` | Plants faults in a copy of the configs and confirms the checker finds them |
| [docs/addressing-plan.md](docs/addressing-plan.md) | VLANs, subnets, servers, WAN links |
| [docs/security-design.md](docs/security-design.md) | Controls, access matrix, workarounds and limits |
| [docs/test-results.md](docs/test-results.md) | What was tested, and what was not |
| [docs/demo-guide.md](docs/demo-guide.md) | Step-by-step demonstration |
| [docs/lab-credentials.md](docs/lab-credentials.md) | Logins for the simulation |

## Author

**Muhammad Abdullah Maaz** ([@krnlbash](https://github.com/krnlbash))
