# Cisco Packet Tracer 9.0.1 — Individual & Final Integrated Build Guide

> **Maintainer (Member 3):** Lauhe Mafuj Udoy (`242-15-395`) — [@udoy395](https://github.com/udoy395)  
> **Reproducible Builder:** [`packet-tracer/scripts/build_skynet_pkt.py`](./scripts/build_skynet_pkt.py)

---

## 1. Packet Tracer Deliverables (`packet-tracer/`)

| Deliverable File | Devices | Profile & Scope | What Is Included |
|---|---|---|---|
| [`01_Ali_Jahan_Core_and_Routing.pkt`](./01_Ali_Jahan_Core_and_Routing.pkt) | **9** | **Member 1 (Individual)** — Ali Jahan Riashad (`242-15-846`) | `Core-R1`, `HQ-R2` & all 7 Divisional POP Routers (`OSPF Area 0`, `EIGRP AS 100`, `RIPv2`, Two-Way Redistribution, `AD-200` Failover — zero NAT/ACL) |
| [`02_Arafat_Islam_Security_and_Services.pkt`](./02_Arafat_Islam_Security_and_Services.pkt) | **35** | **Member 2 (Individual)** — Arafat Islam (`242-15-388`) | `Edge-ISP-R5` (PAT), `BDIX-Cloud-R6`, `GUEST-ISOLATION` & `VTY ACL 20`, DC/HQ/Cloud switches (`VLAN 10/20/30`), Port Security, `DNS` + `18-Pool DHCP` + Cloud/IX HTTP portals (`bdix`, `ggc`, `cloud`) |
| [`03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt`](./03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt) | **58** | **Member 3 (Individual)** — Lauhe Mafuj Udoy (`242-15-395`) | All 7 Divisional POP switches, all 7 `/24` Sub-Branch switches, 7 Last-Mile Client CPE Wi-Fi Routers (`Linksys-WRT300N`), 21 POP/CPE clients with live Central DHCP/DNS reachability |
| [`04_Final_SkyNet_ISP_Complete.pkt`](./04_Final_SkyNet_ISP_Complete.pkt) | **77** | **Final Integrated Team Topology** — All 3 Members | Complete 3-tier integrated enterprise ISP backbone (`11` Routers, `20` Switches, `7` Servers, `8` Wi-Fi CPEs, `31` Clients, `23` colored zones & `51` notes) |

---

## 2. Final 77-Device Inventory (`04_Final_SkyNet_ISP_Complete.pkt`)

- **11x `2911` Routers (`HWIC-2T` Bay 0 on serial routers):**
  - Core/HQ/Edge: `Core-R1`, `HQ-R2`, `Edge-ISP-R5`, `BDIX-Cloud-R6`
  - 7 Divisions: `Dhaka-Uttara-R3`, `Chattogram-R4`, `Sylhet-POP-R7`, `Rajshahi-POP-R8`, `Khulna-POP-R9`, `Barishal-POP-R10`, `Rangpur-POP-R11`
- **20x `2960-24TT` Switches:**
  - Data Center/HQ/Edge (6): `DC-Core-SW1`, `HQ-Core-SW1`, `HQ-Admin-SW2`, `HQ-NOC-SW3`, `HQ-Guest-SW4`, `Public-Cloud-SW1`
  - 7 Divisional POPs (7): `Uttara-POP-SW1`, `CTG-POP-SW1`, `Sylhet-POP-SW1`, `Rajshahi-POP-SW1`, `Khulna-POP-SW1`, `Barishal-POP-SW1`, `Rangpur-POP-SW1`
  - 7 `/24` Sub-Branches (7): `Gazipur-Sub-SW1`, `CTG-Port-SW2`, `Moulvibazar-Sub-SW1`, `Bogura-Sub-SW1`, `Jashore-Sub-SW1`, `Payra-Sub-SW1`, `Dinajpur-Sub-SW1`
- **7x `Server-PT` Servers:** `NOC-Web-SRV` (`.104.10`), `Core-DNS-SRV` (`.104.11`), `Central-DHCP-SRV` (`.104.12`), `Syslog-TFTP-SRV` (`.104.13`), `Public-Web-SRV` (`.100.10`), `BDIX-Cache-SRV` (`.100.11`), `GGC-CDN-SRV` (`.100.12`)
- **8x `Linksys-WRT300N` Wireless Bridges (`Ethernet 1` uplink, internal DHCP OFF):** `HQ-Guest-WiFi1` + 7 Last-Mile Client CPEs (`Gazipur-CPE-WiFi1`, `CTG-Port-CPE-WiFi1`, `Moulvibazar-CPE-WiFi1`, `Bogura-CPE-WiFi1`, `Jashore-CPE-WiFi1`, `Payra-CPE-WiFi1`, `Dinajpur-CPE-WiFi1`)
- **31x Workstations (`PC-PT` & `Laptop-PT`):** `DC-NOC-PC1..2` (Static), `External-User-PC1..2` (Static), 6 HQ VLAN clients (DHCP), 7 Divisional POP PCs (DHCP), and 14 Last-Mile CPE PCs/Laptops (DHCP wired on `Ethernet 2` & `Ethernet 3` behind each `/24` CPE Wi-Fi router).

---

## 3. Server Services Verification (`10.10.104.0/24`)

- **DNS (`Core-DNS-SRV` `10.10.104.11`):** DNS **ON** with `noc.skynet.isp` -> `10.10.104.10`, `bdix.skynet.isp` -> `198.51.100.11`, `ggc.skynet.isp` -> `198.51.100.12`, `cloud.internet.org` -> `198.51.100.10` (+ `www.skynet.com.bd`, `dns.skynet.isp`, `dhcp.skynet.isp`, `syslog.skynet.isp`).
- **Central DHCP (`Central-DHCP-SRV` `10.10.104.12`):** DHCP **ON** with **18 pools** (`serverPool`, `HQ-VLAN10/20/30`, `DIV1..DIV7`, `SUB1..SUB7 /24`), all configured with `DNS Server = 10.10.104.11`.
- **HTTP (`4` Distinct HTML Files in `packet-tracer/http-server/`):**
  - `index.html` -> `NOC-Web-SRV` (`noc.skynet.isp` — Member 1 NOC Operations Portal)
  - `bdix-cache.html` -> `BDIX-Cache-SRV` (`bdix.skynet.isp` — Member 2 BDIX Portal)
  - `ggc-cdn.html` -> `GGC-CDN-SRV` (`ggc.skynet.isp` — Member 2 GGC Node)
  - `public-internet.html` -> `Public-Web-SRV` (`cloud.internet.org` — Member 2 Public Cloud Portal)

---

## 4. Regenerate All 4 `.pkt` Files & Config Splits

```powershell
python packet-tracer/scripts/build_skynet_pkt.py
```

---

## 5. End-to-End Verification & Diagnostics

1. **Dynamic Addressing (`ip helper-address`):** Open any PC/Laptop (`HQ-Admin-PC1`, `Uttara-POP-PC1`, `Gazipur-PC1`, `Dinajpur-Lap1`) -> **Desktop -> IP Configuration -> DHCP** to verify `/20`–`/24` IP, Gateway `.1`, and `DNS Server = 10.10.104.11`.
2. **DNS & Web Portals:** Open **Desktop -> Web Browser** on any workstation and verify all four domains:
   - `http://noc.skynet.isp` (`NOC-Web-SRV` — `10.10.104.10`)
   - `http://bdix.skynet.isp` (`BDIX-Cache-SRV` — `198.51.100.11`)
   - `http://ggc.skynet.isp` (`GGC-CDN-SRV` — `198.51.100.12`)
   - `http://cloud.internet.org` (`Public-Web-SRV` — `198.51.100.10`)
3. **Multi-Protocol Routing & Failover:** On `Core-R1`, run `show ip route` and `show ip protocols`; shut down `Core-R1` `Serial0/0/0` (`Link 3`) to observe traffic rerouting via `Link 5` floating static (`AD 200`).
4. **Edge PAT & Guest ACL:** Access `http://cloud.internet.org` from a branch PC, then run `show ip nat translations` on `Edge-ISP-R5`; from `HQ-Guest-PC1`, verify `http://cloud.internet.org` loads while `ping 10.10.104.10` is blocked by `GUEST-ISOLATION`.
