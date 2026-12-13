<div align="center">

# SkyNet ISP: Multi-Protocol Enterprise Backbone Network

**CSE 322 — Computer Networks Project (Department of Computer Science and Engineering)**

[![Course](https://img.shields.io/badge/Course-CSE%20322%20Computer%20Networks-1d4ed8?style=flat-square)](https://github.com/alijahan365/SkyNet-ISP)
[![Cisco Packet Tracer](https://img.shields.io/badge/Cisco%20Packet%20Tracer-9.0.1-047857?style=flat-square)](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt)
[![VLSM](https://img.shields.io/badge/VLSM%20Supernet-10.10.0.0%2F16-0284c7?style=flat-square)](docs/VLSM_PLAN.md)
[![Scale](https://img.shields.io/badge/Scale-77%20Devices%20%7C%2023%20Zones-7c3aed?style=flat-square)](packet-tracer/BUILD_GUIDE.md)
[![Live Portal](https://img.shields.io/badge/Live%20View-NOC%20Web%20Portal-0f766e?style=flat-square)](https://htmlpreview.github.io/?https://github.com/alijahan365/SkyNet-ISP/blob/main/packet-tracer/http-server/index.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-d97706?style=flat-square)](LICENSE)

*A commercial Bangladeshi ISP backbone simulation (**Link3 / Amber IT** style) engineered across **3 hierarchical tiers**: Dhaka National Core, Corporate HQ & Edge IIG → all **7 Divisional POPs** → **7 `/24` Sub-Branches with Last-Mile Client Wi-Fi CPEs**, powered by `OSPF Area 0`, `EIGRP AS 100`, `RIPv2`, Two-Way Route Redistribution, Edge `PAT`, `18`-Pool Central DHCP Relay, Authoritative DNS, Extended ACL Security, and `AD-200` Backup Failover.*

[Architecture](#2-network-architecture) &bull; [Topology Previews](#3-cisco-packet-tracer-topology-previews) &bull; [Live Web View](#4-live-preview--github-pages) &bull; [PC & Device List](#5-packet-tracer-device--workstation-inventory-77-devices) &bull; [Test Procedure](#6-setup--verification-procedure-cisco-packet-tracer-901) &bull; [Team](#7-team-responsibility-matrix)

</div>

---

## Course & Instructor

- **Course Code & Title:** `CSE 322` — Computer Networks
- **Course Instructor:** **Mr. Jamilul Huq Jami**, Lecturer, Department of Computer Science and Engineering
- **Repository:** [github.com/alijahan365/SkyNet-ISP](https://github.com/alijahan365/SkyNet-ISP)

---

## 1. Key Features & Syllabus Coverage

| Syllabus Domain | Implemented Engineering Solution | Verification Anchor |
|---|---|---|
| **LAN & Switching** | `20` Managed Cisco `2960-24TT` Switches, `802.1Q` Trunks, Router-on-a-Stick (`HQ-R2 G0/1.10 / .20 / .30`), and `8` `Linksys-WRT300N` Wireless Bridge CPEs | [`HQ-Core-SW1`](configs/member2-security-services/HQ-Core-SW1.cfg) |
| **VLSM Addressing** | Scalable zero-overlap **`10.10.0.0/16`** IP block (`29` subnets, `24,616` IPs across `/20`, `/21`, `/22`, `/24` & `/30` links) + Public WAN `203.0.113.0/30` | [`VLSM_PLAN.md`](docs/VLSM_PLAN.md) |
| **Network Services** | `Central-DHCP-SRV` (`10.10.104.12`, **18 pools**) via **`ip helper-address`**; `Core-DNS-SRV` (`10.10.104.11`) resolving `4` live HTTP web portals + `Syslog-TFTP-SRV` | [`SECURITY_ACLS_AND_SERVICES.md`](docs/SECURITY_ACLS_AND_SERVICES.md) |
| **Routing Algorithms** | Side-by-side live deployment comparing **Dijkstra SPF** (`OSPF Area 0`), **Bellman-Ford** (`RIPv2`), and **DUAL** (`EIGRP AS 100`) | [`ROUTING_PROTOCOLS_AND_ALGORITHMS.md`](docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md) |
| **Multi-Protocol & Redistribution** | `Core-R1` (`RID 1.1.1.1`) performs **Two-Way Route Redistribution** across `OSPF <-> RIPv2 <-> EIGRP`, plus Static Default (`0.0.0.0/0`) to `Edge-ISP-R5` | [`Core-R1.cfg`](configs/member1-core-routing/Core-R1.cfg) |
| **NAT / PAT Overload** | `Edge-ISP-R5` (`ACL 10`) multiplexes all private `10.10.0.0/16` subscriber traffic onto public IP `203.0.113.1` to reach `BDIX`, `GGC`, and `cloud.internet.org` | [`Edge-ISP-R5.cfg`](configs/member2-security-services/Edge-ISP-R5.cfg) |
| **Security & Reliability** | Extended ACL **`GUEST-ISOLATION`** (`HQ-R2 G0/1.30`), Standard **`VTY ACL 20`**, Sticky Switch Port Security (`shutdown`/`restrict`), and **`Link 5` (`AD 200`)** Backup | [`HQ-R2-ACL-GUEST-ISOLATION.cfg`](configs/member2-security-services/HQ-R2-ACL-GUEST-ISOLATION.cfg) |

---

## 2. Network Architecture

### A. 3-Tier ISP Hierarchy Summary

| Architectural Layer | Scope & Sites | Routing & Addressing Design |
| :--- | :--- | :--- |
| **Tier 1: National Core, HQ & Edge IIG** | Motijheel IX (`Core-R1`), National Data Center (`10.10.104.0/24`), Banani HQ (`HQ-R2` VLAN `10/20/30`), IIG PAT Edge (`Edge-ISP-R5`), Public Cloud (`198.51.100.0/27`) | `OSPF Area 0` (`HQ` & `DC` passive), **Two-Way Redistribution** at `Core-R1`, Static Default & `PAT Overload` (`203.0.113.1`) |
| **Tier 2: 7 Divisional Regional POPs** | **Dhaka Uttara**, **Chattogram**, **Sylhet**, **Rajshahi**, **Khulna**, **Barishal**, **Rangpur** (`2911` Routers + `2960-24TT` POP Switches) | Large `/20`–`/22` blocks (`1,022`–`4,094` hosts/POP) running native `RIPv2`, `EIGRP AS 100`, or `OSPF Area 0` with `ip helper-address` |
| **Tier 3: 7 `/24` Sub-Branches & Last-Mile CPE** | **Gazipur**, **CTG Port**, **Moulvibazar**, **Bogura**, **Jashore**, **Payra Port**, **Dinajpur** (`/24` Switches + `Linksys-WRT300N` CPEs + Client PCs/Laptops) | `10.10.80.0/24`–`10.10.86.0/24` subnets with bridged Client Wi-Fi CPE (`.3`) forwarding Central DHCP & DNS cleanly to every endpoint |

### B. 3-Tier Backbone & Transit Topology Diagram

```mermaid
flowchart TD
    classDef edge fill:#fef3c7,stroke:#d97706,color:#0f172a,stroke-width:2px;
    classDef core fill:#dbeafe,stroke:#1d4ed8,color:#0f172a,stroke-width:2px;
    classDef dc fill:#d1fae5,stroke:#047857,color:#0f172a,stroke-width:2px;
    classDef ospf fill:#e0f2fe,stroke:#0284c7,color:#0f172a,stroke-width:1.5px;
    classDef eigrp fill:#dcfce7,stroke:#16a34a,color:#0f172a,stroke-width:1.5px;
    classDef rip fill:#f3e8ff,stroke:#7c3aed,color:#0f172a,stroke-width:1.5px;
    classDef sub fill:#f8fafc,stroke:#64748b,color:#0f172a,stroke-width:1px;

    subgraph T1_EDGE ["Tier 1: Border IIG & Public Cloud"]
        INET["BDIX-Cloud-R6 + Web Farm (198.51.100.0/27)"]:::edge
        EDGE["Edge-ISP-R5 (PAT Overload -> 203.0.113.1)"]:::edge
        INET <-->|"Public WAN 203.0.113.0/30"| EDGE
    end

    subgraph T1_CORE ["Tier 1: Dhaka National Core, DC & Corporate HQ"]
        DC["Data Center (10.10.104.0/24: Web .10, DNS .11, DHCP .12, Syslog .13)"]:::dc
        CORE["Core-R1: Motijheel IX (OSPF A0 <-> RIPv2 <-> EIGRP 100)"]:::core
        HQ["HQ-R2: Banani HQ (OSPF ROAS VLAN 10/20/30 + GUEST-ISOLATION)"]:::core
        DC ---|"G0/0 Trunk"| CORE
        CORE <-->|"Link 1: OSPF Area 0 (.250.0/30)"| HQ
    end

    EDGE <-->|"Link 4: Static Default (.250.12/30)"| CORE

    subgraph T2_POPS ["Tier 2: 7 Divisional POP Routers & Routing Domains"]
        UTT["Div 1: Dhaka-Uttara-R3 (RIPv2 | 10.10.16.0/20)"]:::rip
        RNG["Div 7: Rangpur-POP-R11 (RIPv2 | 10.10.76.0/22)"]:::rip
        CTG["Div 2: Chattogram-R4 (EIGRP 100 | 10.10.32.0/20)"]:::eigrp
        KHL["Div 5: Khulna-POP-R9 (EIGRP 100 | 10.10.64.0/21)"]:::eigrp
        BAR["Div 6: Barishal-POP-R10 (EIGRP 100 | 10.10.72.0/22)"]:::eigrp
        SYL["Div 3: Sylhet-POP-R7 (OSPF A0 | 10.10.48.0/21)"]:::ospf
        RAJ["Div 4: Rajshahi-POP-R8 (OSPF A0 | 10.10.56.0/21)"]:::ospf
    end

    CORE <-->|"Link 2: RIPv2 (.250.4/30)"| UTT
    UTT <-->|"Link 8: RIPv2 (.250.28/30)"| RNG
    CORE <-->|"Link 3: EIGRP (.250.8/30)"| CTG
    HQ <-.->|"Link 5: AD-200 Backup (.250.16/30)"| CTG
    CTG <-->|"Link 9: EIGRP (.250.32/30)"| KHL
    KHL <-->|"Link 10: EIGRP (.250.36/30)"| BAR
    HQ <-->|"Link 6: OSPF (.250.20/30)"| SYL
    HQ <-->|"Link 7: OSPF (.250.24/30)"| RAJ

    subgraph T3_CPE ["Tier 3: 7 Sub-Branches (/24) + Bridged Client Wi-Fi CPEs"]
        S1["Gazipur (.80.0/24)"]:::sub
        S7["Dinajpur (.86.0/24)"]:::sub
        S2["CTG Port (.81.0/24)"]:::sub
        S5["Jashore (.84.0/24)"]:::sub
        S6["Payra (.85.0/24)"]:::sub
        S3["Moulvibazar (.82.0/24)"]:::sub
        S4["Bogura (.83.0/24)"]:::sub
    end

    UTT --- S1
    RNG --- S7
    CTG --- S2
    KHL --- S5
    BAR --- S6
    SYL --- S3
    RAJ --- S4
```

### C. End-to-End Packet Flow (DHCP Relay, DNS, Redistribution & PAT)

```mermaid
sequenceDiagram
    autonumber
    participant Client as Client PC / Laptop (Behind CPE Wi-Fi)
    participant POP as Regional POP Router (ip helper-address)
    participant Core as Core-R1 (Two-Way Redistribution)
    participant DC as Central DHCP (.104.12) & DNS (.104.11)
    participant Edge as Edge-ISP-R5 (PAT 203.0.113.1)
    participant Cloud as Public / BDIX / GGC (198.51.100.x)

    Client->>POP: DHCP Discover (Broadcast)
    POP->>Core: Unicast Relay to 10.10.104.12
    Core->>DC: Forward via OSPF Area 0
    DC-->>Client: DHCP Offer/ACK (10.10.x.y + GW .1 + DNS 10.10.104.11)
    Client->>DC: DNS Query (noc.skynet.isp / cloud.internet.org)
    DC-->>Client: Resolved Target IP (10.10.104.10 or 198.51.100.10)
    Client->>Core: HTTP GET -> Routed across RIPv2 / EIGRP / OSPF
    Core->>Edge: Static Default 0.0.0.0/0 (10.10.250.14)
    Edge->>Cloud: Source NAT Overload (10.10.x.y -> 203.0.113.1:port)
    Cloud-->>Client: HTTP 200 OK Web Portal Delivered
```

---

## 3. Cisco Packet Tracer Topology Previews

### Complete Integrated 3-Tier Enterprise Topology (`04_Final_SkyNet_ISP_Complete.pkt`)

![SkyNet ISP Final 77-Device Cisco Packet Tracer Topology](assets/skynet-isp-final-topology.png)

<details>
<summary><b>Click to View Member 1 Core, HQ &amp; 7-Division Routing Topology (`01_Ali_Jahan_Core_and_Routing.pkt`)</b></summary>

<br>

![Member 1 Core and 7-POP Routing Topology](assets/skynet-core-routing-topology.png)

</details>

---

## 4. Live Preview & GitHub Pages

All **4 HTTP Web Portals** inside [`packet-tracer/http-server/`](packet-tracer/http-server/index.html) can be viewed **live in your browser directly from GitHub**:

| Web Portal | Packet Tracer Host / DNS | Instant Live View (`htmlpreview`) | GitHub Pages URL *(Enable in Settings → Pages)* |
|---|---|---|---|
| **National NOC Operations Dashboard** | `NOC-Web-SRV` (`http://noc.skynet.isp`) | [Live Preview `index.html`](https://htmlpreview.github.io/?https://github.com/alijahan365/SkyNet-ISP/blob/main/packet-tracer/http-server/index.html) | `https://alijahan365.github.io/SkyNet-ISP/packet-tracer/http-server/index.html` |
| **BDIX Exchange Peering Portal** | `BDIX-Cache-SRV` (`http://bdix.skynet.isp`) | [Live Preview `bdix-cache.html`](https://htmlpreview.github.io/?https://github.com/alijahan365/SkyNet-ISP/blob/main/packet-tracer/http-server/bdix-cache.html) | `https://alijahan365.github.io/SkyNet-ISP/packet-tracer/http-server/bdix-cache.html` |
| **Google Global Cache Edge Console** | `GGC-CDN-SRV` (`http://ggc.skynet.isp`) | [Live Preview `ggc-cdn.html`](https://htmlpreview.github.io/?https://github.com/alijahan365/SkyNet-ISP/blob/main/packet-tracer/http-server/ggc-cdn.html) | `https://alijahan365.github.io/SkyNet-ISP/packet-tracer/http-server/ggc-cdn.html` |
| **Global Public Internet PAT Check** | `Public-Web-SRV` (`http://cloud.internet.org`) | [Live Preview `public-internet.html`](https://htmlpreview.github.io/?https://github.com/alijahan365/SkyNet-ISP/blob/main/packet-tracer/http-server/public-internet.html) | `https://alijahan365.github.io/SkyNet-ISP/packet-tracer/http-server/public-internet.html` |

> **Simulation Scope Note:** Binary `.pkt` files (`01`–`04`) require **Cisco Packet Tracer 9.0.1** desktop software for live packet simulation, ARP, DHCP relay, and router CLI commands; GitHub hosts the `.pkt` files, CLI configurations, Mermaid architecture diagrams, topology previews, and live HTML portals directly in the browser.

---

## 5. Packet Tracer Device & Workstation Inventory (`77` Devices)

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

## 6. Setup & Verification Procedure (Cisco Packet Tracer 9.0.1)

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

## 7. Team Responsibility Matrix

Every router and switch embeds a CLI **`banner motd`** identifying its configuring member, alongside individual `.pkt` tracks and the final integrated `.pkt` topology inside `packet-tracer/`.

| # | Team Member | Student ID | GitHub | Scope & Responsibilities | Assigned Files / Folders |
|---|---|---|---|---|---|
| 1 | **Ali Jahan Riashad** *(Team Lead)* | `242-15-846` | [@alijahan365](https://github.com/alijahan365) | National Core (`Core-R1`), `HQ-R2`, all 7 Regional POP Routers (`Dhaka-Uttara-R3`–`Rangpur-POP-R11`), OSPF/EIGRP/RIPv2, Two-Way Redistribution, `AD-200` Failover *(no NAT/PAT or ACLs)*, National NOC Portal UI (`index.html`), Topology Visuals & Root Docs (`README.md`, `LICENSE`) | [`README.md`](README.md), [`LICENSE`](LICENSE), [`configs/member1-core-routing/`](configs/member1-core-routing/Core-R1.cfg), [`docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md`](docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md), [`packet-tracer/http-server/index.html`](packet-tracer/http-server/index.html), [`packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt`](packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt) |
| 2 | **Arafat Islam** | `242-15-388` | [@Ara-Fat-Islam](https://github.com/Ara-Fat-Islam) | `Edge-ISP-R5` (**PAT Overload**), `BDIX-Cloud-R6`, **Extended ACL (`GUEST-ISOLATION`)**, VTY ACL `20`, HQ & Core Switches (`VLAN 10/20/30`), Sticky Port Security, Central DHCP (`18` pools), DNS & Cloud/Peering HTTP Portals (`bdix`, `ggc`, `cloud`) | [`configs/member2-security-services/`](configs/member2-security-services/Edge-ISP-R5.cfg), [`docs/SECURITY_ACLS_AND_SERVICES.md`](docs/SECURITY_ACLS_AND_SERVICES.md), [`packet-tracer/http-server/bdix-cache.html`](packet-tracer/http-server/bdix-cache.html), [`packet-tracer/02_Arafat_Islam_Security_and_Services.pkt`](packet-tracer/02_Arafat_Islam_Security_and_Services.pkt) |
| 3 | **Lauhe Mafuj Udoy** | `242-15-395` | [@udoy395](https://github.com/udoy395) | All 7 Divisional POP & **`/24` Sub-Branch Switches**, **Last-Mile Client Wi-Fi CPEs (`Linksys-WRT300N`)**, `10.10.0.0/16` VLSM Architecture, Colored Canvas Layout & Final Integration | [`configs/member3-subbranches-vlsm/`](configs/member3-subbranches-vlsm/Gazipur-Sub-SW1.cfg), [`docs/VLSM_PLAN.md`](docs/VLSM_PLAN.md), [`packet-tracer/BUILD_GUIDE.md`](packet-tracer/BUILD_GUIDE.md), [`packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt`](packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt), [`packet-tracer/04_Final_SkyNet_ISP_Complete.pkt`](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt) |

---

## 8. Repository Structure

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

This project is distributed under the [MIT License](LICENSE). See [`LICENSE`](LICENSE) for full terms.
