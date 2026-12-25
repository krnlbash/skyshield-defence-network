# Lab credentials

These are made-up values for this simulation. Never reuse them on real equipment.

| Use | Username | Password |
|---|---|---|
| SSH to routers and switches (TACACS+) | netadmin | `Skyshield#NetOps26` |
| Console, and fallback if TACACS+ is down | breakglass | `Skyshield#Break26` |
| Enable, routers and switches | - | `Skyshield#Enable26` |
| Enable, firewalls | - | `Skyshield#FwEnable26` |
| SSH to firewalls | secadmin | `Skyshield#FwSec26` |
| FTP, read and write | missionfiles | `Files#Mission26` |
| FTP, read only | readonly | `Files#Reader26` |

802.1X logins are saved on the five HQ PCs, so they connect by themselves. The accounts are on HQ-SRV-NAC.

| PC | Username | Password |
|---|---|---|
| HQ-CMD-PC | cmd.pc | `Nac#Cmd2026` |
| HQ-OPS-PC | ops.pc | `Nac#Ops2026` |
| HQ-INTEL-PC | intel.pc | `Nac#Intel2026` |
| HQ-LOG-PC | log.pc | `Nac#Log2026` |
| HQ-SOC-PC | soc.pc | `Nac#Soc2026` |

Mail is already set up on HQ-CMD-PC, HQ-SOC-PC, FAB-OPS-PC, SAB-OPS-PC, ATB-OPS-PC, RAB-OPS-PC and VEC-CMD-PC.

| Mailbox (@skyshield.local) | Password |
|---|---|
| hqcommand | `Mail#HqCmd26` |
| soc | `Mail#HqSoc26` |
| falconops | `Mail#Falcon26` |
| sentinelops | `Mail#Sentinel26` |
| atlasops | `Mail#Atlas26` |
| raptorops | `Mail#Raptor26` |
| vulcaneng | `Mail#Vulcan26` |

| Wi-Fi SSID | Key |
|---|---|
| CITADEL-WELFARE | `Citadel#Welfare26` |
| FALCON-WELFARE | `Falcon#Welfare26` |
| SENTINEL-WELFARE | `Sentinel#Welfare26` |
| ATLAS-WELFARE | `Atlas#Welfare26` |
| RAPTOR-WELFARE | `Raptor#Welfare26` |
| VULCAN-WELFARE | `Vulcan#Welfare26` |
