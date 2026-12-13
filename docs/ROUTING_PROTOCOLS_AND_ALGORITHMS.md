# National Core, Multi-Protocol Routing, Redistribution & Failover

> **Owner (Member 1 — Team Lead):** Ali Jahan Riashad (`242-15-846`) — [@alijahan365](https://github.com/alijahan365)  
> **Scope:** `Core-R1`, `HQ-R2` (base routing/ROAS), all 7 Regional POP Routers (`Dhaka-Uttara-R3` .. `Rangpur-POP-R11`), Two-Way Redistribution, `Link 5 AD-200` Failover & National NOC Web Portal UI (`packet-tracer/http-server/index.html`) *(NAT/PAT and ACLs live separately in Member 2's track)*.

---

## 1. Routing Algorithm Comparison (Implemented Live)

| Feature | **OSPF (Area 0)** | **RIPv2** | **EIGRP (AS 100)** |
|---|---|---|---|
| **Algorithm** | **Dijkstra Shortest Path First (SPF)** | **Bellman-Ford** | **DUAL (Diffusing Update Algorithm)** |
| **Class** | Link-State | Distance-Vector | Advanced Distance-Vector / Hybrid |
| **Metric** | Cost (`10^8 / Bandwidth`) | Hop Count (Max 15) | Composite (`Bandwidth + Delay`) |
| **Administrative Distance** | `110` | `120` | `90` (Internal) / `170` (External) |
| **Divisions Covered** | Data Center, Banani HQ, **Sylhet + Moulvibazar**, **Rajshahi + Bogura** | **Dhaka Uttara + Gazipur**, **Rangpur + Dinajpur** | **Chattogram + Port**, **Khulna + Jashore**, **Barishal + Payra** |

---

## 2. Two-Way Route Redistribution (`Core-R1`)

`Core-R1` (`router-id 1.1.1.1`) interconnects all three IGP domains plus the static Internet gateway (`Edge-ISP-R5` at `10.10.250.14`):

```cisco
router ospf 1
 router-id 1.1.1.1
 passive-interface GigabitEthernet0/0
 network 10.10.104.0 0.0.0.255 area 0
 network 10.10.250.0 0.0.0.3 area 0
 redistribute rip subnets
 redistribute eigrp 100 subnets
 default-information originate

router rip
 version 2
 no auto-summary
 passive-interface default
 no passive-interface GigabitEthernet0/2
 network 10.0.0.0
 redistribute ospf 1 metric 2
 redistribute eigrp 100 metric 2
 default-information originate

router eigrp 100
 no auto-summary
 network 10.10.250.8 0.0.0.3
 redistribute ospf 1 metric 10000 100 255 1 1500
 redistribute rip metric 10000 100 255 1 1500
```

Why every keyword matters:
1. **`subnets`** preserves all `/20`, `/21`, `/22`, `/24` networks when injecting RIP/EIGRP into OSPF.
2. **`passive-interface default` + `no passive-interface GigabitEthernet0/2`** stops RIPv2 from leaking across `10.0.0.0` onto OSPF, DC, and EIGRP interfaces.
3. **Seed metrics (`metric 2` in RIP, `10000 100 255 1 1500` in EIGRP)** are mandatory because redistributed routes default to unreachable (`infinity`) without explicit starting metrics.
4. **`default-information originate`** injects `0.0.0.0/0` into both OSPF and RIPv2; EIGRP routers (`Chattogram-R4`, `Khulna-POP-R9`, `Barishal-POP-R10`) hold primary static defaults (`AD 150`) upstream so internet traffic never loops during failover.

---

## 3. Loop-Free Redundant Failover (`Link 5: HQ-R2 <-> Chattogram-R4`, AD 200)

Running dynamic routing protocols across `Link 5` alongside `Core-R1` risks two-point mutual redistribution loops (`AD 110` vs `AD 170`). Instead:
- **Normal Operations:** Link 3 (`Core-R1 S0/0/0 <-> Chattogram-R4 S0/0/0`) carries all Chattogram, CTG Port, Khulna, Jashore, Barishal, and Payra Port traffic via **EIGRP (`AD 90`)**. All `AD 200` static routes remain hidden from the active RIB.
- **Link 3 Failure (`Core-R1 int s0/0/0 -> shutdown`):** EIGRP routes vanish; floating static **`AD 200`** routes on **`Core-R1`**, **`HQ-R2`**, and **`Chattogram-R4`** immediately activate symmetrically across **`Link 5` (`10.10.250.16/30`)**, keeping every southern division & `/24` sub-branch online through Banani HQ.
