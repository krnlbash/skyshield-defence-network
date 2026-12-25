# Test results

Run in Cisco Packet Tracer 9.0.1 on 19, 20 and 25 December 2026. **All 39 pass.** Tests 18, 22 and 36 failed until 25 December.

| Build | What it is |
|---|---|
| Current | This repository's `.pkt` |
| Unlocked | The current design with console passwords removed, one HQ PC without a login and one Falcon PC with a hand-set address |
| Previous | An earlier revision from 20 or 25 December, before the second server switch |
| Attack lab | An earlier revision with rogue devices added at Falcon. Falcon's switch port settings have not changed since. |

## Rule check

`python tools/verify_policy.py` result: **0 problems**. It follows a packet and its reply through the ACLs for every pair of the 36 VLANs, plus the Internet, DMZ and WAN links, on all six HQ paths. It also checks keys and timers on all 11 encrypted links, and the hardening of every device. It does not model routing, NAT or encryption.

`python tools/test_verify_policy.py` plants 20 faults, one at a time, and confirms each is reported. Both run on GitHub after every push.

## Live tests

| # | Test | Expected | Result | Build |
|---|---|---|---|---|
| 1 | Commands accepted on 32 routers, switches and firewalls | Accepted | Pass | Current |
| 2 | Attacker opens the public website | Allowed | Pass | Current |
| 3 | Attacker tries SSH to the standby firewall | Blocked | Pass | Current |
| 4 | Attacker tries ping and FTP to the web server | Blocked | Pass | Current |
| 5 | Weapons manufacturing to the Internet | Blocked | Pass | Current |
| 6 | Weapons manufacturing connects to the file server | Allowed | Pass | Current |
| 7 | Guest Wi-Fi opens an Internet page / the HQ intranet | Allowed / blocked | Pass | Current |
| 8 | SSH from the SOC to HQ-CORE-02 and HQ-SRV-SW-02 | Password prompt | Pass | Current |
| 9 | SSH from the SOC to HQ-RTR-02, both HQ firewalls, Falcon's core switch and Raptor's firewall | Password prompt | Pass | Previous |
| 10 | SSH from an ordinary PC to HQ-CORE-02 and Falcon's core switch | Blocked | Pass | Previous |
| 11 | Falcon flight ops to HQ and the Internet | Works | Pass | Previous |
| 12 | Falcon flight ops: DNS, HQ intranet, Raptor and Sentinel flight ops | Works | Pass | Previous |
| 13 | Falcon flight ops to Raptor command | Blocked | Pass | Previous |
| 14 | Mail from Falcon to the SOC | Delivered | Pass | Current |
| 15 | Authenticated NTP on Falcon's router and Raptor's core switch | Synchronised | Pass | Previous |
| 16 | HQ PC with an 802.1X login | Gets an address and connects | Pass | Unlocked |
| 17 | HQ PC without an 802.1X login | No network | Pass | Previous |
| 18 | PC with a hand-set address | Refused | Pass | Previous |
| 19 | HQ-FW-01 dead: Falcon to HQ, and Falcon and HQ to the Internet | Moves to HQ-FW-02 | Pass | Previous |
| 20 | HQ-FW-01 returns | Recovers by itself | Pass | Previous |
| 21 | HQ-RTR-01 dead: Falcon to HQ and the Internet | Moves to HQ-RTR-02 | Pass | Previous |
| 22 | HQ-RTR-01 returns | Recovers by itself | Pass | Previous |
| 23 | HQ-FW-01 fails and returns, then HQ-RTR-01 fails: Falcon to the Internet | Works | Pass | Previous |
| 24 | Falcon's HQ link cut and restored | Recovers, still encrypted | Pass | Previous |
| 25 | Wrong OSPF key on Falcon's HQ link | Neighbour dropped, traffic reroutes | Pass | Previous |
| 26 | Guest rule removed from Raptor's core switch: guest to HQ | Still blocked | Pass | Previous |
| 27 | Three wrong logins on HQ-CORE-02 | Further logins refused | Pass | Current |
| 28 | Those failures and the lockout appear in the central log | Logged | Pass | Current |
| 29 | Swapped PC on a locked port | Port shut | Pass | Attack lab |
| 30 | Rogue switch plugged in | Port shut | Pass | Attack lab |
| 31 | Fake DHCP server on the same VLAN | Ignored | Pass | Attack lab |
| 32 | HQ-CORE-01 dead: HQ to the Internet, and HQ and Falcon to each other | Moves to HQ-CORE-02 | Pass | Unlocked |
| 33 | HQ-CORE-01 returns | Takes the lead back by itself | Pass | Unlocked |
| 34 | HQ-CORE-01 and HQ-FW-01 both dead: HQ to the Internet, Falcon to the HQ intranet | Works | Pass | Previous |
| 35 | HQ-CORE-01 and HQ-RTR-01 both dead: Falcon to HQ and the Internet | Works | Pass | Previous |
| 36 | HQ-RTR-01 dead: Falcon and Atlas to HQ first, then to the Internet | Works | Pass | Previous |
| 37 | HQ-SRV-SW-01 cut off: Falcon opens the HQ intranet by name | Moves to the standby servers | Pass | Unlocked |
| 38 | HQ-SRV-SW-01 returns | Main servers are used again | Pass | Unlocked |
| 39 | HQ-SRV-SW-01 cut off: a newly connected HQ PC logs in with 802.1X | Logs in through the standby server | Pass | Unlocked |

