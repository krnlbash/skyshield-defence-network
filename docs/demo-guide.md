# Demo guide

About 20 minutes. Open the `.pkt`, press fast forward a few times and wait for green links. Ping each target twice beforehand, because the first few pings always time out.

The HQ servers do not answer ping from anyone except the SOC. Test them with a browser, not with ping.

`10.10.20.5` below is `HQ-OPS-PC`. HQ has two DHCP servers, so it may get `10.10.20.10` instead. Run `ipconfig` on it first and use the address you see. If any HQ PC shows a `169.254` address, run `ipconfig /renew`.

1. **Topology.** Six sites, a firewall at each, two at HQ, red lines are the encrypted WAN.
2. **The attacker.** On `THREAT-PC`, browse to `http://203.0.113.3` (works). Then try the same server by `ping 203.0.113.3` and `ftp 203.0.113.3`, and the firewall by `ssh -l secadmin 203.0.113.2`. All three are refused.
3. **Cross-base operations.** On `RAB-OPS-PC`, `ping 10.20.20.5` reaches Falcon flight ops.
4. **Engineering isolation.** On `VEC-MRO-PC`, `ping 10.50.30.5` reaches Raptor's hangar. `ping 10.60.35.5` (weapons) and `ping 198.51.100.10` (Internet) are refused.
5. **Guest Wi-Fi.** On `RAB-WELFARE-TAB`, browse to `http://198.51.100.10` (works), then `http://10.10.50.10`, the HQ intranet (times out). The same intranet page opens on `RAB-OPS-PC`.
6. **Management.** On `HQ-SOC-PC`, `ssh -l netadmin 10.20.254.6` asks for a password. The same command from `FAB-OPS-PC` is refused.
7. **Login lockout.** On `HQ-SOC-PC`, enter a wrong password three times (the session ends after two, so connect again). The next attempt is refused for two minutes. On `HQ-SRV-AAA`, open Services, then SYSLOG, to see the failures arrive.
8. **Mail.** On `RAB-OPS-PC`, open Email and send a message to `soc@skyshield.local`. On `HQ-SOC-PC`, press Receive.
9. **Encryption.** On `HQ-RTR-01`, run `show crypto isakmp sa` and `show crypto ipsec sa`.
10. **Port login.** On `HQ-LOG-PC`, open Desktop, then IP Configuration, and untick "Use 802.1X Security". The PC should lose the network (tested on a PC that never had a login, not yet by removing one). Close the file without saving to undo this.
11. **Hand-set address.** On `FAB-HANGAR-PC`, set a static address of `10.20.30.20`, mask `255.255.255.224`, gateway `10.20.30.1`. `ping 10.20.20.5` is refused. Switch back to DHCP.
12. **Firewall failover.** On `HQ-FW-01`, shut `GigabitEthernet1/1`, `1/2`, `1/4`, `1/5` and `1/6`. On `FAB-OPS-PC`, `ping 10.10.20.5` and `ping 198.51.100.10` still work, now through `HQ-FW-02`. Enter `no shutdown` on each port and traffic returns.
13. **Router failover.** On `HQ-RTR-01`, shut `GigabitEthernet0/0` and `0/1`, and `Serial0/0/0`, `0/0/1`, `0/1/0`, `0/1/1` and `0/2/0`. Wait 30 seconds and ping again. Then restore the ports and ping once more.
14. **Core switch failover.** On `HQ-CORE-01`, shut `GigabitEthernet0/1` and `0/2`, and `FastEthernet0/22` and `0/24`. On `HQ-OPS-PC`, `ping 198.51.100.10` still works, and `show standby brief` on `HQ-CORE-02` shows it is active. Restore the ports. `HQ-CORE-01` takes the lead back within about two minutes.
15. **Server failover.** On `HQ-CORE-01`, shut `FastEthernet0/24`, the link to the main servers. On `FAB-OPS-PC`, `http://intranet.skyshield.local` still opens, now from the standby server. `show ip route` on `HQ-CORE-01` shows `10.10.50.0/28` through `10.10.254.26`. Restore the port.

The reply's TTL shows the path: 122 is the normal one, and a lower number means a longer path through a standby device. It stays at 122 when only `HQ-CORE-01` fails, because the path is just as long.

Logins are in [lab-credentials.md](lab-credentials.md).
