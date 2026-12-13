# Edge NAT/PAT, ACL Security, HQ VLANs & Central DHCP/DNS Services

> **Owner (Member 2):** Arafat Islam (`242-15-388`) — [@Ara-Fat-Islam](https://github.com/Ara-Fat-Islam)  
> **Scope:** `Edge-ISP-R5` (PAT/NAT Overload), `BDIX-Cloud-R6`, Extended ACL (`GUEST-ISOLATION`), VTY ACL `20`, Data Center & Banani HQ Switches (`VLAN 10/20/30`), Sticky Port Security, Central DHCP (`18` pools), DNS & Cloud/IX HTTP Portals (`bdix-cache.html`, `ggc-cdn.html`, `public-internet.html`)

---

## 1. Edge PAT / NAT Overload (`Edge-ISP-R5` & `BDIX-Cloud-R6`)

All private `10.10.0.0/16` hosts share a single public IPv4 (`203.0.113.1`) via port multiplexing when accessing `cloud.internet.org`, `bdix.skynet.isp`, and `ggc.skynet.isp`:
```cisco
interface Serial0/0/0
 ip address 10.10.250.14 255.255.255.252
 ip nat inside
interface GigabitEthernet0/0
 ip address 203.0.113.1 255.255.255.252
 ip nat outside
ip route 10.10.0.0 255.255.0.0 10.10.250.13
ip route 0.0.0.0 0.0.0.0 203.0.113.2
access-list 10 permit 10.10.0.0 0.0.255.255
ip nat inside source list 10 interface GigabitEthernet0/0 overload
```
Upstream `BDIX-Cloud-R6` connects `203.0.113.2/30` to the `198.51.100.0/27` Cloud Switch (`Public-Cloud-SW1`) serving three distinct HTTP portals (`Public-Web-SRV`, `BDIX-Cache-SRV`, `GGC-CDN-SRV`).

---

## 2. Central DNS (`10.10.104.11`), 18-Pool DHCP Relay (`10.10.104.12`) & Peering/Cloud HTTP Portals

### A. Authoritative DNS (`Core-DNS-SRV`)
DNS Service is **ENABLED (`1`)** with `A-REC` records resolving across all divisions:
- `noc.skynet.isp` -> `10.10.104.10` (`NOC-Web-SRV` — `index.html`, National NOC Portal maintained by Member 1)
- `bdix.skynet.isp` -> `198.51.100.11` (`BDIX-Cache-SRV` — `bdix-cache.html`, BDIX Exchange Mirror Portal)
- `ggc.skynet.isp` -> `198.51.100.12` (`GGC-CDN-SRV` — `ggc-cdn.html`, Google Global Cache Edge Node)
- `cloud.internet.org` -> `198.51.100.10` (`Public-Web-SRV` — `public-internet.html`, Public Internet NAT Verification)
- Core server names: `www.skynet.com.bd` (`.104.10`), `dns.skynet.isp` (`.104.11`), `dhcp.skynet.isp` (`.104.12`), `syslog.skynet.isp` (`.104.13`).

### B. Central 18-Pool DHCP & `ip helper-address`
`Central-DHCP-SRV` serves `18` pools (`serverPool`, `HQ-VLAN10/20/30`, `DIV1`–`DIV7`, `SUB1`–`SUB7` `/24`), each configured with `DNS Server = 10.10.104.11` and exact Default Gateway. Every routed user interface across HQ, all 7 Divisions, and all 7 `/24` Sub-Branches uses `ip helper-address 10.10.104.12`.

---

## 3. HQ VLANs, Extended ACL & Switch Port Security

- **802.1Q Trunks & ROAS:** `HQ-Core-SW1` trunks VLANs `10, 20, 30` between `HQ-R2 G0/1` and access switches `HQ-Admin-SW2`, `HQ-NOC-SW3`, and `HQ-Guest-SW4`.
- **Extended ACL `GUEST-ISOLATION` (applied `in` on `HQ-R2 G0/1.30`):** Permits DNS (`UDP/TCP 53`) to `10.10.104.11`, blocks all `VLAN 30` (`10.10.100.0/22`) traffic to internal `10.10.0.0/16` servers/branches, and permits Internet access:
  ```cisco
  ip access-list extended GUEST-ISOLATION
   permit udp 10.10.100.0 0.0.3.255 host 10.10.104.11 eq domain
   permit tcp 10.10.100.0 0.0.3.255 host 10.10.104.11 eq domain
   deny ip 10.10.100.0 0.0.3.255 10.10.0.0 0.0.255.255
   permit ip 10.10.100.0 0.0.3.255 any
  ```
- **Standard VTY ACL `20` (`Core-R1`):** Permits VTY CLI access strictly from DC (`10.10.104.0/24`) & HQ NOC (`10.10.96.0/22`).
- **Port Security:** Access switches enable `spanning-tree portfast`, `switchport port-security`, `mac-address sticky`, `maximum 2–4`, and `violation shutdown` (HQ Admin/NOC) or `violation restrict` (Guest/Branch/CPE).