Earlier versions of tests 4, 5 and 8 also covered SSH to the main firewall and weapons manufacturing to Raptor's hangar. Those passed on the previous revision, and their settings have not changed. Test 39 ran just before the server gateway moved from `.1` to `.9`. In 37 to 39 the switch was cut off by shutting its link on `HQ-CORE-01`.

Test 34 ran before the IPsec rule order was changed to fix test 36. The switch and firewall settings were the same. Packet Tracer itself crashed once during that session. Repeating the main firewall failure and the same HQ pings did not crash it again, and the cause is not known.

Blocked tests use a target that does answer someone who is allowed. The HQ servers ignore ping from all user PCs, so a failed ping to them proves nothing.

## Not tested

- A successful SSH, TACACS+ or FTP login. Only the prompts and rejected logins were seen.
- Pasting the `.cfg` files onto blank devices.
- Failure of a base's own firewall, router or core switch.
- Failover from Sentinel, Raptor and Vulcan, apart from one cut link at Vulcan.
- A single broken cable inside HQ.
- Saving mail or files while the standby servers are in use.
- ARP spoofing, which Packet Tracer does not block, and storm control.

## HQ PCs without an address

When the file is opened, an HQ PC may be left with a `169.254` address because its port login finished too late. This happened to 2 of 5 PCs in one opening of the previous revision, and to some PCs in several openings of the current design. `ipconfig /renew` on the PC fixes it.

## First tries time out

The simulated firewall drops the first packet to each new destination while it learns the address. Across two or three firewalls, the first several pings, or a whole DNS lookup, can fail. Try again before deciding something is broken.

## Evidence

| | |
|---|---|
| ![Server switch failover](images/server-switch-failover.png) | ![Main central log](images/failed-logins-in-central-log.png) |
| ![HQ core switch failover](images/failover-hq-core.png) | ![The standby core switch, ready in every VLAN](images/hsrp-standby-core.png) |
| ![HQ firewall failover](images/failover-hq-firewall.png) | ![Recovery after the router returns](images/recovery-after-router-returns.png) |
| ![A PC without a login gets no network](images/no-login-no-network.png) | ![Hand-set address refused](images/hand-set-address-refused.png) |
| ![Attacker refused by ping, FTP and SSH](images/attacker-blocked.png) | ![Weapons manufacturing isolated](images/weapons-isolated.png) |
| ![Logins refused after three failures](images/login-lockout.png) | |
| ![HQ router failover](images/failover-hq-router.png) | ![Rogue devices blocked](images/rogue-devices-blocked.png) |
| ![Port status after the attacks](images/rogue-port-status.png) | ![Fake DHCP server ignored](images/rogue-dhcp-ignored.png) |
| ![Guest Wi-Fi reaches the Internet](images/guest-wifi-isolated.png) | ![Link failover](images/failover-vulcan.png) |
| ![IPsec and OSPF](images/ipsec-and-ospf.png) | ![Mail delivered](images/mail-delivered.png) |
