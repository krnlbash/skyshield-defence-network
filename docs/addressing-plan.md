# Addressing plan

The second octet is the site and the third is the VLAN, so `10.30.20.x` is always Sentinel, flight operations.
Hosts get addresses by DHCP from their own site's core switch, so a base keeps working if it loses HQ. Servers are static.
DHCP hands out `.5` to `.15` (`.5` to `.14` in a /28), and the core switch refuses any other source address. Guest Wi-Fi uses its whole subnet.
At HQ the two core switches split each range: `HQ-CORE-01` hands out `.5` to `.9` (guests `.5` to `.63`) and `HQ-CORE-02` the rest. A PC takes whichever offer arrives first, so check its address with `ipconfig`.

## HQ - Citadel Air Headquarters (`10.10.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.10.10.0/27 | 10.10.10.1 |
| 20 | OPERATIONS | 10.10.20.0/26 | 10.10.20.1 |
| 30 | INTELLIGENCE | 10.10.30.0/28 | 10.10.30.1 |
| 40 | LOGISTICS | 10.10.40.0/26 | 10.10.40.1 |
| 50 | SERVERS | 10.10.50.0/28 | 10.10.50.9 |
| 60 | SOC | 10.10.60.0/28 | 10.10.60.1 |
| 70 | WELFARE-WIFI | 10.10.70.0/25 | 10.10.70.1 |
| 99 | MGMT | 10.10.99.0/28 | 10.10.99.1 |
| - | HQ links | see below | |

The two core switches share each gateway address with HSRP. Their own addresses are `.2` (`HQ-CORE-01`) and `.3` (`HQ-CORE-02`), or `.4` and `.5` in VLAN 99. VLAN 50 is different: each core switch has its own set of servers, and is `.9` for that set. From the SOC, manage them at `10.10.60.2` and `10.10.60.3`.

## FAB - Falcon Air Base (`10.20.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.20.10.0/28 | 10.20.10.1 |
| 20 | FLIGHT-OPS | 10.20.20.0/26 | 10.20.20.1 |
| 30 | HANGAR | 10.20.30.0/27 | 10.20.30.1 |
| 70 | WELFARE-WIFI | 10.20.70.0/25 | 10.20.70.1 |
| 99 | MGMT | 10.20.99.0/28 | 10.20.99.1 |
| - | Router to firewall | 10.20.254.0/30 | |
| - | Firewall to core | 10.20.254.4/30 | |

## SAB - Sentinel Air Base (`10.30.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.30.10.0/28 | 10.30.10.1 |
| 20 | FLIGHT-OPS | 10.30.20.0/26 | 10.30.20.1 |
| 30 | RADAR | 10.30.30.0/27 | 10.30.30.1 |
| 70 | WELFARE-WIFI | 10.30.70.0/25 | 10.30.70.1 |
| 99 | MGMT | 10.30.99.0/28 | 10.30.99.1 |
| - | Router to firewall | 10.30.254.0/30 | |
| - | Firewall to core | 10.30.254.4/30 | |

## ATB - Atlas Air Base (`10.40.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.40.10.0/28 | 10.40.10.1 |
| 20 | FLIGHT-OPS | 10.40.20.0/26 | 10.40.20.1 |
| 30 | CARGO | 10.40.30.0/27 | 10.40.30.1 |
| 70 | WELFARE-WIFI | 10.40.70.0/25 | 10.40.70.1 |
| 99 | MGMT | 10.40.99.0/28 | 10.40.99.1 |
| - | Router to firewall | 10.40.254.0/30 | |
| - | Firewall to core | 10.40.254.4/30 | |

## RAB - Raptor Air Base (`10.50.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.50.10.0/28 | 10.50.10.1 |
| 20 | FLIGHT-OPS | 10.50.20.0/26 | 10.50.20.1 |
| 30 | HANGAR | 10.50.30.0/27 | 10.50.30.1 |
| 70 | WELFARE-WIFI | 10.50.70.0/25 | 10.50.70.1 |
| 99 | MGMT | 10.50.99.0/28 | 10.50.99.1 |
| - | Router to firewall | 10.50.254.0/30 | |
| - | Firewall to core | 10.50.254.4/30 | |

## VEC - Vulcan Aerospace Engineering Complex (`10.60.0.0/16`)

| VLAN | Name | Subnet | Gateway |
|---|---|---|---|
| 10 | COMMAND | 10.60.10.0/28 | 10.60.10.1 |
| 31 | AIRCRAFT-MRO | 10.60.31.0/27 | 10.60.31.1 |
| 32 | UAV-SYSTEMS | 10.60.32.0/27 | 10.60.32.1 |
| 33 | RADAR-SYSTEMS | 10.60.33.0/27 | 10.60.33.1 |
| 34 | AIR-DEFENCE | 10.60.34.0/27 | 10.60.34.1 |
| 35 | WEAPONS-MFG | 10.60.35.0/27 | 10.60.35.1 |
| 70 | WELFARE-WIFI | 10.60.70.0/25 | 10.60.70.1 |
| 99 | MGMT | 10.60.99.0/28 | 10.60.99.1 |
| - | Router to firewall | 10.60.254.0/30 | |
| - | Firewall to core | 10.60.254.4/30 | |

