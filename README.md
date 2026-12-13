# SkyNet ISP: 3-Tier Multi-Protocol Enterprise Network

> **Department of Computer Science & Engineering — Computer Networks Project**  
> **Repository:** [github.com/alijahan365/SkyNet-ISP](https://github.com/alijahan365/SkyNet-ISP)

A commercial Bangladeshi ISP backbone simulation (**Link3 / Amber IT** style) built for **Cisco Packet Tracer 9.0.1** featuring a **3-tier hierarchical architecture** (`Dhaka National Core + HQ + Edge` → **all 7 Divisional POPs** → **7 `/24` Sub-Branches with Last-Mile Client Wi-Fi CPEs**) over a scalable **`10.10.0.0/16`** zero-overlap VLSM IP plan (`OSPF Area 0`, `EIGRP AS 100`, `RIPv2`, `Two-Way Route Redistribution`, `Static/Default Routing`, `PAT/NAT Overload`, `802.1Q ROAS VLANs`, `Central 18-Pool DHCP Relay`, `Authoritative DNS`, `4 HTTP Web Servers`, `Extended ACL`, `Sticky Port Security`, and `AD-200` Failover).

---

## 1. Team Responsibility Matrix

Every router and switch embeds a CLI **`banner motd`** identifying its configuring member, alongside individual `.pkt` tracks and the final integrated `.pkt` topology inside `packet-tracer/`.

| # | Team Member | Student ID | GitHub | Scope & Responsibilities | Assigned Files / Folders |
|---|---|---|---|---|---|
| 1 | **Ali Jahan Riashad** *(Team Lead)* | `242-15-846` | [@alijahan365](https://github.com/alijahan365) | National Core (`Core-R1`), `HQ-R2`, all 7 Regional POP Routers (`Dhaka-Uttara-R3`–`Rangpur-POP-R11`), OSPF/EIGRP/RIPv2, Two-Way Redistribution, `AD-200` Failover *(no NAT/PAT or ACLs)*, National NOC Portal UI (`index.html`) & Repository Overview (`README.md`) | [`README.md`](README.md), [`configs/member1-core-routing/`](configs/member1-core-routing/Core-R1.cfg), [`docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md`](docs/ROUTING_PROTOCOLS_AND_ALGORITHMS.md), [`packet-tracer/http-server/index.html`](packet-tracer/http-server/index.html), [`packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt`](packet-tracer/01_Ali_Jahan_Core_and_Routing.pkt) |
| 2 | **Arafat Islam** | `242-15-388` | [@Ara-Fat-Islam](https://github.com/Ara-Fat-Islam) | `Edge-ISP-R5` (**PAT Overload**), `BDIX-Cloud-R6`, **Extended ACL (`GUEST-ISOLATION`)**, VTY ACL `20`, HQ & Core Switches (`VLAN 10/20/30`), Sticky Port Security, Central DHCP (`18` pools), DNS & Cloud/Peering HTTP Portals (`bdix`, `ggc`, `cloud`) | [`configs/member2-security-services/`](configs/member2-security-services/Edge-ISP-R5.cfg), [`docs/SECURITY_ACLS_AND_SERVICES.md`](docs/SECURITY_ACLS_AND_SERVICES.md), [`packet-tracer/http-server/bdix-cache.html`](packet-tracer/http-server/bdix-cache.html), [`packet-tracer/02_Arafat_Islam_Security_and_Services.pkt`](packet-tracer/02_Arafat_Islam_Security_and_Services.pkt) |
| 3 | **Lauhe Mafuj Udoy** | `242-15-395` | [@udoy395](https://github.com/udoy395) | All 7 Divisional POP & **`/24` Sub-Branch Switches**, **Last-Mile Client Wi-Fi CPEs (`Linksys-WRT300N`)**, `10.10.0.0/16` VLSM Architecture, Colored Canvas Layout & Final Integration | [`configs/member3-subbranches-vlsm/`](configs/member3-subbranches-vlsm/Gazipur-Sub-SW1.cfg), [`docs/VLSM_PLAN.md`](docs/VLSM_PLAN.md), [`packet-tracer/BUILD_GUIDE.md`](packet-tracer/BUILD_GUIDE.md), [`packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt`](packet-tracer/03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt), [`packet-tracer/04_Final_SkyNet_ISP_Complete.pkt`](packet-tracer/04_Final_SkyNet_ISP_Complete.pkt) |

---

## 2. 3-Tier ISP Topology (`77` Sample Devices)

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

## 3. Repository Tree & Quick Start

```text
SkyNet-ISP/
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
└── README.md
```

Open **`packet-tracer/04_Final_SkyNet_ISP_Complete.pkt`** in **Cisco Packet Tracer 9.0.1** (or inspect each member's individual `.pkt` track) and follow the diagnostics checklist in [`packet-tracer/BUILD_GUIDE.md`](packet-tracer/BUILD_GUIDE.md).
