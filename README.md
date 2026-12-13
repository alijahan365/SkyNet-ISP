<div align="center">

# SkyNet ISP: Multi-Protocol Enterprise Backbone Network

**CSE 322 — Computer Networks Project (Department of Computer Science and Engineering)**

[![Course](https://img.shields.io/badge/Course-CSE%20322%20Computer%20Networks-1d4ed8?style=flat-square)](https://github.com/alijahan365/SkyNet-ISP)
[![Packet Tracer](https://img.shields.io/badge/Cisco%20Packet%20Tracer-9.0.1-047857?style=flat-square)](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt)
[![VLSM](https://img.shields.io/badge/VLSM%20Supernet-10.10.0.0%2F16-0284c7?style=flat-square)](docs/VLSM_PLAN.md)
[![Devices](https://img.shields.io/badge/Topology-77%20Devices%20%7C%2023%20Zones-7c3aed?style=flat-square)](packet-tracer/BUILD_GUIDE.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-d97706?style=flat-square)](LICENSE)

*A commercial Bangladeshi ISP backbone simulation (**Link3 / Amber IT** style) modeled across **3 hierarchical tiers**: Dhaka National Core, Corporate HQ & Edge IIG → all **7 Divisional POPs** → **7 `/24` Sub-Branches with Last-Mile Client Wi-Fi CPEs**, powered by `OSPF Area 0`, `EIGRP AS 100`, `RIPv2`, Two-Way Route Redistribution, Edge `PAT`, `18`-Pool Central DHCP Relay, Authoritative DNS, and `AD-200` Failover.*

</div>

---

## Course & Instructor

- **Course:** `CSE 322` — Computer Networks
- **Course Instructor:** **Mr. Jamilul Huq Jami**, Lecturer, Department of Computer Science and Engineering
- **Repository:** [github.com/alijahan365/SkyNet-ISP](https://github.com/alijahan365/SkyNet-ISP)

---

## Final Cisco Packet Tracer Topologies

### Complete Integrated 3-Tier Enterprise Topology (`04_Final_SkyNet_ISP_Complete.pkt`)

![SkyNet ISP Final 77-Device Cisco Packet Tracer Topology](assets/skynet-isp-final-topology.png)

<details>
<summary><b>View Member 1 Core, HQ &amp; 7-Division Backbone Routing Topology (01_Ali_Jahan_Core_and_Routing.pkt)</b></summary>

<br>

![Member 1 Core and 7-POP Routing Topology](assets/skynet-core-routing-topology.png)

</details>

---

## 1. Key Features & Syllabus Coverage

| Syllabus Domain | Implemented Solution in SkyNet ISP |
|---|---|
| **LAN & Switching** | `20` Managed Cisco `2960-24TT` Switches, `802.1Q` trunks, Router-on-a-Stick (`HQ-R2 G0/1.10 / .20 / .30`), and `Linksys-WRT300N` Last-Mile Bridge CPEs |
| **VLSM Addressing** | Scalable zero-overlap **`10.10.0.0/16`** IP design (`29` subnets totaling `24,616` IPs across `/20`, `/21`, `/22`, `/24`, and `/30` point-to-point links) + Public WAN `203.0.113.0/30` |
| **Network Services** | `Central-DHCP-SRV` (`10.10.104.12`, **18 scopes**) with **`ip helper-address`** across every router; `Core-DNS-SRV` (`10.10.104.11`) resolving `4` live HTTP web portals + `Syslog-TFTP-SRV` |
| **Routing Algorithms** | Side-by-side live deployment comparing **Dijkstra SPF** (`OSPF Area 0`), **Bellman-Ford** (`RIPv2`), and **DUAL** (`EIGRP AS 100`) |
| **Multi-Protocol & Redistribution** | `Core-R1` (`RID 1.1.1.1`) performs **Two-Way Route Redistribution** across `OSPF <-> RIPv2 <-> EIGRP`, plus Static Default routing (`0.0.0.0/0`) via `Edge-ISP-R5` |
| **NAT / PAT Overload** | `Edge-ISP-R5` (`ACL 10`) translates all private `10.10.0.0/16` subscriber traffic onto `203.0.113.1` (`GigabitEthernet0/0`) to reach `BDIX`, `GGC`, and `cloud.internet.org` |
| **Security & Reliability** | Extended ACL **`GUEST-ISOLATION`** (`HQ-R2 G0/1.30`), Standard **`VTY ACL 20`** (`Core-R1`), **Sticky Port Security** (`shutdown`/`restrict`), and loop-free **`Link 5` (`AD 200`)** Backup Failover |

---

## 2. 3-Tier ISP Architecture Diagram

```mermaid
flowchart TD
    INET["BDIX-Cloud-R6 + Public/BDIX/GGC Web Farm (198.51.100.0/27)"]
    EDGE["Edge-ISP-R5 (Static + PAT Overload -> 203.0.113.1)"]
    CORE["Core-R1: Dhaka Motijheel IX (OSPF A0 <-> RIPv2 <-> EIGRP 100)"]
    DC["Data Center (10.10.104.0/24: NOC Web .10, DNS .11, DHCP .12, Syslog .13)"]

    HQ["HQ-R2: Banani HQ (OSPF + ROAS VLAN 10/20/30 + GUEST-ISOLATION ACL)"]
    UTT["Div 1: Dhaka-Uttara-R3 (RIPv2 | .16.0/20) -> Gazipur (.80.0/24 + CPE)"]
    CTG["Div 2: Chattogram-R4 (EIGRP 100 | .32.0/20) -> CTG Port (.81.0/24 + CPE)"]

    SYL["Div 3: Sylhet-POP-R7 (OSPF | .48.0/21) -> Moulvibazar (.82.0/24 + CPE)"]
    RAJ["Div 4: Rajshahi-POP-R8 (OSPF | .56.0/21) -> Bogura (.83.0/24 + CPE)"]
    RNG["Div 7: Rangpur-POP-R11 (RIPv2 | .76.0/22) -> Dinajpur (.86.0/24 + CPE)"]
    KHL["Div 5: Khulna-POP-R9 (EIGRP | .64.0/21) -> Jashore (.84.0/24 + CPE)"]
    BAR["Div 6: Barishal-POP-R10 (EIGRP | .72.0/22) -> Payra Port (.85.0/24 + CPE)"]

    INET <-->|"203.0.113.0/30"| EDGE
    EDGE <-->|"Link 4 (.250.12/30)"| CORE
    CORE --- DC
    CORE <-->|"Link 1 OSPF"| HQ
    CORE <-->|"Link 2 RIPv2"| UTT
    CORE <-->|"Link 3 EIGRP"| CTG
    HQ <-.->|"Link 5 AD-200 Backup"| CTG
    HQ <-->|"Link 6 OSPF"| SYL
    HQ <-->|"Link 7 OSPF"| RAJ
    UTT <-->|"Link 8 RIPv2"| RNG
    CTG <-->|"Link 9 EIGRP"| KHL
    KHL <-->|"Link 10 EIGRP"| BAR
```

---

## 3. Packet Tracer Device & Workstation (`PC` / `Laptop` / `CPE`) Inventory (`77` Devices)

- **`11x` Cisco `2911` Routers (`HWIC-2T`):** `Core-R1`, `HQ-R2`, `Edge-ISP-R5`, `BDIX-Cloud-R6`, plus `7` Divisional POP Routers (`Dhaka-Uttara-R3`, `Chattogram-R4`, `Sylhet-POP-R7`, `Rajshahi-POP-R8`, `Khulna-POP-R9`, `Barishal-POP-R10`, `Rangpur-POP-R11`)
- **`20x` Cisco `2960-24TT` Switches:** `DC-Core-SW1`, `HQ-Core-SW1`, `HQ-Admin-SW2`, `HQ-NOC-SW3`, `HQ-Guest-SW4`, `Public-Cloud-SW1`, `7` Divisional POP Switches (`Uttara-POP-SW1`..`Rangpur-POP-SW1`), and `7` `/24` Sub-Branch Switches (`Gazipur-Sub-SW1`..`Dinajpur-Sub-SW1`)
- **`7x` Dedicated `Server-PT` Appliances:** `NOC-Web-SRV` (`.104.10`), `Core-DNS-SRV` (`.104.11`), `Central-DHCP-SRV` (`.104.12`), `Syslog-TFTP-SRV` (`.104.13`), `Public-Web-SRV` (`198.51.100.10`), `BDIX-Cache-SRV` (`.100.11`), `GGC-CDN-SRV` (`.100.12`)
- **`8x` `Linksys-WRT300N` Wireless Bridges:** `HQ-Guest-WiFi1` + `7` Last-Mile Sub-Branch Client Wi-Fi CPEs (`.80.3` .. `.86.3`)
- **`31x` End-User Workstations (`PC-PT` & `Laptop-PT`):**

| Segment / Location | Workstations (`PC-PT` / `Laptop-PT`) | Subnet & Gateway | Addressing Mode |
|---|---|---|---|
| **Data Center NOC** | `DC-NOC-PC1`, `DC-NOC-PC2` | `10.10.104.0/24` (`.104.1`) | Static (`.104.20`, `.21`, DNS `.104.11`) |
| **Banani HQ (`VLAN 10/20/30`)** | `HQ-Admin-PC1`, `HQ-Admin-Lap1`, `HQ-NOC-PC1`, `HQ-NOC-Lap1`, `HQ-Guest-PC1`, `HQ-Guest-Lap1` | `.0.0/21`, `.96.0/22`, `.100.0/22` | **Central DHCP** (`ip helper-address`) |
| **7 Divisional POPs** | `Uttara-POP-PC1`, `CTG-POP-PC1`, `Sylhet-POP-PC1`, `Rajshahi-POP-PC1`, `Khulna-POP-PC1`, `Barishal-POP-PC1`, `Rangpur-POP-PC1` | `/20`–`/22` per division (`.1`) | **Central DHCP** (`ip helper-address`) |
| **7 `/24` Sub-Branches (Behind CPE Wi-Fi)** | `Gazipur-PC1/Lap1`, `CTG-Port-PC1/Lap1`, `Moulvibazar-PC1/Lap1`, `Bogura-PC1/Lap1`, `Jashore-PC1/Lap1`, `Payra-PC1/Lap1`, `Dinajpur-PC1/Lap1` | `10.10.80.0/24`–`10.10.86.0/24` (`.1`) | **Central DHCP** behind `Linksys-WRT300N` |
| **Public Cloud External** | `External-User-PC1`, `External-User-PC2` | `198.51.100.0/27` (`.100.1`) | Static (`.100.20`, `.21`) |

---

## 4. Setup & Verification Procedure (Cisco Packet Tracer 9.0.1)

1. **Open Topology:** Open [`packet-tracer/04_Final_SkyNet_ISP_Complete.pkt`](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt) in **Cisco Packet Tracer 9.0.1** (or inspect individual member milestones `01_*.pkt`–`03_*.pkt`). Wait or press **`Alt + D`** (*Fast Forward Time*) twice until OSPF, EIGRP, and RIPv2 converge across all links.
2. **Verify Dynamic DHCP Relay (`ip helper-address`):** Click any workstation (e.g., `Gazipur-PC1`, `Sylhet-POP-PC1`, `HQ-Admin-Lap1`) → **Desktop → IP Configuration → DHCP** to confirm automatic lease assignment (`10.10.x.y`, Subnet Mask, Default Gateway `.1`, and **DNS Server `10.10.104.11`**).
3. **Verify DNS Resolution & All 4 HTTP Web Portals:** On the same workstation, open **Desktop → Web Browser** and test each domain:
   - `http://noc.skynet.isp` → Internal National NOC Dashboard (`10.10.104.10`)
   - `http://bdix.skynet.isp` → SkyNet BDIX Local Cache & Mirror Portal (`198.51.100.11`)
   - `http://ggc.skynet.isp` → Google Global Cache Edge Node (`198.51.100.12`)
   - `http://cloud.internet.org` → Global Public Internet Portal (`198.51.100.10`)
4. **Verify Multi-Protocol Redistribution:** Open `Core-R1` CLI → run `show ip route` and `show ip protocols` to observe OSPF (`O` / `O E2`), RIPv2 (`R`), EIGRP (`D` / `D EX`), and the Static Default (`S*`) route active simultaneously.
5. **Verify Edge PAT (`NAT Overload`):** After browsing `http://cloud.internet.org` from any `10.10.x.x` PC, run `show ip nat translations` on `Edge-ISP-R5` CLI to confirm translation of `10.10.x.y` onto public IP `203.0.113.1:<port>`.
6. **Verify Extended ACL (`GUEST-ISOLATION`):** From `HQ-Guest-PC1` (`VLAN 30`), confirm `http://cloud.internet.org` loads while `ping 10.10.104.10` or `10.10.0.10` is **blocked** (`Destination host unreachable`).
7. **Verify Redundant Backup Failover (`AD 200`):** On `Core-R1` CLI run `interface Serial0/0/0` → `shutdown` (simulating a cut of Primary `Link 3` to Chattogram); confirm southern divisions (`Chattogram`, `Khulna`, `Barishal`) automatically reroute via `Link 5` (`HQ-R2 S0/0/0 <-> Chattogram-R4 S0/0/1`, `AD 200`).

---

## 5. Team Responsibility Matrix

Every router and switch embeds a CLI **`banner motd`** identifying its configuring member, alongside individual `.pkt` tracks and the final integrated `.pkt` topology inside `packet-tracer/`.

| # | Team Member | Student ID | GitHub | Scope & Responsibilities | Assigned Files / Folders |
|---|---|---|---|---|---|
| 1 | **Ali Jahan Riashad** *(Team Lead)* | `242-15-846` | [@alijahan365](https://github.com/alijahan365) | National Core (`Core-R1`), `HQ-R2`, all 7 Regional POP Routers (`Dhaka-Uttara-R3`–`Rangpur-POP-R11`), OSPF/EIGRP/RIPv2, Two-Way Redistribution, `AD-200` Failover *(no NAT/PAT or ACLs)*, National NOC Portal UI (`index.html`), Visual Assets & Repository Documentation (`README.md`, `LICENSE`) | [`README.md`](README.md), [`LICENSE`](LICENSE), [`configs/member1-core-routing/`](configs/member1-core-routing/Core-R1.cfg), [`docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md`](docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md), [`packet-tracer/http-server/index.html`](packet-tracer/http-server/index.html), [`packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt`](packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt) |
| 2 | **Arafat Islam** | `242-15-388` | [@Ara-Fat-Islam](https://github.com/Ara-Fat-Islam) | `Edge-ISP-R5` (**PAT Overload**), `BDIX-Cloud-R6`, **Extended ACL (`GUEST-ISOLATION`)**, VTY ACL `20`, HQ & Core Switches (`VLAN 10/20/30`), Sticky Port Security, Central DHCP (`18` pools), DNS & Cloud/Peering HTTP Portals (`bdix`, `ggc`, `cloud`) | [`configs/member2-security-services/`](configs/member2-security-services/Edge-ISP-R5.cfg), [`docs/SECURITY_ACLS_AND_SERVICES.md`](docs/SECURITY_ACLS_AND_SERVICES.md), [`packet-tracer/http-server/bdix-cache.html`](packet-tracer/http-server/bdix-cache.html), [`packet-tracer/02_Arafat_Islam_Security_and_Services.pkt`](packet-tracer/02_Arafat_Islam_Security_and_Services.pkt) |
| 3 | **Lauhe Mafuj Udoy** | `242-15-395` | [@udoy395](https://github.com/udoy395) | All 7 Divisional POP & **`/24` Sub-Branch Switches**, **Last-Mile Client Wi-Fi CPEs (`Linksys-WRT300N`)**, `10.10.0.0/16` VLSM Architecture, Colored Canvas Layout & Final Integration | [`configs/member3-subbranches-vlsm/`](configs/member3-subbranches-vlsm/Gazipur-Sub-SW1.cfg), [`docs/VLSM_PLAN.md`](docs/VLSM_PLAN.md), [`packet-tracer/BUILD_GUIDE.md`](packet-tracer/BUILD_GUIDE.md), [`packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt`](packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt), [`packet-tracer/04_Final_SkyNet_ISP_Complete.pkt`](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt) |

---

## 6. Repository Structure

```text
SkyNet-ISP/
├── assets/
│   ├── skynet-core-routing-topology.png
│   └── skynet-isp-final-topology.png
├── configs/
│   ├── member1-core-routing/      # 9 Core & Divisional Routers (Ali Jahan, base routing only)
│   ├── member2-security-services/ # Edge PAT, BDIX, ACL Patches & Core/HQ Switches (Arafat)
│   └── member3-subbranches-vlsm/  # 7 Divisional POP & 7 /24 Sub-Branch Switches (Udoy)
├── docs/
│   ├── VLSM_PLAN.md
│   ├── ROUTING_PROTOCOLS_AND_ALGORITHMS.md
│   └── SECURITY_ACLS_AND_SERVICES.md
├── packet-tracer/
│   ├── 01_Ali_Jahan_Core_and_Routing.pkt
│   ├── 02_Arafat_Islam_Security_and_Services.pkt
│   ├── 03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt
│   ├── 04_Final_SkyNet_ISP_Complete.pkt
│   ├── BUILD_GUIDE.md
│   ├── http-server/               # 4 Distinct Portals (noc, bdix, ggc, cloud)
│   └── scripts/build_skynet_pkt.py
├── LICENSE                        # MIT License
└── README.md
```

---

## License

This project is released under the [MIT License](LICENSE).
