# Test results

Run in Cisco Packet Tracer 9.0.1 on 19 and 20 December 2026. **22 of 24 passed.**

| Build | What it is |
|---|---|
| Current | This repository's `.pkt` |
| Previous | The same, before login lockout was added to the six core switches. Nothing else differs. |
| Unlocked | The current design with console and enable passwords removed |
| Attack lab | An earlier revision with rogue devices added at Falcon. Switch port settings are the same as Current. |
| Earlier | A revision without the second HQ router |

## Rule check

`python tools/verify_policy.py` result: **0 problems**. It follows a packet and its reply through the ACLs for every pair of the 36 VLANs, plus the Internet, DMZ and WAN links, on both HQ paths. It also checks keys and timers on all 11 encrypted links, and the hardening of every device. It does not model routing, NAT or encryption.

`python tools/test_verify_policy.py` plants nine faults, one at a time, and confirms each is reported. Both run on GitHub after every push.

## Live tests

| # | Test | Expected | Result | Build |
|---|---|---|---|---|
| 1 | Commands accepted on 29 routers, switches and firewalls | Accepted | Pass | Current |
| 2 | Falcon flight ops opens the HQ intranet and an Internet page | Allowed | Pass | Current |
| 3 | Falcon flight ops: DNS, and ping to Raptor flight ops | Works | Pass | Previous |
| 4 | Falcon flight ops to Raptor command | Blocked | Pass | Previous |
| 5 | Weapons manufacturing to Raptor's hangar, the aircraft workshop and the Internet | Blocked | Pass | Previous |
| 6 | Weapons manufacturing connects to the file server | Allowed | Pass | Previous |
| 7 | Guest Wi-Fi opens an Internet page / the HQ intranet | Allowed / blocked | Pass | Previous |
| 8 | Attacker opens the public website | Allowed | Pass | Previous |
| 9 | Attacker tries ping and FTP to that server, and SSH to the HQ firewall | Blocked | Pass | Previous |
| 10 | SSH from the SOC to HQ-RTR-02, Falcon's core switch and Raptor's firewall | Password prompt | Pass | Previous |
| 11 | SSH from an ordinary PC to Falcon's core switch | Blocked | Pass | Previous |
| 12 | Mail from Falcon to the SOC | Delivered | Pass | Previous |
| 13 | Authenticated NTP on Falcon's router and Raptor's core switch | Synchronised | Pass | Unlocked |
| 14 | Three wrong logins on Falcon's core switch | Further logins refused | Pass | Unlocked |
| 15 | Those failures and the lockout appear in the central log | Logged | Pass | Unlocked |
| 16 | HQ-RTR-01 dead: Falcon to HQ and the Internet | Moves to HQ-RTR-02 | Pass | Unlocked, previous revision |
| 17 | **HQ-RTR-01 returns: traffic recovers** | Recovers | **Fail** | Unlocked, previous revision |
| 18 | Wrong OSPF key on Falcon's HQ link | Neighbour dropped, traffic reroutes through Sentinel | Pass | Unlocked, previous revision |
| 19 | Guest rule removed from Raptor's core switch: guest to HQ | Still blocked | Pass | Unlocked |
| 20 | Swapped PC on a locked port | Port shut | Pass | Attack lab |
| 21 | Rogue switch plugged in | Port shut | Pass | Attack lab |
| 22 | Fake DHCP server on the same VLAN | Ignored | Pass | Attack lab |
| 23 | **PC with a hand-set address** | Blocked | **Fail** | Attack lab |
| 24 | Vulcan's HQ link shut: Vulcan to the Internet and Falcon | Reroutes | Pass | Earlier |

Tests 17 and 23 fail because of Packet Tracer, not the configuration. See the known limits in [security-design.md](security-design.md).

Blocked tests use a target that does answer someone who is allowed. The HQ servers ignore ping from all user PCs, so a failed ping to them proves nothing.

## Not tested

- A successful SSH, TACACS+ or FTP login. Only the prompts and rejected logins were seen.
- Pasting the `.cfg` files onto blank devices.
- Failure of a firewall or core switch.
- Storm control.

## First tries time out

The simulated firewall drops the first packet to each new destination while it learns the address. Across two or three firewalls, the first several pings, or a whole DNS lookup, can fail. Try again before deciding something is broken.

## Evidence

| | |
|---|---|
| ![Attacker refused by ping, FTP and SSH](images/attacker-blocked.png) | ![Weapons manufacturing isolated](images/weapons-isolated.png) |
| ![Logins refused after three failures](images/login-lockout.png) | ![Failed logins in the central log](images/failed-logins-in-central-log.png) |
| ![HQ router failover](images/failover-hq-router.png) | ![Rogue devices blocked](images/rogue-devices-blocked.png) |
| ![Port status after the attacks](images/rogue-port-status.png) | ![Fake DHCP server ignored](images/rogue-dhcp-ignored.png) |
| ![Guest Wi-Fi reaches the Internet](images/guest-wifi-isolated.png) | ![Link failover](images/failover-vulcan.png) |
| ![IPsec and OSPF](images/ipsec-and-ospf.png) | ![Mail delivered](images/mail-delivered.png) |
