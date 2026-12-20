# Demo guide

About 10 minutes. Open the `.pkt`, press fast forward a few times and wait for green links. Ping each target twice beforehand, because the first few pings always time out.

The HQ servers do not answer ping from anyone except the SOC. Test them with a browser, not with ping.

1. **Topology.** Six sites, a firewall at each, one Internet exit, red lines are the encrypted WAN.
2. **The attacker.** On `THREAT-PC`, browse to `http://203.0.113.3` (works). Then try the same server by `ping 203.0.113.3` and `ftp 203.0.113.3`, and the firewall by `ssh -l secadmin 203.0.113.2`. All three are refused.
3. **Cross-base operations.** On `RAB-OPS-PC`, `ping 10.20.20.5` reaches Falcon flight ops.
4. **Engineering isolation.** On `VEC-MRO-PC`, `ping 10.50.30.5` reaches Raptor's hangar. `ping 10.60.35.5` (weapons) and `ping 198.51.100.10` (Internet) are refused.
5. **Guest Wi-Fi.** On `RAB-WELFARE-TAB`, browse to `http://198.51.100.10` (works), then `http://10.10.50.10`, the HQ intranet (times out). The same intranet page opens on `RAB-OPS-PC`.
6. **Management.** On `HQ-SOC-PC`, `ssh -l netadmin 10.20.254.6` asks for a password. The same command from `FAB-OPS-PC` is refused.
7. **Login lockout.** On `HQ-SOC-PC`, enter a wrong password three times (the session ends after two, so connect again). The next attempt is refused for two minutes. On `HQ-SRV-AAA`, open Services, then SYSLOG, to see the failures arrive.
8. **Mail.** On `RAB-OPS-PC`, open Email and send a message to `soc@skyshield.local`. On `HQ-SOC-PC`, press Receive.
9. **Encryption.** On `HQ-RTR-01`, run `show crypto isakmp sa` and `show crypto ipsec sa`.
10. **Failover.** On `HQ-RTR-01`, shut every port: `GigabitEthernet0/0` and `0/1`, and `Serial0/0/0`, `0/0/1`, `0/1/0`, `0/1/1` and `0/2/0`. Wait 30 seconds. On `FAB-OPS-PC`, `ping 10.10.20.5` and `ping 198.51.100.10` still work, now through `HQ-RTR-02`.

**Do failover last.** Packet Tracer does not rebuild the encrypted tunnels when the router returns. To reset, close the file **without saving** and open it again.

Logins are in [lab-credentials.md](lab-credentials.md).