## Servers

| Server | Address | Services |
|---|---|---|
| HQ-SRV-INTRANET | 10.10.50.10 | DNS, HTTP, HTTPS |
| HQ-SRV-MAIL | 10.10.50.11 | SMTP, POP3 |
| HQ-SRV-FILES | 10.10.50.12 | FTP |
| HQ-SRV-AAA | 10.10.50.13 | TACACS+, NTP, Syslog |
| HQ-SRV-NAC | 10.10.50.14 | RADIUS for 802.1X port login |
| HQ-SRV2-INTRANET, MAIL, FILES, AAA, NAC | The same five addresses | Standby copies, used when the main set is unreachable |
| DMZ-PUBLIC-WEB | 172.16.10.10 (public 203.0.113.3) | HTTP, HTTPS |
| INET-SRV | 198.51.100.10 | Simulated Internet web and DNS |
| THREAT-PC | 198.51.100.66 | Simulated attacker |

## HQ core switches, firewalls and WAN routers

| Link | Subnet | First end | Second end |
|---|---|---|---|
| HQ-CORE-01 - HQ-FW-01 (inside) | 10.10.254.0/30 | .1 | .2 |
| HQ-FW-01 (wan1) - HQ-RTR-01 | 10.10.254.4/30 | .5 | .6 |
| HQ-FW-01 (wan2) - HQ-RTR-02 | 10.10.254.8/30 | .9 | .10 |
| HQ-RTR-01 - HQ-RTR-02 | 10.10.254.12/30 | .13 | .14 |
| HQ-CORE-02 - HQ-FW-02 (inside) | 10.10.254.16/30 | .17 | .18 |
| HQ-FW-02 (wan) - HQ-RTR-02 | 10.10.254.20/30 | .21 | .22 |
| HQ-CORE-01 - HQ-CORE-02 | 10.10.254.24/30 | .25 | .26 |
| HQ-CORE-02 - HQ-FW-01 (core2) | 10.10.254.28/30 | .29 | .30 |
| ISP - HQ-FW-01 (outside) | 203.0.113.0/29 | .1 | .2 |
| ISP - HQ-FW-02 (outside) | 203.0.113.8/29 | .9 | .10 |

Manage HQ-RTR-02 at `10.10.254.10`, not `.14`: replies from `.14` would return by a different path and be dropped. Manage HQ-FW-02 at `10.10.254.18`.

The core switches tell each other over OSPF which servers they have. `HQ-CORE-01` announces the main set as `10.10.50.8/29` and `HQ-CORE-02` the standby set as `10.10.50.0/28`. The longer prefix wins, so the main set is used whenever it is up.
Switches in VLAN 99: `HQ-ACC-01` is `.2`, `HQ-SRV-SW-01` is `.3`, `HQ-SRV-SW-02` is `.6`.

Both WAN routers use MAC address `0200.5ec0.0001` towards HQ-FW-01, and both core switches use `0200.5ec0.0002`.
Through HQ-RTR-02 and HQ-FW-01, Internet traffic is translated to `172.31.255.1`.

## Encrypted WAN links

| Link | Subnet | First end | Second end | OSPF cost |
|---|---|---|---|---|
| HQ-RTR-01 - FAB | 172.31.0.0/30 | .1 Serial0/0/0 | .2 Serial0/0/0 | 50 |
| HQ-RTR-01 - SAB | 172.31.0.4/30 | .5 Serial0/0/1 | .6 Serial0/0/0 | 50 |
| HQ-RTR-01 - ATB | 172.31.0.8/30 | .9 Serial0/1/0 | .10 Serial0/0/0 | 50 |
| HQ-RTR-01 - RAB | 172.31.0.12/30 | .13 Serial0/1/1 | .14 Serial0/0/0 | 50 |
| HQ-RTR-01 - VEC | 172.31.0.16/30 | .17 Serial0/2/0 | .18 Serial0/0/0 | 50 |
| FAB - SAB | 172.31.0.20/30 | .21 Serial0/0/1 | .22 Serial0/0/1 | 200 |
| SAB - ATB | 172.31.0.24/30 | .25 Serial0/1/0 | .26 Serial0/0/1 | 200 |
| ATB - RAB | 172.31.0.28/30 | .29 Serial0/1/0 | .30 Serial0/0/1 | 200 |
| RAB - VEC | 172.31.0.32/30 | .33 Serial0/1/0 | .34 Serial0/0/1 | 200 |
| HQ-RTR-02 - SAB | 172.31.0.36/30 | .37 Serial0/0/0 | .38 Serial0/1/1 | 100 |
| HQ-RTR-02 - RAB | 172.31.0.40/30 | .41 Serial0/0/1 | .42 Serial0/1/1 | 100 |

Router loopbacks (OSPF router IDs): HQ-RTR-01 10.255.0.10, HQ-RTR-02 10.255.0.11, FAB 10.255.0.20, SAB 10.255.0.30, ATB 10.255.0.40, RAB 10.255.0.50, VEC 10.255.0.60.
