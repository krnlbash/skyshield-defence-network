# Test results

Run in Cisco Packet Tracer 9.0.1 on 19 and 20 December 2026.

| Build | What it is |
|---|---|
| Final | This repository's `.pkt` |
| Unlocked | The same design with console and enable passwords removed |
| Attack lab | An earlier revision with rogue devices added at Falcon. Switch port settings are the same as Final. |
| Earlier | A revision from before the second HQ router or its NAT. The rules being tested have not changed since. |

## Rule check

`python tools/verify_policy.py` result: **0 problems**. It follows a packet and its reply through the ACLs for every pair of the 36 VLANs, plus the Internet, DMZ and WAN links, on both HQ paths. It also checks that keys, subnets and timers match on all 11 encrypted links, and that every ACL and VLAN in use exists. It does not model routing, NAT or encryption.

## Live tests

| # | Test | Expected | Result | Build |
|---|---|---|---|---|
| 1 | Commands accepted on 29 routers, switches and firewalls | Accepted | Pass | Final |
| 2 | Attacker opens the public website | Allowed | Pass | Final |
| 3 | HQ-RTR-01 dead: Falcon to HQ and to the Internet | Moves to HQ-RTR-02 | Pass | Unlocked |
| 4 | Falcon to HQ and Internet with both routers up | Works | Pass | Unlocked |
| 5 | **HQ-RTR-01 returns: traffic recovers** | Recovers | **Fail** | Unlocked |
| 6 | Swapped PC on a locked port | Port shut | Pass | Attack lab |
| 7 | Rogue switch plugged in | Port shut | Pass | Attack lab |
| 8 | Fake DHCP server on the same VLAN | Ignored | Pass | Attack lab |
| 9 | **PC with a hand-set address** | Blocked | **Fail** | Attack lab |
| 10 | Attacker tries SSH to the HQ firewall, and pings a server | Blocked | Pass | Earlier |
| 11 | SSH from the SOC to HQ-RTR-02 and Vulcan's core and firewall | Password prompt | Pass | Earlier |
| 12 | Wrong password over SSH | Rejected | Pass | Earlier |
| 13 | Raptor flight ops: DNS and Internet | Works | Pass | Earlier |
| 14 | Weapons manufacturing to Falcon's hangar and to the Internet | Blocked | Pass | Earlier |
| 15 | Weapons manufacturing: DNS, and connecting to the FTP server | Works | Pass | Earlier |
| 16 | Guest Wi-Fi to the Internet / to an HQ server | Allowed / blocked | Pass | Earlier |
| 17 | Mail from Raptor to the SOC | Delivered | Pass | Earlier |
| 18 | Authenticated NTP on Vulcan's router and core switch | Synchronised | Pass | Earlier |
| 19 | Vulcan's HQ link shut: Vulcan to the Internet and Falcon | Reroutes | Pass | Earlier |

Tests 5 and 9 fail because of Packet Tracer, not the configuration. See the known limits in [security-design.md](security-design.md).

## Not tested

- A successful SSH, TACACS+ or FTP login. Only the prompts and a rejected login were seen.
- Pasting the `.cfg` files onto blank devices.
- Failure of a firewall or core switch.

## First tries time out

The simulated firewall drops the first packet to each new destination while it learns the address. Across two or three firewalls, the first several pings, or a whole DNS lookup, can fail. Try again before deciding something is broken.

## Evidence

| | |
|---|---|
| ![HQ router failover](images/failover-hq-router.png) | ![Rogue devices blocked](images/rogue-devices-blocked.png) |
| ![Port status after the attacks](images/rogue-port-status.png) | ![Fake DHCP server ignored](images/rogue-dhcp-ignored.png) |
| ![Attacker blocked](images/attacker-blocked.png) | ![Weapons manufacturing isolated](images/weapons-isolated.png) |
| ![Guest Wi-Fi isolated](images/guest-wifi-isolated.png) | ![Link failover](images/failover-vulcan.png) |
| ![IPsec and OSPF](images/ipsec-and-ospf.png) | ![Mail delivered](images/mail-delivered.png) |
