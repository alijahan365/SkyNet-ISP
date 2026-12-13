# Scalable VLSM Subnetting & IP Allocation Plan (`10.10.0.0/16` + `203.0.113.0/30`)

> **Owner (Member 3):** Lauhe Mafuj Udoy (`242-15-395`) — [@udoy395](https://github.com/udoy395)  
> **Scope:** Scalable `10.10.0.0/16` VLSM Design, 7 Divisional `/24` Sub-Branches, Last-Mile Client CPE Wi-Fi & Visual Zone Architecture

---

## 1. Design Methodology: Scalable `10.10.0.0/16` Core + `/24` Sub-Branches

To match a nationwide commercial ISP (**Link3 / Amber IT**), we replaced the small `192.168.10.0/24` space with **`10.10.0.0/16` (`65,536` addresses)**:
- **Tier 2 Divisional POPs** receive large contiguous CIDR blocks (`/20`, `/21`, `/22` — `1,022` to `4,094` usable hosts each) so regional hubs can expand indefinitely without renumbering.
- **Tier 3 Sub-Branches (1 per Division = 7 Sub-Branches)** each receive a clean dedicated **`/24` subnet (`255.255.255.0`, `254` usable hosts)** terminating on a Sub-Branch Switch -> **Last-Mile Client Wi-Fi CPE (`Linksys-WRT300N`, bridge LAN `.3`)** -> Client PC & Laptop receiving DHCP IP, Gateway `.1`, and DNS `10.10.104.11` via `ip helper-address 10.10.104.12`.

---

## 2. Zero-Overlap VLSM Allocation Table (`10.10.0.0/16`)

| # | Tier & Segment | VLAN | Usable Host Capacity | Network / CIDR | Subnet Mask | Gateway (`Router Port`) | DHCP Pool (`.10`–`.250`) | Routing Domain |
|---|---|---|---|---|---|---|---|---|
| 1 | **Banani HQ Admin** | 10 | **2,046** (`/21`) | `10.10.0.0/21` | `255.255.248.0` | `10.10.0.1` (`HQ-R2 G0/1.10`) | `10.10.0.10`–`10.10.0.250` | **OSPF Area 0** |
| 2 | *Reserved Future HQ* | — | *2,048 reserved* | `10.10.8.0/21` | `255.255.248.0` | — | Expansion Buffer | Reserved |
| 3 | **Div 1: Dhaka Uttara POP** | 11 | **4,094** (`/20`) | `10.10.16.0/20` | `255.255.240.0` | `10.10.16.1` (`Uttara-R3 G0/1`) | `10.10.16.10`–`10.10.16.250` | **RIPv2** |
| 4 | **Div 2: Chattogram POP** | 12 | **4,094** (`/20`) | `10.10.32.0/20` | `255.255.240.0` | `10.10.32.1` (`Chattogram-R4 G0/1`) | `10.10.32.10`–`10.10.32.250` | **EIGRP AS 100** |
| 5 | **Div 3: Sylhet POP** | 15 | **2,046** (`/21`) | `10.10.48.0/21` | `255.255.248.0` | `10.10.48.1` (`Sylhet-R7 G0/1`) | `10.10.48.10`–`10.10.48.250` | **OSPF Area 0** |
| 6 | **Div 4: Rajshahi POP** | 17 | **2,046** (`/21`) | `10.10.56.0/21` | `255.255.248.0` | `10.10.56.1` (`Rajshahi-R8 G0/0`) | `10.10.56.10`–`10.10.56.250` | **OSPF Area 0** |
| 7 | **Div 5: Khulna POP** | 18 | **2,046** (`/21`) | `10.10.64.0/21` | `255.255.248.0` | `10.10.64.1` (`Khulna-R9 G0/1`) | `10.10.64.10`–`10.10.64.250` | **EIGRP AS 100** |
| 8 | **Div 6: Barishal POP** | 19 | **1,022** (`/22`) | `10.10.72.0/22` | `255.255.252.0` | `10.10.72.1` (`Barishal-R10 G0/0`) | `10.10.72.10`–`10.10.72.250` | **EIGRP AS 100** |
| 9 | **Div 7: Rangpur POP** | 21 | **1,022** (`/22`) | `10.10.76.0/22` | `255.255.252.0` | `10.10.76.1` (`Rangpur-R11 G0/0`) | `10.10.76.10`–`10.10.76.250` | **RIPv2** |
| 10 | **Sub 1 (`/24`): Gazipur Ind.** | 16 | **254** (`/24`) | `10.10.80.0/24` | `255.255.255.0` | `10.10.80.1` (`Uttara-R3 G0/2`) | `10.10.80.10`–`.250` (`CPE .3`) | **RIPv2** |
| 11 | **Sub 2 (`/24`): CTG Port** | 22 | **254** (`/24`) | `10.10.81.0/24` | `255.255.255.0` | `10.10.81.1` (`Chattogram-R4 G0/2`) | `10.10.81.10`–`.250` (`CPE .3`) | **EIGRP AS 100** |
| 12 | **Sub 3 (`/24`): Moulvibazar** | 23 | **254** (`/24`) | `10.10.82.0/24` | `255.255.255.0` | `10.10.82.1` (`Sylhet-R7 G0/2`) | `10.10.82.10`–`.250` (`CPE .3`) | **OSPF Area 0** |
| 13 | **Sub 4 (`/24`): Bogura SME** | 24 | **254** (`/24`) | `10.10.83.0/24` | `255.255.255.0` | `10.10.83.1` (`Rajshahi-R8 G0/1`) | `10.10.83.10`–`.250` (`CPE .3`) | **OSPF Area 0** |
| 14 | **Sub 5 (`/24`): Jashore IT** | 25 | **254** (`/24`) | `10.10.84.0/24` | `255.255.255.0` | `10.10.84.1` (`Khulna-R9 G0/2`) | `10.10.84.10`–`.250` (`CPE .3`) | **EIGRP AS 100** |
| 15 | **Sub 6 (`/24`): Payra Port** | 26 | **254** (`/24`) | `10.10.85.0/24` | `255.255.255.0` | `10.10.85.1` (`Barishal-R10 G0/1`) | `10.10.85.10`–`.250` (`CPE .3`) | **EIGRP AS 100** |
| 16 | **Sub 7 (`/24`): Dinajpur IT** | 27 | **254** (`/24`) | `10.10.86.0/24` | `255.255.255.0` | `10.10.86.1` (`Rangpur-R11 G0/1`) | `10.10.86.10`–`.250` (`CPE .3`) | **RIPv2** |
| 17 | **HQ NOC Engineering** | 20 | **1,022** (`/22`) | `10.10.96.0/22` | `255.255.252.0` | `10.10.96.1` (`HQ-R2 G0/1.20`) | `10.10.96.10`–`10.10.96.250` | **OSPF Area 0** |
| 18 | **HQ Guest Wi-Fi** | 30 | **1,022** (`/22`) | `10.10.100.0/22` | `255.255.252.0` | `10.10.100.1` (`HQ-R2 G0/1.30`) | `10.10.100.10`–`10.10.100.250` | **OSPF (Extended ACL)** |
| 19 | **Data Center & NOC Farm** | 100 | **254** (`/24`) | `10.10.104.0/24` | `255.255.255.0` | `10.10.104.1` (`Core-R1 G0/0`) | Static `.10`–`.21` + Pool `.50`–`.250` | **OSPF A0 Passive** |
| — | *Unallocated Future Reserve* | — | **~40,700** | `10.10.87.0`–`.95.255`, `.105.0`–`.249.255` | — | — | Future Districts & FTTH | Reserved |

---

## 3. Backbone Point-to-Point WAN Links (`/30`) & Public Edge

| Link | Endpoint A (`Port / IP`) | Endpoint B (`Port / IP`) | Subnet (`/30`) | Domain |
|---|---|---|---|---|
| **Link 1** | `Core-R1 G0/1` (`10.10.250.1`) | `HQ-R2 G0/0` (`10.10.250.2`) | `10.10.250.0/30` | OSPF Area 0 |
| **Link 2** | `Core-R1 G0/2` (`10.10.250.5`) | `Dhaka-Uttara-R3 G0/0` (`10.10.250.6`) | `10.10.250.4/30` | RIPv2 |
| **Link 3** | `Core-R1 S0/0/0` (`10.10.250.9` **DCE**) | `Chattogram-R4 S0/0/0` (`10.10.250.10`) | `10.10.250.8/30` | EIGRP AS 100 |
| **Link 4** | `Core-R1 S0/0/1` (`10.10.250.13` **DCE**) | `Edge-ISP-R5 S0/0/0` (`10.10.250.14`) | `10.10.250.12/30` | Static / Default |
| **Link 5** | `HQ-R2 S0/0/0` (`10.10.250.17` **DCE**) | `Chattogram-R4 S0/0/1` (`10.10.250.18`) | `10.10.250.16/30` | Redundant Backup (`AD 200`) |
| **Link 6** | `HQ-R2 G0/2` (`10.10.250.21`) | `Sylhet-POP-R7 G0/0` (`10.10.250.22`) | `10.10.250.20/30` | OSPF Area 0 |
| **Link 7** | `HQ-R2 S0/0/1` (`10.10.250.25` **DCE**) | `Rajshahi-POP-R8 S0/0/0` (`10.10.250.26`) | `10.10.250.24/30` | OSPF Area 0 |
| **Link 8** | `Dhaka-Uttara-R3 S0/0/0` (`10.10.250.29` **DCE**) | `Rangpur-POP-R11 S0/0/0` (`10.10.250.30`) | `10.10.250.28/30` | RIPv2 |
| **Link 9** | `Chattogram-R4 G0/0` (`10.10.250.33`) | `Khulna-POP-R9 G0/0` (`10.10.250.34`) | `10.10.250.32/30` | EIGRP AS 100 |
| **Link 10** | `Khulna-POP-R9 S0/0/0` (`10.10.250.37` **DCE**) | `Barishal-POP-R10 S0/0/0` (`10.10.250.38`) | `10.10.250.36/30` | EIGRP AS 100 |
| **Public WAN** | `Edge-ISP-R5 G0/0` (`203.0.113.1`) | `BDIX-Cloud-R6 G0/0` (`203.0.113.2`) | `203.0.113.0/30` | NAT Overload Outside |
| **Cloud Farm** | `BDIX-Cloud-R6 G0/1` (`198.51.100.1`) | Web `.10`, BDIX `.11`, GGC `.12`, Ext `.20`–`.21` | `198.51.100.0/27` | External Public Cloud |
