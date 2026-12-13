import ipaddress
import xml.etree.ElementTree as ET
from pathlib import Path

from pkt_core.audit import sanitize_engine
from pkt_core.builder.lab import Lab, _det_uuid
from pkt_core.codec.container import decode

ROOT = Path(r"e:\University\Projects\CN Pro")
PT_DIR = ROOT / "packet-tracer"
CONFIGS_DIR = ROOT / "configs"

OUT_M1 = PT_DIR / "01_Ali_Jahan_Core_and_Routing.pkt"
OUT_M2 = PT_DIR / "02_Arafat_Islam_Security_and_Services.pkt"
OUT_M3 = PT_DIR / "03_Lauhe_Mafuj_Udoy_SubBranches_VLSM.pkt"
OUT_FINAL = PT_DIR / "04_Final_SkyNet_ISP_Complete.pkt"


def load_pt_html(filename):
    raw = (PT_DIR / "http-server" / filename).read_text(encoding="utf-8")
    return raw.replace("\u2014", "--").replace("\u2013", "-")


HTML_NOC = load_pt_html("index.html")
HTML_BDIX = load_pt_html("bdix-cache.html")
HTML_GGC = load_pt_html("ggc-cdn.html")
HTML_PUBLIC = load_pt_html("public-internet.html")

DNS_SERVER_IP = "10.10.104.11"
DHCP_SERVER_IP = "10.10.104.12"
SYSLOG_SERVER_IP = "10.10.104.13"

BANNER_M1 = "banner motd # [SkyNet ISP] Configured by Ali Jahan Riashad (ID: 242-15-846 | @alijahan365) | Role: National Core & Multi-Protocol Routing #"
BANNER_M2 = "banner motd # [SkyNet ISP] Configured by Arafat Islam (ID: 242-15-388 | @Ara-Fat-Islam) | Role: Edge PAT, ACL Security, HQ VLANs & DHCP/DNS Services #"
BANNER_M3 = "banner motd # [SkyNet ISP] Configured by Lauhe Mafuj Udoy (ID: 242-15-395 | @udoy395) | Role: Divisional POPs, /24 Sub-Branches, Client Wi-Fi CPE & VLSM #"


def add_zone_rect(lab, x1, y1, x2, y2, rgb, outline_hex, mem_addr, key):
    rects = lab.base.find("RECTANGLES")
    if rects is None:
        rects = ET.SubElement(lab.base, "RECTANGLES")
    r_uuid = "{%s}" % _det_uuid("rect", key)
    rect = ET.SubElement(rects, "RECTANGLE", {"uuid": r_uuid})
    ET.SubElement(rect, "TopLeftX").text = str(x1)
    ET.SubElement(rect, "TopLeftY").text = str(y1)
    ET.SubElement(rect, "BottomRightX").text = str(x2)
    ET.SubElement(rect, "BottomRightY").text = str(y2)
    col = ET.SubElement(rect, "Color")
    ET.SubElement(col, "Red").text = str(rgb[0])
    ET.SubElement(col, "Green").text = str(rgb[1])
    ET.SubElement(col, "Blue").text = str(rgb[2])
    filled = ET.SubElement(rect, "Filled", {"OUTLINECOLOR": outline_hex, "OUTLINED": "true"})
    filled.text = "1"
    ET.SubElement(rect, "RECTCLUSTERID").text = "1-1"
    ET.SubElement(rect, "MEM_ADDR").text = str(mem_addr)


def add_canvas_note(lab, x, y, text, z, mem_addr, key):
    pw = lab.base.find("PHYSICALWORKSPACE")
    notes = pw.find("NOTES")
    if notes is None:
        notes = ET.SubElement(pw, "NOTES")
    n_uuid = "{%s}" % _det_uuid("note", key)
    note = ET.SubElement(notes, "NOTE", {"uuid": n_uuid})
    ET.SubElement(note, "X").text = str(x)
    ET.SubElement(note, "Y").text = str(y)
    ET.SubElement(note, "Z").text = str(z)
    t_el = ET.SubElement(note, "TEXT", {"translate": "true"})
    t_el.text = text
    ET.SubElement(note, "NOTECLUSTERID").text = "1-1"
    ET.SubElement(note, "MEM_ADDR").text = str(mem_addr)


def set_profile_and_description(lab, profile_name, profile_email, stage_title, stage_desc):
    up = lab.base.find("USER_PROFILE")
    if up is not None:
        for tag, val in (
            ("NAME", profile_name),
            ("EMAIL", profile_email),
            ("ADDITIONAL_INFO", stage_desc),
        ):
            el = up.find(tag)
            if el is None:
                el = ET.SubElement(up, tag)
            el.text = val
    net = lab.base.find("NETWORK")
    if net is not None:
        desc = net.find("DESCRIPTION")
        if desc is None:
            desc = ET.SubElement(net, "DESCRIPTION")
        desc.text = f"{stage_title}\n\n{stage_desc}"


def set_static_nic(dev_el, ip, mask, gw, dns_ip=DNS_SERVER_IP):
    eng = dev_el.find("ENGINE")
    for port in dev_el.iter("PORT"):
        if port.findtext("TYPE") == "eCopperFastEthernet":
            for tag, val in (
                ("IP", ip),
                ("SUBNET", mask),
                ("PORT_GATEWAY", gw),
                ("PORT_DNS", dns_ip),
                ("PORT_DHCP_ENABLE", "false"),
            ):
                e = port.find(tag)
                if e is None:
                    e = ET.SubElement(port, tag)
                e.text = val
            break
    for tag, val in (("GATEWAY", gw), ("DEFAULT_GATEWAY", gw)):
        for node in eng.iter(tag):
            node.text = val
    dns_client = eng.find("DNS_CLIENT")
    if dns_client is None:
        dns_client = ET.SubElement(eng, "DNS_CLIENT")
    srv_ip = dns_client.find("SERVER_IP")
    if srv_ip is None:
        srv_ip = ET.SubElement(dns_client, "SERVER_IP")
    srv_ip.text = dns_ip
    for node in eng.iter("DHCP_ENABLED"):
        node.text = "0"


def set_dhcp_nic(dev_el):
    eng = dev_el.find("ENGINE")
    for port in dev_el.iter("PORT"):
        if port.findtext("TYPE") != "eCopperFastEthernet":
            continue
        pe = port.find("PORT_DHCP_ENABLE")
        if pe is None:
            pe = ET.SubElement(port, "PORT_DHCP_ENABLE")
        pe.text = "true"
        for tag in ("IP", "SUBNET", "PORT_GATEWAY", "PORT_DNS"):
            e = port.find(tag)
            if e is not None:
                e.text = ""
    dns_client = eng.find("DNS_CLIENT")
    if dns_client is not None and dns_client.find("SERVER_IP") is not None:
        dns_client.find("SERVER_IP").text = ""
    for node in eng.iter("DHCP_ENABLED"):
        node.text = "1"
    for node in eng.iter("GATEWAY"):
        node.text = ""


def clear_all_server_services(dev_el):
    eng = dev_el.find("ENGINE")
    sanitize_engine(eng)
    for tag in ("HTTP_SERVER", "HTTPS_SERVER", "DNS_SERVER", "TFTP_SERVER", "FTP_SERVER", "SYSLOG_SERVER", "EMAIL_SERVER"):
        sec = eng.find(tag)
        if sec is not None:
            en = sec.find("ENABLED")
            if en is not None:
                en.text = "0"
    dhcp_servers = eng.find("DHCP_SERVERS")
    if dhcp_servers is not None:
        assoc = dhcp_servers.find("ASSOCIATED_PORTS")
        if assoc is None:
            assoc = ET.SubElement(dhcp_servers, "ASSOCIATED_PORTS")
        for old in list(assoc):
            assoc.remove(old)
        ap = ET.SubElement(assoc, "ASSOCIATED_PORT")
        ET.SubElement(ap, "NAME").text = "FastEthernet0"
        ds = ET.SubElement(ap, "DHCP_SERVER")
        ET.SubElement(ds, "ENABLED").text = "0"
        ET.SubElement(ds, "POOLS")
        ET.SubElement(ds, "DHCP_RESERVATIONS")
    for db in eng.findall(".//NAMESERVER-DATABASE"):
        for rec in list(db):
            db.remove(rec)


def configure_dhcp_server(dev_el, pools_spec):
    eng = dev_el.find("ENGINE")
    dhcp_servers = eng.find("DHCP_SERVERS")
    assoc = dhcp_servers.find("ASSOCIATED_PORTS")
    for old in list(assoc):
        assoc.remove(old)
    ap = ET.SubElement(assoc, "ASSOCIATED_PORT")
    ET.SubElement(ap, "NAME").text = "FastEthernet0"
    ds = ET.SubElement(ap, "DHCP_SERVER")
    ET.SubElement(ds, "ENABLED").text = "1"
    pools_el = ET.SubElement(ds, "POOLS")
    ET.SubElement(ds, "DHCP_RESERVATIONS")
    for spec in pools_spec:
        p = ET.SubElement(pools_el, "POOL")
        for k, v in (
            ("NAME", spec["name"]),
            ("NETWORK", spec["network"]),
            ("MASK", spec["mask"]),
            ("DEFAULT_ROUTER", spec["gw"]),
            ("TFTP_ADDRESS", SYSLOG_SERVER_IP),
            ("START_IP", spec["start"]),
            ("END_IP", spec["end"]),
            ("DNS_SERVER", DNS_SERVER_IP),
            ("MAX_USERS", str(spec["max"])),
            ("DOMAIN_NAME", "skynet.isp"),
        ):
            ET.SubElement(p, k).text = v
        ET.SubElement(p, "DHCP_POOL_LEASES")
        ET.SubElement(p, "LEASE_TIME").text = "86400000"
        ET.SubElement(p, "WLC_ADDRESS").text = "0.0.0.0"


def configure_dns_server(dev_el, records):
    eng = dev_el.find("ENGINE")
    dns_el = eng.find("DNS_SERVER")
    dns_el.find("ENABLED").text = "1"
    db = dns_el.find("NAMESERVER-DATABASE")
    for r in list(db):
        db.remove(r)
    for name, ip in records:
        rec = ET.SubElement(db, "RESOURCE-RECORD")
        ET.SubElement(rec, "TYPE").text = "A-REC"
        ET.SubElement(rec, "NAME").text = name
        ET.SubElement(rec, "TTL").text = "86400"
        ET.SubElement(rec, "IPADDRESS").text = ip


def configure_http_server(dev_el, html_content):
    eng = dev_el.find("ENGINE")
    http_el = eng.find("HTTP_SERVER")
    http_el.find("ENABLED").text = "1"
    for f in eng.iter("FILE"):
        if f.findtext("NAME") == "http:":
            for child in f.iter("FILE"):
                if child.findtext("NAME") == "index.html":
                    fc = child.find("FILE_CONTENT")
                    if fc is not None:
                        txt = fc.find("TEXT")
                        if txt is not None:
                            txt.text = html_content


def enable_syslog_tftp(dev_el):
    eng = dev_el.find("ENGINE")
    for tag in ("SYSLOG_SERVER", "TFTP_SERVER"):
        sec = eng.find(tag)
        if sec is not None and sec.find("ENABLED") is not None:
            sec.find("ENABLED").text = "1"


def configure_wrt_bridge(dev_el, ssid, lan_ip, lan_mask="255.255.255.0"):
    eng = dev_el.find("ENGINE")
    sanitize_engine(eng)
    for port in eng.iter("PORT"):
        for tag in ("IP", "SUBNET", "PORT_GATEWAY", "PORT_DNS"):
            e = port.find(tag)
            if e is not None:
                e.text = ""
        if port.find("PORT_DHCP_ENABLE") is not None:
            port.find("PORT_DHCP_ENABLE").text = "false"
    for tag, val in (
        ("LAN_IP_ADDRESS", lan_ip),
        ("LAN_SUBNET_MASK", lan_mask),
        ("INTERNET_IP_ADDRESS", ""),
        ("INTERNET_SUBNET_MASK", ""),
        ("DEFAULT_GATEWAY", ""),
    ):
        el = eng.find(tag)
        if el is not None:
            el.text = val
    ds = eng.find("DHCP_SERVER")
    if ds is not None and ds.find("ENABLED") is not None:
        ds.find("ENABLED").text = "0"
    ws = eng.find("WIRELESS_SERVER")
    if ws is not None:
        wc = ws.find("WIRELESS_COMMON")
        if wc is not None:
            for tag, val in (("SSID", ssid), ("ENCRYPT_TYPE", "0"), ("AUTHEN_TYPE", "0")):
                if wc.find(tag) is not None:
                    wc.find(tag).text = val
    for p in eng.iter("PORT"):
        if p.findtext("TYPE") == "eAccessPointWirelessN":
            for k, v in (("SSID", ssid), ("ENCRYPT_TYPE", "0"), ("AUTHEN_TYPE", "0")):
                e = p.find(k)
                if e is not None:
                    e.text = v


def sync_router_ports(dev_el, ge_pairs=(), serial_pairs=()):
    ge_ports = [p for p in dev_el.iter("PORT") if p.findtext("TYPE") == "eCopperGigabitEthernet"]
    for idx, port in enumerate(ge_ports):
        if idx < len(ge_pairs):
            ip, mask = ge_pairs[idx]
            for tag, val in (("IP", ip), ("SUBNET", mask), ("POWER", "true")):
                el = port.find(tag)
                if el is None:
                    el = ET.SubElement(port, tag)
                el.text = val
    serial_ports = [p for p in dev_el.iter("PORT") if p.findtext("TYPE") == "eSmartSerial"]
    for idx, port in enumerate(serial_ports):
        if idx < len(serial_pairs) and serial_pairs[idx]:
            ip, mask = serial_pairs[idx]
            for tag, val in (("IP", ip), ("SUBNET", mask), ("POWER", "true")):
                el = port.find(tag)
                if el is None:
                    el = ET.SubElement(port, tag)
                el.text = val
        else:
            for tag, val in (("IP", ""), ("SUBNET", "")):
                el = port.find(tag)
                if el is not None:
                    el.text = val


def mirror_startup_in_place(dev_el):
    eng = dev_el.find("ENGINE")
    if eng is None:
        return
    sc = eng.find("STARTUPCONFIG")
    rc = eng.find("RUNNINGCONFIG")
    if sc is None or rc is None:
        return
    for ch in list(sc):
        sc.remove(ch)
    for line in rc.findall("LINE"):
        copy_line = ET.SubElement(sc, "LINE")
        copy_line.text = line.text


def expand_ios_lines(text):
    raw_lines = [line for line in text.strip().splitlines() if line.strip() and not line.strip().startswith("!")]
    expanded = []
    i = 0
    while i < len(raw_lines):
        line = raw_lines[i]
        s = line.strip()
        if s.lower().startswith("interface range fastethernet0/"):
            rng = s.split("/", 1)[1].strip()
            a_str, b_str = [x.strip() for x in rng.split("-")]
            a_num, b_num = int(a_str), int(b_str)
            body = []
            i += 1
            while i < len(raw_lines):
                nxt = raw_lines[i].strip()
                if (
                    nxt.startswith("interface ")
                    or nxt in ("end", "exit")
                    or nxt.startswith("ip default-gateway")
                    or nxt.startswith("vlan ")
                    or nxt.startswith("router ")
                    or nxt.startswith("hostname ")
                    or nxt.startswith("banner ")
                ):
                    break
                body.append(raw_lines[i])
                i += 1
            for pnum in range(a_num, b_num + 1):
                expanded.append(f"interface FastEthernet0/{pnum}")
                expanded.extend(body)
            continue
        expanded.append(line)
        i += 1
    return expanded


def make_access_sw_cfg(
    hostname,
    vlan_id,
    vlan_name,
    banner_line,
    trunk_uplink=False,
    max_mac=4,
    violation="restrict",
    gw=None,
    mgmt_ip=None,
    mgmt_mask=None,
):
    lines = [
        f"hostname {hostname}",
        banner_line,
        f"vlan {vlan_id}",
        f" name {vlan_name}",
        "exit",
        "interface GigabitEthernet0/1",
        " switchport mode trunk" if trunk_uplink else " switchport mode access",
        f" switchport trunk allowed vlan {vlan_id}" if trunk_uplink else f" switchport access vlan {vlan_id}",
        " no shutdown",
        "interface GigabitEthernet0/2",
        " switchport mode access",
        f" switchport access vlan {vlan_id}",
        " no shutdown",
        "interface range FastEthernet0/1 - 24",
        " switchport mode access",
        f" switchport access vlan {vlan_id}",
        " spanning-tree portfast",
        " switchport port-security",
        f" switchport port-security maximum {max_mac}",
        " switchport port-security mac-address sticky",
        f" switchport port-security violation {violation}",
        " no shutdown",
    ]
    if mgmt_ip and mgmt_mask and gw:
        lines.extend([
            f"interface Vlan{vlan_id}",
            f" ip address {mgmt_ip} {mgmt_mask}",
            " no shutdown",
            f"ip default-gateway {gw}",
        ])
    lines.append("end")
    return "\n".join(lines)


def write_cfg_file(folder, filename, header_comment, ios_text):
    target_dir = CONFIGS_DIR / folder
    target_dir.mkdir(parents=True, exist_ok=True)
    body = "\n".join(line.rstrip() for line in ios_text.strip().splitlines() if line.strip())
    content = f"! {header_comment}\n!\nenable\nconfigure terminal\n{body}\nwrite memory\n"
    (target_dir / filename).write_text(content, encoding="utf-8")


# =============================================================================
# IOS CONFIG DEFINITIONS (CLEANLY DIVIDED ACROSS MEMBER 1, 2 & 3)
# =============================================================================
CORE_M1_CFG = f"""
hostname Core-R1
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Data Center Server Farm (10.10.104.0/24)
 ip address 10.10.104.1 255.255.255.0
 no shutdown
interface GigabitEthernet0/1
 description Link 1 to HQ-R2 G0/0 (OSPF Area 0 - Banani)
 ip address 10.10.250.1 255.255.255.252
 no shutdown
interface GigabitEthernet0/2
 description Link 2 to Dhaka-Uttara-R3 G0/0 (RIPv2 North Spine)
 ip address 10.10.250.5 255.255.255.252
 no shutdown
interface Serial0/0/0
 description Link 3 to Chattogram-R4 S0/0/0 (EIGRP AS 100 South Spine)
 ip address 10.10.250.9 255.255.255.252
 clock rate 128000
 no shutdown
interface Serial0/0/1
 description Link 4 to Edge-ISP-R5 S0/0/0 (Static Default Internet Uplink)
 ip address 10.10.250.13 255.255.255.252
 clock rate 128000
 no shutdown
ip route 0.0.0.0 0.0.0.0 10.10.250.14
ip route 10.10.32.0 255.255.240.0 10.10.250.2 200
ip route 10.10.81.0 255.255.255.0 10.10.250.2 200
ip route 10.10.64.0 255.255.248.0 10.10.250.2 200
ip route 10.10.84.0 255.255.255.0 10.10.250.2 200
ip route 10.10.72.0 255.255.252.0 10.10.250.2 200
ip route 10.10.85.0 255.255.255.0 10.10.250.2 200
ip route 10.10.0.0 255.255.248.0 10.10.250.10 200
ip route 10.10.96.0 255.255.252.0 10.10.250.10 200
ip route 10.10.100.0 255.255.252.0 10.10.250.10 200
ip route 10.10.48.0 255.255.248.0 10.10.250.10 200
ip route 10.10.82.0 255.255.255.0 10.10.250.10 200
ip route 10.10.56.0 255.255.248.0 10.10.250.10 200
ip route 10.10.83.0 255.255.255.0 10.10.250.10 200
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
line con 0
 password cisco
 login
end
"""

CORE_VTY_ACL_M2 = """
access-list 20 permit 10.10.104.0 0.0.0.255
access-list 20 permit 10.10.96.0 0.0.3.255
access-list 20 deny any
line vty 0 4
 access-class 20 in
 password cisco
 login
end
"""

HQ_M1_CFG = f"""
hostname HQ-R2
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Link 1 to Core-R1 G0/1 (OSPF Area 0)
 ip address 10.10.250.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description 802.1Q ROAS Trunk to HQ-Core-SW1
 no ip address
 no shutdown
interface GigabitEthernet0/1.10
 encapsulation dot1Q 10
 ip address 10.10.0.1 255.255.248.0
 ip helper-address 10.10.104.12
interface GigabitEthernet0/1.20
 encapsulation dot1Q 20
 ip address 10.10.96.1 255.255.252.0
 ip helper-address 10.10.104.12
interface GigabitEthernet0/1.30
 encapsulation dot1Q 30
 ip address 10.10.100.1 255.255.252.0
 ip helper-address 10.10.104.12
interface GigabitEthernet0/2
 description Link 6 to Sylhet-POP-R7 G0/0 (OSPF Area 0)
 ip address 10.10.250.21 255.255.255.252
 no shutdown
interface Serial0/0/0
 description Link 5 Redundant Backup to Chattogram-R4 S0/0/1 (AD 200)
 ip address 10.10.250.17 255.255.255.252
 clock rate 128000
 no shutdown
interface Serial0/0/1
 description Link 7 to Rajshahi-POP-R8 S0/0/0 (OSPF Area 0)
 ip address 10.10.250.25 255.255.255.252
 clock rate 128000
 no shutdown
router ospf 1
 router-id 2.2.2.2
 passive-interface GigabitEthernet0/1.10
 passive-interface GigabitEthernet0/1.20
 passive-interface GigabitEthernet0/1.30
 network 10.10.0.0 0.0.7.255 area 0
 network 10.10.96.0 0.0.3.255 area 0
 network 10.10.100.0 0.0.3.255 area 0
 network 10.10.250.0 0.0.0.3 area 0
 network 10.10.250.20 0.0.0.3 area 0
 network 10.10.250.24 0.0.0.3 area 0
ip route 10.10.32.0 255.255.240.0 10.10.250.18 200
ip route 10.10.81.0 255.255.255.0 10.10.250.18 200
ip route 10.10.64.0 255.255.248.0 10.10.250.18 200
ip route 10.10.84.0 255.255.255.0 10.10.250.18 200
ip route 10.10.72.0 255.255.252.0 10.10.250.18 200
ip route 10.10.85.0 255.255.255.0 10.10.250.18 200
ip route 0.0.0.0 0.0.0.0 10.10.250.18 200
line con 0
 password cisco
 login
end
"""

HQ_ACL_M2 = """
ip access-list extended GUEST-ISOLATION
 permit udp 10.10.100.0 0.0.3.255 host 10.10.104.11 eq domain
 permit tcp 10.10.100.0 0.0.3.255 host 10.10.104.11 eq domain
 deny ip 10.10.100.0 0.0.3.255 10.10.0.0 0.0.255.255
 permit ip 10.10.100.0 0.0.3.255 any
interface GigabitEthernet0/1.30
 ip access-group GUEST-ISOLATION in
end
"""

UTTARA_CFG = f"""
hostname Dhaka-Uttara-R3
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Link 2 to Core-R1 G0/2 (RIPv2)
 ip address 10.10.250.6 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description Div 1 Dhaka Uttara POP (10.10.16.0/20)
 ip address 10.10.16.1 255.255.240.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/2
 description Sub 1 Gazipur Industrial Zone (10.10.80.0/24)
 ip address 10.10.80.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
interface Serial0/0/0
 description Link 8 to Rangpur-POP-R11 S0/0/0 (RIPv2)
 ip address 10.10.250.29 255.255.255.252
 clock rate 128000
 no shutdown
router rip
 version 2
 no auto-summary
 passive-interface default
 no passive-interface GigabitEthernet0/0
 no passive-interface Serial0/0/0
 network 10.0.0.0
end
"""

CTG_CFG = f"""
hostname Chattogram-R4
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Link 9 to Khulna-POP-R9 G0/0 (EIGRP AS 100)
 ip address 10.10.250.33 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description Div 2 Chattogram POP (10.10.32.0/20)
 ip address 10.10.32.1 255.255.240.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/2
 description Sub 2 CTG Port Zone (10.10.81.0/24)
 ip address 10.10.81.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
interface Serial0/0/0
 description Link 3 Primary to Core-R1 S0/0/0 (EIGRP AS 100)
 ip address 10.10.250.10 255.255.255.252
 no shutdown
interface Serial0/0/1
 description Link 5 Backup to HQ-R2 S0/0/0 (AD 200 Failover)
 ip address 10.10.250.18 255.255.255.252
 no shutdown
router eigrp 100
 no auto-summary
 passive-interface GigabitEthernet0/1
 passive-interface GigabitEthernet0/2
 network 10.10.32.0 0.0.15.255
 network 10.10.81.0 0.0.0.255
 network 10.10.250.8 0.0.0.3
 network 10.10.250.32 0.0.0.3
ip route 0.0.0.0 0.0.0.0 10.10.250.9 150
ip route 0.0.0.0 0.0.0.0 10.10.250.17 200
ip route 10.10.0.0 255.255.248.0 10.10.250.17 200
ip route 10.10.96.0 255.255.252.0 10.10.250.17 200
ip route 10.10.100.0 255.255.252.0 10.10.250.17 200
ip route 10.10.104.0 255.255.255.0 10.10.250.17 200
ip route 10.10.48.0 255.255.248.0 10.10.250.17 200
ip route 10.10.82.0 255.255.255.0 10.10.250.17 200
ip route 10.10.56.0 255.255.248.0 10.10.250.17 200
ip route 10.10.83.0 255.255.255.0 10.10.250.17 200
ip route 10.10.16.0 255.255.240.0 10.10.250.17 200
ip route 10.10.80.0 255.255.255.0 10.10.250.17 200
ip route 10.10.76.0 255.255.252.0 10.10.250.17 200
ip route 10.10.86.0 255.255.255.0 10.10.250.17 200
end
"""

SYLHET_CFG = f"""
hostname Sylhet-POP-R7
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Link 6 to HQ-R2 G0/2 (OSPF Area 0)
 ip address 10.10.250.22 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description Div 3 Sylhet POP (10.10.48.0/21)
 ip address 10.10.48.1 255.255.248.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/2
 description Sub 3 Moulvibazar Tech Park (10.10.82.0/24)
 ip address 10.10.82.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
router ospf 1
 router-id 7.7.7.7
 passive-interface GigabitEthernet0/1
 passive-interface GigabitEthernet0/2
 network 10.10.250.20 0.0.0.3 area 0
 network 10.10.48.0 0.0.7.255 area 0
 network 10.10.82.0 0.0.0.255 area 0
end
"""

RAJSHAHI_CFG = f"""
hostname Rajshahi-POP-R8
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface Serial0/0/0
 description Link 7 from HQ-R2 S0/0/1 (OSPF Area 0)
 ip address 10.10.250.26 255.255.255.252
 no shutdown
interface GigabitEthernet0/0
 description Div 4 Rajshahi POP (10.10.56.0/21)
 ip address 10.10.56.1 255.255.248.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/1
 description Sub 4 Bogura Agro & SME (10.10.83.0/24)
 ip address 10.10.83.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
router ospf 1
 router-id 8.8.8.8
 passive-interface GigabitEthernet0/0
 passive-interface GigabitEthernet0/1
 network 10.10.250.24 0.0.0.3 area 0
 network 10.10.56.0 0.0.7.255 area 0
 network 10.10.83.0 0.0.0.255 area 0
end
"""

KHULNA_CFG = f"""
hostname Khulna-POP-R9
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface GigabitEthernet0/0
 description Link 9 from Chattogram-R4 G0/0 (EIGRP AS 100)
 ip address 10.10.250.34 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description Div 5 Khulna POP (10.10.64.0/21)
 ip address 10.10.64.1 255.255.248.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/2
 description Sub 5 Jashore IT Park (10.10.84.0/24)
 ip address 10.10.84.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
interface Serial0/0/0
 description Link 10 to Barishal-POP-R10 S0/0/0 (EIGRP AS 100)
 ip address 10.10.250.37 255.255.255.252
 clock rate 128000
 no shutdown
router eigrp 100
 no auto-summary
 passive-interface GigabitEthernet0/1
 passive-interface GigabitEthernet0/2
 network 10.10.64.0 0.0.7.255
 network 10.10.84.0 0.0.0.255
 network 10.10.250.32 0.0.0.3
 network 10.10.250.36 0.0.0.3
ip route 0.0.0.0 0.0.0.0 10.10.250.33 150
end
"""

BARISHAL_CFG = f"""
hostname Barishal-POP-R10
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface Serial0/0/0
 description Link 10 from Khulna-POP-R9 S0/0/0 (EIGRP AS 100)
 ip address 10.10.250.38 255.255.255.252
 no shutdown
interface GigabitEthernet0/0
 description Div 6 Barishal POP (10.10.72.0/22)
 ip address 10.10.72.1 255.255.252.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/1
 description Sub 6 Payra Port Zone (10.10.85.0/24)
 ip address 10.10.85.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
router eigrp 100
 no auto-summary
 passive-interface GigabitEthernet0/0
 passive-interface GigabitEthernet0/1
 network 10.10.72.0 0.0.3.255
 network 10.10.85.0 0.0.0.255
 network 10.10.250.36 0.0.0.3
ip route 0.0.0.0 0.0.0.0 10.10.250.37 150
end
"""

RANGPUR_CFG = f"""
hostname Rangpur-POP-R11
no ip domain-lookup
enable secret cisco123
{BANNER_M1}
interface Serial0/0/0
 description Link 8 from Dhaka-Uttara-R3 S0/0/0 (RIPv2)
 ip address 10.10.250.30 255.255.255.252
 no shutdown
interface GigabitEthernet0/0
 description Div 7 Rangpur POP (10.10.76.0/22)
 ip address 10.10.76.1 255.255.252.0
 ip helper-address 10.10.104.12
 no shutdown
interface GigabitEthernet0/1
 description Sub 7 Dinajpur IT Hub (10.10.86.0/24)
 ip address 10.10.86.1 255.255.255.0
 ip helper-address 10.10.104.12
 no shutdown
router rip
 version 2
 no auto-summary
 passive-interface default
 no passive-interface Serial0/0/0
 network 10.0.0.0
end
"""

EDGE_CFG = f"""
hostname Edge-ISP-R5
no ip domain-lookup
enable secret cisco123
{BANNER_M2}
interface Serial0/0/0
 description Link 4 from Core-R1 S0/0/1
 ip address 10.10.250.14 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/0
 description Public WAN to BDIX-Cloud-R6
 ip address 203.0.113.1 255.255.255.252
 ip nat outside
 no shutdown
ip route 10.10.0.0 255.255.0.0 10.10.250.13
ip route 0.0.0.0 0.0.0.0 203.0.113.2
access-list 10 permit 10.10.0.0 0.0.255.255
ip nat inside source list 10 interface GigabitEthernet0/0 overload
end
"""

BDIX_CFG = f"""
hostname BDIX-Cloud-R6
no ip domain-lookup
enable secret cisco123
{BANNER_M2}
interface GigabitEthernet0/0
 description Upstream WAN from Edge-ISP-R5
 ip address 203.0.113.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description Public Internet, BDIX & GGC CDN Cloud (198.51.100.0/27)
 ip address 198.51.100.1 255.255.255.224
 no shutdown
ip route 0.0.0.0 0.0.0.0 203.0.113.1
end
"""

HQ_CORE_SW_CFG = f"""
hostname HQ-Core-SW1
{BANNER_M2}
vlan 10
 name HQ_ADMIN
vlan 20
 name HQ_NOC_ENG
vlan 30
 name HQ_GUEST
exit
interface GigabitEthernet0/1
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
 no shutdown
interface GigabitEthernet0/2
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
 no shutdown
interface FastEthernet0/23
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
 no shutdown
interface FastEthernet0/24
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
 no shutdown
interface Vlan20
 ip address 10.10.96.2 255.255.252.0
 no shutdown
ip default-gateway 10.10.96.1
end
"""

PUB_SW_CFG = f"""
hostname Public-Cloud-SW1
{BANNER_M2}
interface range FastEthernet0/1 - 24
 spanning-tree portfast
 no shutdown
end
"""


def merge_ios_patch(base_cfg, patch_cfg):
    base_lines = [l for l in expand_ios_lines(base_cfg) if l.strip().lower() != "end"]
    patch_lines = expand_ios_lines(patch_cfg)
    return base_lines + patch_lines


def build_stage(stage: int, out_path: Path):
    lab = Lab()
    lab.prune_seed_devices()

    cmd_logs = lab.base.find("COMMAND_LOGS")
    if cmd_logs is not None:
        for ch in list(cmd_logs):
            cmd_logs.remove(ch)

    for container in (lab.base.find("RECTANGLES"), lab.base.find("PHYSICALWORKSPACE/NOTES")):
        if container is not None:
            for ch in list(container):
                container.remove(ch)

    # =========================================================================
    # TRACK METADATA, PROFILE & COLORED ARCHITECTURAL BLOCKS
    # =========================================================================
    # Track 1: Member 1 Individual | Track 2: Member 2 Individual | Track 3: Member 3 Individual | Track 4: Final Team Integration
    has_dc = stage in (2, 3, 4)
    has_edge_hq = stage in (2, 4)
    has_subbranches = stage in (3, 4)
    apply_acls = stage in (2, 4)

    track_meta = {
        1: (
            "Ali Jahan Riashad (242-15-846)",
            "https://github.com/alijahan365",
            "SkyNet ISP -- National Core & Multi-Protocol Routing (Ali Jahan Riashad)",
            (
                "Member 1: Ali Jahan Riashad (ID: 242-15-846 | GitHub: @alijahan365)\n"
                "Module: National Core, HQ & 7 Divisional Backbone Routing\n"
                "Deliverables:\n"
                "- Core-R1 (Motijheel IX Core), HQ-R2 (Banani HQ), and 7 Divisional POP Routers (Dhaka-Uttara-R3, Chattogram-R4, Sylhet-POP-R7, Rajshahi-POP-R8, Khulna-POP-R9, Barishal-POP-R10, Rangpur-POP-R11)\n"
                "- Multi-Protocol Routing: OSPF Area 0, EIGRP AS 100, RIPv2 (passive-interface default), Static Default Route & Two-Way Route Redistribution on Core-R1\n"
                "- Redundant Link 5 Floating Static AD-200 Backup between HQ-R2 and Chattogram-R4 (no NAT/PAT or ACLs in this module)\n"
                "- National NOC Operations Web Portal UI (packet-tracer/http-server/index.html for noc.skynet.isp)"
            ),
            (
                "SkyNet ISP -- Core Backbone & Multi-Protocol Routing\n"
                "Owner: Ali Jahan Riashad (ID: 242-15-846 | @alijahan365)\n"
                "OSPF Area 0 + EIGRP AS 100 + RIPv2 + Two-Way Redistribution\n"
                "Static Default Route + Link 5 AD-200 Failover | 10.10.0.0/16"
            ),
            (
                "INDIVIDUAL MODULE (MEMBER 1 -- CLI BANNER MOTD):\n"
                "Developer: Ali Jahan Riashad (242-15-846 | @alijahan365)\n"
                "Devices: Core-R1, HQ-R2 & 7 Divisional POP Routers\n"
                "Scope: OSPF A0, EIGRP 100, RIPv2, Redistribution, AD-200"
            ),
            (
                "BACKBONE ROUTING VERIFICATION:\n"
                "1) Core-R1: show ip route | show ip protocols\n"
                "2) Core-R1: show ip ospf neighbor | show ip eigrp neighbors\n"
                "3) Cut Link 3 (S0/0/0) -> Link 5 AD-200 Backup Active"
            ),
        ),
        2: (
            "Arafat Islam (242-15-388)",
            "https://github.com/Ara-Fat-Islam",
            "SkyNet ISP -- Edge PAT, HQ Security & Central Services (Arafat Islam)",
            (
                "Member 2: Arafat Islam (ID: 242-15-388 | GitHub: @Ara-Fat-Islam)\n"
                "Module: Edge PAT/NAT, Security ACLs, HQ VLANs & Central Network Services\n"
                "Deliverables:\n"
                "- Edge-ISP-R5 (PAT / NAT Overload 10.10.0.0/16 -> 203.0.113.1) & BDIX-Cloud-R6 Public Gateway\n"
                "- Security Policies: Extended ACL GUEST-ISOLATION (HQ-R2 G0/1.30), Standard VTY ACL 20 (Core-R1) & Sticky Switch Port Security\n"
                "- Banani HQ 802.1Q Switches (HQ-Core-SW1, VLAN 10 Admin / VLAN 20 NOC / VLAN 30 Guest), DC-Core-SW1 & Public-Cloud-SW1\n"
                "- Central DHCP (18 Pools + DNS Option), Core-DNS-SRV (10.10.104.11), Syslog-TFTP-SRV & Peering/Cloud HTTP Portals (bdix, ggc, cloud)"
            ),
            (
                "SkyNet ISP -- Edge PAT, HQ Security & Central Services\n"
                "Owner: Arafat Islam (ID: 242-15-388 | @Ara-Fat-Islam)\n"
                "Edge PAT (10.10.0.0/16 -> 203.0.113.1) + BDIX/GGC Cloud\n"
                "HQ VLAN 10/20/30 + GUEST-ISOLATION ACL + Central DHCP & DNS"
            ),
            (
                "INDIVIDUAL MODULE (MEMBER 2 -- CLI BANNER MOTD):\n"
                "Developer: Arafat Islam (242-15-388 | @Ara-Fat-Islam)\n"
                "Devices: Edge-ISP-R5, BDIX-Cloud-R6, HQ/DC/Cloud Switches\n"
                "Scope: PAT Overload, ACLs, PortSec, DHCP, DNS, BDIX/GGC/Cloud"
            ),
            (
                "NOC SERVICES & WEB PORTALS (PC BROWSER):\n"
                "1) http://noc.skynet.isp  |  http://bdix.skynet.isp\n"
                "2) http://ggc.skynet.isp  |  http://cloud.internet.org\n"
                "3) DHCP + DNS 10.10.104.11 | Guest ACL | PAT Translations"
            ),
        ),
        3: (
            "Lauhe Mafuj Udoy (242-15-395)",
            "https://github.com/udoy395",
            "SkyNet ISP -- Divisional POPs, /24 Sub-Branches, Client CPE & VLSM (Lauhe Mafuj Udoy)",
            (
                "Member 3: Lauhe Mafuj Udoy (ID: 242-15-395 | GitHub: @udoy395)\n"
                "Module: Divisional POP Switching, /24 Sub-Branches, Last-Mile Client CPE & Scalable VLSM\n"
                "Deliverables:\n"
                "- 7 Divisional POP Access Switches (/20-/22 Subnets across Dhaka Uttara, Chattogram, Sylhet, Rajshahi, Khulna, Barishal & Rangpur)\n"
                "- 7 Regional /24 Sub-Branch Switches (Gazipur .80.0, CTG Port .81.0, Moulvibazar .82.0, Bogura .83.0, Jashore .84.0, Payra .85.0, Dinajpur .86.0)\n"
                "- 7 Last-Mile Client Wi-Fi CPE Routers (Linksys-WRT300N in Bridge Mode) + 21 POP/Sub-Branch Clients via Central DHCP & DNS\n"
                "- Zero-Overlap 10.10.0.0/16 VLSM Addressing Architecture & Color-Coded Canvas Zoning"
            ),
            (
                "SkyNet ISP -- Sub-Branches, Client Wi-Fi CPE & VLSM\n"
                "Owner: Lauhe Mafuj Udoy (ID: 242-15-395 | @udoy395)\n"
                "7 Divisional POP Switches (/20-/22) + 7 Sub-Branches (/24)\n"
                "7 Linksys-WRT300N Bridge CPEs + Zero-Overlap 10.10.0.0/16 VLSM"
            ),
            (
                "INDIVIDUAL MODULE (MEMBER 3 -- CLI BANNER MOTD):\n"
                "Developer: Lauhe Mafuj Udoy (242-15-395 | @udoy395)\n"
                "Devices: 7 POP Switches, 7 /24 Switches, 7 Client Wi-Fi CPEs\n"
                "Scope: 10.10.0.0/16 VLSM, Last-Mile CPE & Regional Integration"
            ),
            (
                "SUB-BRANCH & CPE ENDPOINT VERIFICATION:\n"
                "1) Any POP/Sub-Branch Client -> IP Config -> DHCP\n"
                "2) Verify /20-/24 IP, Gateway .1 & DNS 10.10.104.11\n"
                "3) Web Browser -> http://noc.skynet.isp (Central NOC)"
            ),
        ),
        4: (
            "Ali Jahan, Arafat Islam & Lauhe Mafuj Udoy",
            "https://github.com/alijahan365/SkyNet-ISP",
            "SkyNet ISP: Multi-Protocol Enterprise Backbone Network (Integrated Team Topology)",
            (
                "1) Ali Jahan Riashad (ID: 242-15-846 | @alijahan365) -- Core-R1, HQ-R2, 7 Divisional POP Routers (OSPF/EIGRP/RIPv2/Redistribution/Failover) & NOC Web Portal (index.html)\n"
                "2) Arafat Islam (ID: 242-15-388 | @Ara-Fat-Islam) -- Edge-ISP-R5 PAT, BDIX-Cloud-R6, Extended & VTY ACLs, HQ/DC Switches, DHCP/DNS & BDIX/GGC/Cloud Portals\n"
                "3) Lauhe Mafuj Udoy (ID: 242-15-395 | @udoy395) -- 7 Divisional POP Switches, 7 /24 Sub-Branch Switches, 7 Client Wi-Fi CPEs, 10.10.0.0/16 VLSM & Final Integration"
            ),
            (
                "SkyNet ISP: Multi-Protocol Enterprise Backbone Network\n"
                "3-Tier ISP: National Core + 7 Divisions (/20-/22) + 7 /24 Sub-Branches\n"
                "OSPF Area 0 + EIGRP AS 100 + RIPv2 + Two-Way Redistribution + Edge PAT\n"
                "Central DHCP (18 Pools), DNS (4 Domains), Extended ACL & AD-200 Backup"
            ),
            (
                "PROJECT TEAM (CLI BANNER MOTD IN EVERY DEVICE):\n"
                "1) Ali Jahan Riashad (242-15-846 | @alijahan365) -- Core, HQ & 7 POPs\n"
                "2) Arafat Islam (242-15-388 | @Ara-Fat-Islam) -- Edge PAT, ACLs & Services\n"
                "3) Lauhe Mafuj Udoy (242-15-395 | @udoy395) -- /24 Sub-Branches, CPE & VLSM"
            ),
            (
                "NOC SERVICES & WEB PORTALS (PC BROWSER):\n"
                "1) http://noc.skynet.isp  |  http://bdix.skynet.isp\n"
                "2) http://ggc.skynet.isp  |  http://cloud.internet.org\n"
                "3) DHCP + DNS 10.10.104.11 | Guest ACL | Cut Link 3 -> AD-200"
            ),
        ),
    }

    p_name, p_email, s_title, s_desc, hdr_left, hdr_mid, hdr_right = track_meta[stage]
    set_profile_and_description(lab, p_name, p_email, s_title, s_desc)

    zones = [
        # Row 0: Header Banner
        (60, 20, 4140, 155, (238, 244, 255), "#1d4ed8", "header"),
        # Row 1: Core
        (1520, 215, 2260, 650, (219, 234, 254), "#0052cc", "tier1_core"),
        # Row 2: Div 3 Sylhet, Tier 1 Banani HQ, Div 2 Chattogram, Div 1 Dhaka Uttara
        (60, 845, 760, 1735, (204, 251, 241), "#0f766e", "div_sylhet"),
        (910, 845, 1990, 1735, (224, 231, 255), "#4338ca", "tier1_hq"),
        (2150, 845, 2990, 1735, (209, 250, 229), "#059669", "div_chattogram"),
        (3160, 845, 4140, 1735, (243, 232, 255), "#7c3aed", "div_uttara"),
        # Row 3: Div 4 Rajshahi, Div 5 Khulna, Div 6 Barishal, Div 7 Rangpur
        (60, 1885, 920, 2720, (224, 242, 254), "#0284c7", "div_rajshahi"),
        (1080, 1885, 1980, 2720, (220, 252, 231), "#16a34a", "div_khulna"),
        (2150, 1885, 2990, 2720, (254, 249, 195), "#ca8a04", "div_barishal"),
        (3160, 1885, 4140, 2720, (250, 232, 255), "#9333ea", "div_rangpur"),
    ]
    if has_dc:
        zones.append((60, 195, 1240, 710, (224, 247, 239), "#047857", "tier1_dc"))
    if has_edge_hq:
        zones.extend([
            (2560, 195, 4140, 710, (254, 243, 199), "#d97706", "tier1_edge"),
            (3160, 260, 4115, 695, (255, 251, 235), "#b45309", "sub_public_cloud"),
            (930, 1200, 1270, 1715, (239, 246, 255), "#2563eb", "sub_hq_v10"),
            (1285, 1200, 1615, 1715, (236, 253, 245), "#059669", "sub_hq_v20"),
            (1630, 1200, 1970, 1715, (254, 242, 242), "#dc2626", "sub_hq_v30"),
        ])
    if has_subbranches:
        zones.extend([
            (340, 1140, 740, 1715, (236, 253, 245), "#0f766e", "sub_moulvibazar"),
            (2530, 1140, 2970, 1715, (236, 253, 245), "#047857", "sub_ctg_port"),
            (3600, 1140, 4115, 1715, (250, 245, 255), "#9333ea", "sub_gazipur"),
            (440, 2125, 900, 2700, (239, 246, 255), "#0369a1", "sub_bogura"),
            (1480, 2125, 1960, 2700, (236, 253, 245), "#15803d", "sub_jashore"),
            (2530, 2125, 2970, 2700, (254, 252, 232), "#a16207", "sub_payra"),
            (3600, 2125, 4115, 2700, (250, 245, 255), "#7e22ce", "sub_dinajpur"),
        ])

    for idx, (x1, y1, x2, y2, rgb, out_hex, key) in enumerate(zones):
        add_zone_rect(lab, x1, y1, x2, y2, rgb, out_hex, 310000000 + idx * 128, key)

    # Canvas Header & Routing Notes (clean, zero clipping across all tracks)
    hq_hdr_line = (
        "[TIER 1: BANANI HQ] HQ-R2 | OSPF Area 0 + 802.1Q ROAS (G0/1) + ACL GUEST-ISOLATION\nG0/0: .250.2 | G0/2: .250.21 | S0/0/0: .250.17 (Backup) | S0/0/1: .250.25 (Rajshahi)"
        if apply_acls
        else "[TIER 1: BANANI HQ] HQ-R2 | OSPF Area 0 + 802.1Q ROAS Ready + Link 5 AD-200 Backup\nG0/0: .250.2 | G0/2: .250.21 | S0/0/0: .250.17 (Backup) | S0/0/1: .250.25 (Rajshahi)"
    )
    notes = [
        (85, 32, hdr_left, "title_main"),
        (1490, 32, hdr_mid, "title_member"),
        (2920, 32, hdr_right, "title_verify"),

        (1545, 232, "[TIER 1: CORE] MOTIJEEL NATIONAL IX (Core-R1 | RID 1.1.1.1)\nTwo-Way Redistribution: OSPF Area 0 <-> RIPv2 <-> EIGRP AS 100\nStatic Default -> 10.10.250.14 | Link 5 Failover AD-200", "core_hdr"),
        (1195, 760, "Link 1 [OSPF Area 0]: 10.10.250.0/30\nCore G0/1 (.1) <-> HQ G0/0 (.2)", "lnk_1"),
        (2060, 760, "Link 3 [EIGRP AS 100]: 10.10.250.8/30\nCore S0/0/0 (.9 DCE) <-> CTG S0/0/0 (.10)", "lnk_3"),
        (3010, 760, "Link 2 [RIPv2]: 10.10.250.4/30\nCore G0/2 (.5) <-> Uttara G0/0 (.6)", "lnk_2"),

        (80, 860, "[DIV 3: SYLHET] OSPF A0\n10.10.48.0/21 (2,046 Hosts)\nGW: .48.1 | Sub: .82.0/24", "syl_hdr"),
        (772, 935, "Link 6 [OSPF A0]\n10.10.250.20/30\nHQ G0/2 (.21) <-> .22", "lnk_6"),
        (930, 860, hq_hdr_line, "hq_hdr"),
        (2005, 935, "Link 5 [Backup AD-200]\n10.10.250.16/30\nHQ S0/0/0 (.17 DCE)\n<-> CTG S0/0/1 (.18)", "lnk_5"),

        (2170, 860, "[DIV 2: CHATTOGRAM] EIGRP AS 100\n10.10.32.0/20 (4,094 Hosts) | Sub: .81.0/24\nS0/0/0 .10 | S0/0/1 .18 | Khulna G0/0 .33", "ctg_hdr"),
        (3180, 860, "[DIV 1: DHAKA UTTARA] RIPv2 (Bellman-Ford)\n10.10.16.0/20 (4,094 Hosts) | Sub: .80.0/24\nCore G0/0 .6 | Gazipur .80.1 | Rangpur S0/0/0 .29", "ut_hdr"),

        (640, 1790, "Link 7 [OSPF Area 0]: 10.10.250.24/30 | HQ S0/0/1 (.25 DCE) <-> Rajshahi S0/0/0 (.26)", "lnk_7"),
        (1780, 1790, "Link 9 [EIGRP AS 100]: 10.10.250.32/30 | CTG G0/0 (.33) <-> Khulna G0/0 (.34)", "lnk_9"),
        (3410, 1790, "Link 8 [RIPv2]: 10.10.250.28/30 | Uttara S0/0/0 (.29 DCE) <-> Rangpur S0/0/0 (.30)", "lnk_8"),

        (80, 1900, "[DIV 4: RAJSHAHI] OSPF A0\n10.10.56.0/21 (2,046 Hosts)\nGW .56.1 | Sub .83.0/24", "raj_hdr"),
        (1100, 1900, "[DIV 5: KHULNA] EIGRP 100\n10.10.64.0/21 (2,046 Hosts)\nGW .64.1 | Sub .84.0/24", "khl_hdr"),
        (1995, 1955, "Link 10 [EIGRP]\n10.10.250.36/30\nKhl (.37)<->(.38)", "lnk_10"),
        (2170, 1900, "[DIV 6: BARISHAL] EIGRP 100\n10.10.72.0/22 (1,022 Hosts)\nGW .72.1 | Sub .85.0/24", "bar_hdr"),
        (3180, 1900, "[DIV 7: RANGPUR] RIPv2\n10.10.76.0/22 (1,022 Hosts)\nGW .76.1 | Sub .86.0/24", "rng_hdr"),
    ]

    if has_dc:
        dns_sublabel = "4 Domain A-RECs" if has_edge_hq else "noc.skynet.isp"
        notes.extend([
            (85, 208, "[TIER 1: DATA CENTER] NOC SERVER FARM (VLAN 100) -- Passive OSPF A0\nSubnet: 10.10.104.0/24 (254 Hosts) | GW: .104.1 | SW Mgmt: .2 | DNS: .104.11", "dc_hdr"),
            (110, 286, "Web: .104.10\nnoc.skynet.isp", "dc_web"),
            (295, 286, f"DNS: .104.11\n{dns_sublabel}", "dc_dns"),
            (480, 286, "DHCP: .104.12\n18 Remote Pools", "dc_dhcp"),
            (665, 286, "Syslog/TFTP\n.104.13", "dc_sys"),
            (865, 302, "PC1: .104.20", "dc_p1"),
            (1045, 302, "PC2: .104.21", "dc_p2"),
            (415, 618, "DC-Core-SW1 | Mgmt: 10.10.104.2/24 | Sticky PortSec Max 3", "dc_sw_n"),
            (1260, 390, "DC Uplink\n10.10.104.0/24\nCore G0/0: .1", "lnk_dc"),
        ])

    if has_edge_hq:
        notes.extend([
            (2290, 370, "Link 4 [Static/Default]\n10.10.250.12/30\nCore S0/0/1 (.13 DCE)\n<-> Edge S0/0/0 (.14)", "lnk_4"),
            (2580, 208, "[TIER 1: EDGE IIG] PAT OVERLOAD & PUBLIC CLOUD\nNAT: 10.10.0.0/16 -> 203.0.113.1 | Default -> .2", "edge_hdr"),
            (2585, 515, "PAT Inside: S0/0/0 (.250.14)\nPAT Outside: G0/0 (203.0.113.1)", "edge_pat"),
            (2790, 375, "Public WAN\n203.0.113.0/30\n(.1 <-> .2)", "wan_pub"),
            (2940, 515, "G0/0: 203.0.113.2\nG0/1: 198.51.100.1", "bdix_n"),
            (3180, 268, "BDIX, GGC & PUBLIC CLOUD (198.51.100.0/27, GW .1)", "cloud_hdr"),
            (3240, 297, "cloud.internet.org\n198.51.100.10", "cl_web"),
            (3580, 297, "bdix.skynet.isp\n198.51.100.11", "cl_bdix"),
            (3920, 297, "ggc.skynet.isp\n198.51.100.12", "cl_ggc"),
            (3405, 665, "Ext PC1: .100.20", "cl_p1"),
            (3745, 665, "Ext PC2: .100.21", "cl_p2"),
            (945, 1206, "VLAN 10: Admin\n10.10.0.0/21 (2,046 Hosts)\nGW .1 | PortSec Shutdown", "hq_v10"),
            (1300, 1206, "VLAN 20: NOC Eng\n10.10.96.0/22 (1,022 Hosts)\nGW .1 | Core SW Mgmt .2", "hq_v20"),
            (1645, 1206, "VLAN 30: Guest Wi-Fi\n10.10.100.0/22 (1,022 Hosts)\nGW .1 | Extended ACL", "hq_v30"),
        ])

    if has_subbranches:
        notes.extend([
            (355, 1152, "[SUB 3: MOULVIBAZAR]\n10.10.82.0/24 (254 Hosts)\nGW .82.1 | CPE WiFi .3", "sub3_n"),
            (2545, 1152, "[SUB 2: CTG PORT ZONE]\n10.10.81.0/24 (254 Hosts)\nGW .81.1 | CPE WiFi .3", "sub2_n"),
            (3615, 1152, "[SUB 1: GAZIPUR IND.]\n10.10.80.0/24 (254 Hosts)\nGW .80.1 | CPE WiFi .3", "sub1_n"),
            (455, 2138, "[SUB 4: BOGURA AGRO SME]\n10.10.83.0/24 (254 Hosts)\nGW .83.1 | CPE WiFi .3", "sub4_n"),
            (1495, 2138, "[SUB 5: JASHORE IT PARK]\n10.10.84.0/24 (254 Hosts)\nGW .84.1 | CPE WiFi .3", "sub5_n"),
            (2545, 2138, "[SUB 6: PAYRA PORT ZONE]\n10.10.85.0/24 (254 Hosts)\nGW .85.1 | CPE WiFi .3", "sub6_n"),
            (3615, 2138, "[SUB 7: DINAJPUR IT HUB]\n10.10.86.0/24 (254 Hosts)\nGW .86.1 | CPE WiFi .3", "sub7_n"),
        ])

    for idx, (nx, ny, ntxt, key) in enumerate(notes):
        add_canvas_note(lab, nx, ny, ntxt, 40000 + idx, 320000000 + idx * 128, key)

    # =========================================================================
    # MEMBER 1 ROUTERS: 9 CORE & DIVISIONAL ROUTERS (NO NAT/ACL IN BASE TRACK)
    # =========================================================================
    core_lines = merge_ios_patch(CORE_M1_CFG, CORE_VTY_ACL_M2) if apply_acls else expand_ios_lines(CORE_M1_CFG)
    hq_lines = merge_ios_patch(HQ_M1_CFG, HQ_ACL_M2) if apply_acls else expand_ios_lines(HQ_M1_CFG)

    core_r1 = lab.add_device("2911", "Core-R1", x=1890, y=450, ios_config=core_lines, install="HWIC-2T")
    sync_router_ports(
        lab._els[core_r1],
        ge_pairs=[("10.10.104.1", "255.255.255.0"), ("10.10.250.1", "255.255.255.252"), ("10.10.250.5", "255.255.255.252")],
        serial_pairs=[("10.10.250.9", "255.255.255.252"), ("10.10.250.13", "255.255.255.252")],
    )

    hq_r2 = lab.add_device("2911", "HQ-R2", x=1450, y=990, ios_config=hq_lines, install="HWIC-2T")
    sync_router_ports(
        lab._els[hq_r2],
        ge_pairs=[("10.10.250.2", "255.255.255.252"), ("", ""), ("10.10.250.21", "255.255.255.252")],
        serial_pairs=[("10.10.250.17", "255.255.255.252"), ("10.10.250.25", "255.255.255.252")],
    )

    uttara_r3 = lab.add_device("2911", "Dhaka-Uttara-R3", x=3650, y=990, ios_config=expand_ios_lines(UTTARA_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[uttara_r3],
        ge_pairs=[("10.10.250.6", "255.255.255.252"), ("10.10.16.1", "255.255.240.0"), ("10.10.80.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.29", "255.255.255.252")],
    )

    ctg_r4 = lab.add_device("2911", "Chattogram-R4", x=2570, y=990, ios_config=expand_ios_lines(CTG_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[ctg_r4],
        ge_pairs=[("10.10.250.33", "255.255.255.252"), ("10.10.32.1", "255.255.240.0"), ("10.10.81.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.10", "255.255.255.252"), ("10.10.250.18", "255.255.255.252")],
    )

    syl_r7 = lab.add_device("2911", "Sylhet-POP-R7", x=410, y=990, ios_config=expand_ios_lines(SYLHET_CFG))
    sync_router_ports(
        lab._els[syl_r7],
        ge_pairs=[("10.10.250.22", "255.255.255.252"), ("10.10.48.1", "255.255.248.0"), ("10.10.82.1", "255.255.255.0")],
    )

    raj_r8 = lab.add_device("2911", "Rajshahi-POP-R8", x=490, y=2000, ios_config=expand_ios_lines(RAJSHAHI_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[raj_r8],
        ge_pairs=[("10.10.56.1", "255.255.248.0"), ("10.10.83.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.26", "255.255.255.252")],
    )

    khl_r9 = lab.add_device("2911", "Khulna-POP-R9", x=1530, y=2000, ios_config=expand_ios_lines(KHULNA_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[khl_r9],
        ge_pairs=[("10.10.250.34", "255.255.255.252"), ("10.10.64.1", "255.255.248.0"), ("10.10.84.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.37", "255.255.255.252")],
    )

    bar_r10 = lab.add_device("2911", "Barishal-POP-R10", x=2570, y=2000, ios_config=expand_ios_lines(BARISHAL_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[bar_r10],
        ge_pairs=[("10.10.72.1", "255.255.252.0"), ("10.10.85.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.38", "255.255.255.252")],
    )

    rng_r11 = lab.add_device("2911", "Rangpur-POP-R11", x=3650, y=2000, ios_config=expand_ios_lines(RANGPUR_CFG), install="HWIC-2T")
    sync_router_ports(
        lab._els[rng_r11],
        ge_pairs=[("10.10.76.1", "255.255.252.0"), ("10.10.86.1", "255.255.255.0")],
        serial_pairs=[("10.10.250.30", "255.255.255.252")],
    )

    # Backbone Router Links (Stage 1+)
    lab.link(core_r1, "GigabitEthernet0/1", hq_r2, "GigabitEthernet0/0", kind="copper")
    lab.link(core_r1, "GigabitEthernet0/2", uttara_r3, "GigabitEthernet0/0", kind="copper")
    lab.link(core_r1, "Serial0/0/0", ctg_r4, "Serial0/0/0", kind="serial", dce=core_r1, dce_port="Serial0/0/0")
    lab.link(hq_r2, "Serial0/0/0", ctg_r4, "Serial0/0/1", kind="serial", dce=hq_r2, dce_port="Serial0/0/0")
    lab.link(hq_r2, "GigabitEthernet0/2", syl_r7, "GigabitEthernet0/0", kind="copper")
    lab.link(hq_r2, "Serial0/0/1", raj_r8, "Serial0/0/0", kind="serial", dce=hq_r2, dce_port="Serial0/0/1")
    lab.link(uttara_r3, "Serial0/0/0", rng_r11, "Serial0/0/0", kind="serial", dce=uttara_r3, dce_port="Serial0/0/0")
    lab.link(ctg_r4, "GigabitEthernet0/0", khl_r9, "GigabitEthernet0/0", kind="copper")
    lab.link(khl_r9, "Serial0/0/0", bar_r10, "Serial0/0/0", kind="serial", dce=khl_r9, dce_port="Serial0/0/0")

    # =========================================================================
    # DATA CENTER SERVER FARM (TRACKS 2, 3, 4: PROVIDES CENTRAL DHCP & DNS)
    # =========================================================================
    sw_ids = {}
    sw_cfgs = {}
    if has_dc:
        dc_sw_cfg = make_access_sw_cfg(
            "DC-Core-SW1", 100, "DC_SERVERS", BANNER_M2,
            max_mac=3, violation="restrict", gw="10.10.104.1", mgmt_ip="10.10.104.2", mgmt_mask="255.255.255.0",
        )
        sw_cfgs["DC-Core-SW1"] = dc_sw_cfg
        sw_ids["DC-Core-SW1"] = lab.add_device("2960-24TT", "DC-Core-SW1", x=600, y=550, ios_config=expand_ios_lines(dc_sw_cfg))

        noc_web = lab.add_device("Server-PT", "NOC-Web-SRV", x=155, y=380)
        core_dns = lab.add_device("Server-PT", "Core-DNS-SRV", x=340, y=380)
        central_dhcp = lab.add_device("Server-PT", "Central-DHCP-SRV", x=525, y=380)
        syslog_srv = lab.add_device("Server-PT", "Syslog-TFTP-SRV", x=710, y=380)

        for sid in (noc_web, core_dns, central_dhcp, syslog_srv):
            clear_all_server_services(lab._els[sid])

        set_static_nic(lab._els[noc_web], "10.10.104.10", "255.255.255.0", "10.10.104.1")
        configure_http_server(lab._els[noc_web], HTML_NOC)

        dns_records = [
            ("noc.skynet.isp", "10.10.104.10"),
            ("www.skynet.com.bd", "10.10.104.10"),
            ("dns.skynet.isp", "10.10.104.11"),
            ("dhcp.skynet.isp", "10.10.104.12"),
            ("syslog.skynet.isp", "10.10.104.13"),
        ]
        if has_edge_hq:
            dns_records.extend([
                ("cloud.internet.org", "198.51.100.10"),
                ("bdix.skynet.isp", "198.51.100.11"),
                ("ggc.skynet.isp", "198.51.100.12"),
            ])

        set_static_nic(lab._els[core_dns], DNS_SERVER_IP, "255.255.255.0", "10.10.104.1")
        configure_dns_server(lab._els[core_dns], dns_records)

        set_static_nic(lab._els[central_dhcp], DHCP_SERVER_IP, "255.255.255.0", "10.10.104.1")
        configure_dhcp_server(
            lab._els[central_dhcp],
            [
                {"name": "serverPool", "network": "10.10.104.0", "mask": "255.255.255.0", "gw": "10.10.104.1", "start": "10.10.104.50", "end": "10.10.104.250", "max": 200},
                {"name": "HQ-VLAN10-ADMIN", "network": "10.10.0.0", "mask": "255.255.248.0", "gw": "10.10.0.1", "start": "10.10.0.10", "end": "10.10.0.250", "max": 240},
                {"name": "HQ-VLAN20-NOC", "network": "10.10.96.0", "mask": "255.255.252.0", "gw": "10.10.96.1", "start": "10.10.96.10", "end": "10.10.96.250", "max": 240},
                {"name": "HQ-VLAN30-GUEST", "network": "10.10.100.0", "mask": "255.255.252.0", "gw": "10.10.100.1", "start": "10.10.100.10", "end": "10.10.100.250", "max": 240},
                {"name": "DIV1-UTTARA-POP", "network": "10.10.16.0", "mask": "255.255.240.0", "gw": "10.10.16.1", "start": "10.10.16.10", "end": "10.10.16.250", "max": 240},
                {"name": "DIV2-CTG-POP", "network": "10.10.32.0", "mask": "255.255.240.0", "gw": "10.10.32.1", "start": "10.10.32.10", "end": "10.10.32.250", "max": 240},
                {"name": "DIV3-SYLHET-POP", "network": "10.10.48.0", "mask": "255.255.248.0", "gw": "10.10.48.1", "start": "10.10.48.10", "end": "10.10.48.250", "max": 240},
                {"name": "DIV4-RAJSHAHI-POP", "network": "10.10.56.0", "mask": "255.255.248.0", "gw": "10.10.56.1", "start": "10.10.56.10", "end": "10.10.56.250", "max": 240},
                {"name": "DIV5-KHULNA-POP", "network": "10.10.64.0", "mask": "255.255.248.0", "gw": "10.10.64.1", "start": "10.10.64.10", "end": "10.10.64.250", "max": 240},
                {"name": "DIV6-BARISHAL-POP", "network": "10.10.72.0", "mask": "255.255.252.0", "gw": "10.10.72.1", "start": "10.10.72.10", "end": "10.10.72.250", "max": 240},
                {"name": "DIV7-RANGPUR-POP", "network": "10.10.76.0", "mask": "255.255.252.0", "gw": "10.10.76.1", "start": "10.10.76.10", "end": "10.10.76.250", "max": 240},
                {"name": "SUB1-GAZIPUR-24", "network": "10.10.80.0", "mask": "255.255.255.0", "gw": "10.10.80.1", "start": "10.10.80.10", "end": "10.10.80.250", "max": 240},
                {"name": "SUB2-CTG-PORT-24", "network": "10.10.81.0", "mask": "255.255.255.0", "gw": "10.10.81.1", "start": "10.10.81.10", "end": "10.10.81.250", "max": 240},
                {"name": "SUB3-MOULVIBAZAR-24", "network": "10.10.82.0", "mask": "255.255.255.0", "gw": "10.10.82.1", "start": "10.10.82.10", "end": "10.10.82.250", "max": 240},
                {"name": "SUB4-BOGURA-24", "network": "10.10.83.0", "mask": "255.255.255.0", "gw": "10.10.83.1", "start": "10.10.83.10", "end": "10.10.83.250", "max": 240},
                {"name": "SUB5-JASHORE-24", "network": "10.10.84.0", "mask": "255.255.255.0", "gw": "10.10.84.1", "start": "10.10.84.10", "end": "10.10.84.250", "max": 240},
                {"name": "SUB6-PAYRA-24", "network": "10.10.85.0", "mask": "255.255.255.0", "gw": "10.10.85.1", "start": "10.10.85.10", "end": "10.10.85.250", "max": 240},
                {"name": "SUB7-DINAJPUR-24", "network": "10.10.86.0", "mask": "255.255.255.0", "gw": "10.10.86.1", "start": "10.10.86.10", "end": "10.10.86.250", "max": 240},
            ],
        )

        set_static_nic(lab._els[syslog_srv], SYSLOG_SERVER_IP, "255.255.255.0", "10.10.104.1")
        enable_syslog_tftp(lab._els[syslog_srv])

        dc_pcs = []
        for idx, ip in enumerate(("10.10.104.20", "10.10.104.21"), start=1):
            did = lab.add_device("PC-PT", f"DC-NOC-PC{idx}", x=905 + (idx - 1) * 180, y=380)
            set_static_nic(lab._els[did], ip, "255.255.255.0", "10.10.104.1")
            dc_pcs.append(did)

        lab.link(core_r1, "GigabitEthernet0/0", sw_ids["DC-Core-SW1"], "GigabitEthernet0/1", kind="copper")
        for pnum, did in enumerate((noc_web, core_dns, central_dhcp, syslog_srv, *dc_pcs), start=1):
            lab.link(sw_ids["DC-Core-SW1"], f"FastEthernet0/{pnum}", did, "FastEthernet0", kind="copper")

    # =========================================================================
    # MEMBER 2: EDGE PAT, BDIX CLOUD & BANANI HQ SWITCHES (TRACKS 2 & 4)
    # =========================================================================
    if has_edge_hq:
        edge_r5 = lab.add_device("2911", "Edge-ISP-R5", x=2690, y=450, ios_config=expand_ios_lines(EDGE_CFG), install="HWIC-2T")
        sync_router_ports(
            lab._els[edge_r5],
            ge_pairs=[("203.0.113.1", "255.255.255.252")],
            serial_pairs=[("10.10.250.14", "255.255.255.252")],
        )
        bdix_r6 = lab.add_device("2911", "BDIX-Cloud-R6", x=3030, y=450, ios_config=expand_ios_lines(BDIX_CFG))
        sync_router_ports(
            lab._els[bdix_r6],
            ge_pairs=[("203.0.113.2", "255.255.255.252"), ("198.51.100.1", "255.255.255.224")],
        )

        edge_hq_switches = [
            ("Public-Cloud-SW1", PUB_SW_CFG, 3640, 498),
            ("HQ-Core-SW1", HQ_CORE_SW_CFG, 1450, 1130),
            ("HQ-Admin-SW2", make_access_sw_cfg("HQ-Admin-SW2", 10, "HQ_ADMIN", BANNER_M2, trunk_uplink=True, max_mac=2, violation="shutdown"), 1100, 1315),
            ("HQ-NOC-SW3", make_access_sw_cfg("HQ-NOC-SW3", 20, "HQ_NOC_ENG", BANNER_M2, trunk_uplink=True, max_mac=2, violation="shutdown"), 1450, 1315),
            ("HQ-Guest-SW4", make_access_sw_cfg("HQ-Guest-SW4", 30, "HQ_GUEST", BANNER_M2, trunk_uplink=True, max_mac=4, violation="restrict"), 1800, 1315),
        ]
        for sname, scfg, sx, sy in edge_hq_switches:
            sw_cfgs[sname] = scfg
            sw_ids[sname] = lab.add_device("2960-24TT", sname, x=sx, y=sy, ios_config=expand_ios_lines(scfg))

        pub_web = lab.add_device("Server-PT", "Public-Web-SRV", x=3300, y=375)
        bdix_srv = lab.add_device("Server-PT", "BDIX-Cache-SRV", x=3640, y=375)
        ggc_srv = lab.add_device("Server-PT", "GGC-CDN-SRV", x=3980, y=375)

        for sid in (pub_web, bdix_srv, ggc_srv):
            clear_all_server_services(lab._els[sid])

        set_static_nic(lab._els[pub_web], "198.51.100.10", "255.255.255.224", "198.51.100.1", "")
        configure_http_server(lab._els[pub_web], HTML_PUBLIC)

        set_static_nic(lab._els[bdix_srv], "198.51.100.11", "255.255.255.224", "198.51.100.1", "")
        configure_http_server(lab._els[bdix_srv], HTML_BDIX)

        set_static_nic(lab._els[ggc_srv], "198.51.100.12", "255.255.255.224", "198.51.100.1", "")
        configure_http_server(lab._els[ggc_srv], HTML_GGC)

        ext1 = lab.add_device("PC-PT", "External-User-PC1", x=3470, y=615)
        set_static_nic(lab._els[ext1], "198.51.100.20", "255.255.255.224", "198.51.100.1", "")
        ext2 = lab.add_device("PC-PT", "External-User-PC2", x=3810, y=615)
        set_static_nic(lab._els[ext2], "198.51.100.21", "255.255.255.224", "198.51.100.1", "")

        hq_a_pc1 = lab.add_device("PC-PT", "HQ-Admin-PC1", x=1010, y=1470)
        hq_a_lap1 = lab.add_device("Laptop-PT", "HQ-Admin-Lap1", x=1190, y=1470)
        hq_n_pc1 = lab.add_device("PC-PT", "HQ-NOC-PC1", x=1360, y=1470)
        hq_n_lap1 = lab.add_device("Laptop-PT", "HQ-NOC-Lap1", x=1540, y=1470)
        hq_g_pc1 = lab.add_device("PC-PT", "HQ-Guest-PC1", x=1710, y=1470)
        wrt_hq = lab.add_device("Linksys-WRT300N", "HQ-Guest-WiFi1", x=1880, y=1470)
        hq_g_lap1 = lab.add_device("Laptop-PT", "HQ-Guest-Lap1", x=1880, y=1640)
        configure_wrt_bridge(lab._els[wrt_hq], "SkyNet-Guest", "10.10.100.2", "255.255.252.0")
        for did in (hq_a_pc1, hq_a_lap1, hq_n_pc1, hq_n_lap1, hq_g_pc1, hq_g_lap1):
            set_dhcp_nic(lab._els[did])

        lab.link(core_r1, "Serial0/0/1", edge_r5, "Serial0/0/0", kind="serial", dce=core_r1, dce_port="Serial0/0/1")
        lab.link(edge_r5, "GigabitEthernet0/0", bdix_r6, "GigabitEthernet0/0", kind="copper")
        lab.link(bdix_r6, "GigabitEthernet0/1", sw_ids["Public-Cloud-SW1"], "GigabitEthernet0/1", kind="copper")
        for pnum, did in enumerate((pub_web, bdix_srv, ggc_srv, ext1, ext2), start=1):
            lab.link(sw_ids["Public-Cloud-SW1"], f"FastEthernet0/{pnum}", did, "FastEthernet0", kind="copper")

        lab.link(hq_r2, "GigabitEthernet0/1", sw_ids["HQ-Core-SW1"], "GigabitEthernet0/1", kind="copper")
        lab.link(sw_ids["HQ-Core-SW1"], "GigabitEthernet0/2", sw_ids["HQ-Admin-SW2"], "GigabitEthernet0/1", kind="copper")
        lab.link(sw_ids["HQ-Core-SW1"], "FastEthernet0/23", sw_ids["HQ-NOC-SW3"], "GigabitEthernet0/1", kind="copper")
        lab.link(sw_ids["HQ-Core-SW1"], "FastEthernet0/24", sw_ids["HQ-Guest-SW4"], "GigabitEthernet0/1", kind="copper")

        lab.link(sw_ids["HQ-Admin-SW2"], "FastEthernet0/1", hq_a_pc1, "FastEthernet0", kind="copper")
        lab.link(sw_ids["HQ-Admin-SW2"], "FastEthernet0/2", hq_a_lap1, "FastEthernet0", kind="copper")
        lab.link(sw_ids["HQ-NOC-SW3"], "FastEthernet0/1", hq_n_pc1, "FastEthernet0", kind="copper")
        lab.link(sw_ids["HQ-NOC-SW3"], "FastEthernet0/2", hq_n_lap1, "FastEthernet0", kind="copper")
        lab.link(sw_ids["HQ-Guest-SW4"], "FastEthernet0/1", hq_g_pc1, "FastEthernet0", kind="copper")
        lab.link(sw_ids["HQ-Guest-SW4"], "FastEthernet0/2", wrt_hq, "Ethernet 1", kind="copper")
        lab.link(wrt_hq, "Ethernet 2", hq_g_lap1, "FastEthernet0", kind="copper")

    # =========================================================================
    # MEMBER 3: 7 DIV POP SWITCHES + 7 /24 SUB-BRANCHES + LAST-MILE CPE (TRACKS 3 & 4)
    # =========================================================================
    m3_switches = []
    if has_subbranches:
        # (router_id, pop_r_port, pop_sw_name, pop_vlan, pop_vname, pop_gw, pop_mgmt, pop_mask, pop_sx, pop_sy, pop_pc_name, pop_px, pop_py,
        #  sub_r_port, sub_sw_name, sub_vlan, sub_vname, sub_gw, sub_mgmt, sub_sx, sub_sy,
        #  cpe_name, ssid, cpe_ip, cpe_x, cpe_y, pc_name, pc_x, pc_y, lap_name, lap_x, lap_y)
        division_rollout = [
            (
                uttara_r3, "GigabitEthernet0/1", "Uttara-POP-SW1", 11, "DIV1_UTTARA", "10.10.16.1", "10.10.16.2", "255.255.240.0", 3340, 1215, "Uttara-POP-PC1", 3340, 1410,
                "GigabitEthernet0/2", "Gazipur-Sub-SW1", 16, "SUB1_GAZIPUR", "10.10.80.1", "10.10.80.2", 3855, 1255,
                "Gazipur-CPE-WiFi1", "SkyNet-Gazipur", "10.10.80.3", 3855, 1425, "Gazipur-PC1", 3720, 1605, "Gazipur-Lap1", 3990, 1605,
            ),
            (
                ctg_r4, "GigabitEthernet0/1", "CTG-POP-SW1", 12, "DIV2_CTG", "10.10.32.1", "10.10.32.2", "255.255.240.0", 2310, 1215, "CTG-POP-PC1", 2310, 1410,
                "GigabitEthernet0/2", "CTG-Port-SW2", 22, "SUB2_CTG_PORT", "10.10.81.1", "10.10.81.2", 2750, 1255,
                "CTG-Port-CPE-WiFi1", "SkyNet-CTG-Port", "10.10.81.3", 2750, 1425, "CTG-Port-PC1", 2635, 1605, "CTG-Port-Lap1", 2865, 1605,
            ),
            (
                syl_r7, "GigabitEthernet0/1", "Sylhet-POP-SW1", 15, "DIV3_SYLHET", "10.10.48.1", "10.10.48.2", "255.255.248.0", 185, 1215, "Sylhet-POP-PC1", 185, 1410,
                "GigabitEthernet0/2", "Moulvibazar-Sub-SW1", 23, "SUB3_MOULVI", "10.10.82.1", "10.10.82.2", 540, 1255,
                "Moulvibazar-CPE-WiFi1", "SkyNet-Moulvi", "10.10.82.3", 540, 1425, "Moulvibazar-PC1", 435, 1605, "Moulvibazar-Lap1", 645, 1605,
            ),
            (
                raj_r8, "GigabitEthernet0/0", "Rajshahi-POP-SW1", 17, "DIV4_RAJSHAHI", "10.10.56.1", "10.10.56.2", "255.255.248.0", 220, 2210, "Rajshahi-POP-PC1", 220, 2405,
                "GigabitEthernet0/1", "Bogura-Sub-SW1", 24, "SUB4_BOGURA", "10.10.83.1", "10.10.83.2", 670, 2240,
                "Bogura-CPE-WiFi1", "SkyNet-Bogura", "10.10.83.3", 670, 2410, "Bogura-PC1", 555, 2590, "Bogura-Lap1", 785, 2590,
            ),
            (
                khl_r9, "GigabitEthernet0/1", "Khulna-POP-SW1", 18, "DIV5_KHULNA", "10.10.64.1", "10.10.64.2", "255.255.248.0", 1245, 2210, "Khulna-POP-PC1", 1245, 2405,
                "GigabitEthernet0/2", "Jashore-Sub-SW1", 25, "SUB5_JASHORE", "10.10.84.1", "10.10.84.2", 1720, 2240,
                "Jashore-CPE-WiFi1", "SkyNet-Jashore", "10.10.84.3", 1720, 2410, "Jashore-PC1", 1600, 2590, "Jashore-Lap1", 1840, 2590,
            ),
            (
                bar_r10, "GigabitEthernet0/0", "Barishal-POP-SW1", 19, "DIV6_BARISHAL", "10.10.72.1", "10.10.72.2", "255.255.252.0", 2310, 2210, "Barishal-POP-PC1", 2310, 2405,
                "GigabitEthernet0/1", "Payra-Sub-SW1", 26, "SUB6_PAYRA", "10.10.85.1", "10.10.85.2", 2750, 2240,
                "Payra-CPE-WiFi1", "SkyNet-Payra", "10.10.85.3", 2750, 2410, "Payra-PC1", 2635, 2590, "Payra-Lap1", 2865, 2590,
            ),
            (
                rng_r11, "GigabitEthernet0/0", "Rangpur-POP-SW1", 21, "DIV7_RANGPUR", "10.10.76.1", "10.10.76.2", "255.255.252.0", 3340, 2210, "Rangpur-POP-PC1", 3340, 2405,
                "GigabitEthernet0/1", "Dinajpur-Sub-SW1", 27, "SUB7_DINAJPUR", "10.10.86.1", "10.10.86.2", 3855, 2240,
                "Dinajpur-CPE-WiFi1", "SkyNet-Dinajpur", "10.10.86.3", 3855, 2410, "Dinajpur-PC1", 3720, 2590, "Dinajpur-Lap1", 3990, 2590,
            ),
        ]

        for row in division_rollout:
            (
                r_id, pop_r_port, pop_sw_name, pop_vlan, pop_vname, pop_gw, pop_mgmt, pop_mask, pop_sx, pop_sy, pop_pc_name, pop_px, pop_py,
                sub_r_port, sub_sw_name, sub_vlan, sub_vname, sub_gw, sub_mgmt, sub_sx, sub_sy,
                cpe_name, ssid, cpe_ip, cpe_x, cpe_y, pc_name, pc_x, pc_y, lap_name, lap_x, lap_y,
            ) = row

            pop_sw_cfg = make_access_sw_cfg(pop_sw_name, pop_vlan, pop_vname, BANNER_M3, max_mac=4, violation="restrict", gw=pop_gw, mgmt_ip=pop_mgmt, mgmt_mask=pop_mask)
            pop_sw_id = lab.add_device("2960-24TT", pop_sw_name, x=pop_sx, y=pop_sy, ios_config=expand_ios_lines(pop_sw_cfg))
            pop_pc_id = lab.add_device("PC-PT", pop_pc_name, x=pop_px, y=pop_py)
            set_dhcp_nic(lab._els[pop_pc_id])
            lab.link(r_id, pop_r_port, pop_sw_id, "GigabitEthernet0/1", kind="copper")
            lab.link(pop_sw_id, "FastEthernet0/1", pop_pc_id, "FastEthernet0", kind="copper")
            m3_switches.append((pop_sw_name, pop_sw_cfg))

            sub_sw_cfg = make_access_sw_cfg(sub_sw_name, sub_vlan, sub_vname, BANNER_M3, max_mac=4, violation="restrict", gw=sub_gw, mgmt_ip=sub_mgmt, mgmt_mask="255.255.255.0")
            sub_sw_id = lab.add_device("2960-24TT", sub_sw_name, x=sub_sx, y=sub_sy, ios_config=expand_ios_lines(sub_sw_cfg))
            cpe_id = lab.add_device("Linksys-WRT300N", cpe_name, x=cpe_x, y=cpe_y)
            configure_wrt_bridge(lab._els[cpe_id], ssid, cpe_ip, "255.255.255.0")

            pc_id = lab.add_device("PC-PT", pc_name, x=pc_x, y=pc_y)
            lap_id = lab.add_device("Laptop-PT", lap_name, x=lap_x, y=lap_y)
            set_dhcp_nic(lab._els[pc_id])
            set_dhcp_nic(lab._els[lap_id])

            lab.link(r_id, sub_r_port, sub_sw_id, "GigabitEthernet0/1", kind="copper")
            lab.link(sub_sw_id, "FastEthernet0/1", cpe_id, "Ethernet 1", kind="copper")
            lab.link(cpe_id, "Ethernet 2", pc_id, "FastEthernet0", kind="copper")
            lab.link(cpe_id, "Ethernet 3", lap_id, "FastEthernet0", kind="copper")
            m3_switches.append((sub_sw_name, sub_sw_cfg))

    # Sync deterministic MEM_ADDR/DEV_ADDR & mirror NVRAM startup-config in place
    for idx, el in enumerate(lab._els.values()):
        log = el.find("WORKSPACE/LOGICAL")
        if log is not None:
            for tag, base in (("MEM_ADDR", 210000000), ("DEV_ADDR", 220000000)):
                e = log.find(tag)
                if e is not None:
                    e.text = str(base + idx * 4096)
        mirror_startup_in_place(el)

    lab.save(str(out_path))
    print(f"Saved {out_path.name}: {len(lab.device_names())} devices, {len(zones)} zones, {len(notes)} notes.")

    # On Final Integrated Track 4: export clean member config splits (zero percentage text)
    if stage == 4:
        m1_routers = [
            ("Core-R1.cfg", "Member 1 (@alijahan365) | Motijheel National IX Core (OSPF/RIPv2/EIGRP Redistribution, Base Routing)", CORE_M1_CFG),
            ("HQ-R2.cfg", "Member 1 (@alijahan365) | Banani HQ OSPF + 802.1Q ROAS + Link 5 AD-200 Backup (Base Routing)", HQ_M1_CFG),
            ("Dhaka-Uttara-R3.cfg", "Member 1 (@alijahan365) | Div 1 Dhaka Uttara POP + Gazipur Gateway (RIPv2)", UTTARA_CFG),
            ("Chattogram-R4.cfg", "Member 1 (@alijahan365) | Div 2 Chattogram POP + CTG Port Gateway (EIGRP AS 100 + AD-200 Backup)", CTG_CFG),
            ("Sylhet-POP-R7.cfg", "Member 1 (@alijahan365) | Div 3 Sylhet POP + Moulvibazar Gateway (OSPF Area 0)", SYLHET_CFG),
            ("Rajshahi-POP-R8.cfg", "Member 1 (@alijahan365) | Div 4 Rajshahi POP + Bogura Gateway (OSPF Area 0)", RAJSHAHI_CFG),
            ("Khulna-POP-R9.cfg", "Member 1 (@alijahan365) | Div 5 Khulna POP + Jashore Gateway (EIGRP AS 100)", KHULNA_CFG),
            ("Barishal-POP-R10.cfg", "Member 1 (@alijahan365) | Div 6 Barishal POP + Payra Port Gateway (EIGRP AS 100)", BARISHAL_CFG),
            ("Rangpur-POP-R11.cfg", "Member 1 (@alijahan365) | Div 7 Rangpur POP + Dinajpur Gateway (RIPv2)", RANGPUR_CFG),
        ]
        for fname, comment, cfg in m1_routers:
            write_cfg_file("member1-core-routing", fname, comment, cfg)

        m2_exports = [
            ("Edge-ISP-R5.cfg", "Member 2 (@Ara-Fat-Islam) | Edge IIG PAT / NAT Overload (10.10.0.0/16 -> 203.0.113.1)", EDGE_CFG),
            ("BDIX-Cloud-R6.cfg", "Member 2 (@Ara-Fat-Islam) | Public Cloud, BDIX & GGC Upstream Gateway", BDIX_CFG),
            ("HQ-R2-ACL-GUEST-ISOLATION.cfg", "Member 2 (@Ara-Fat-Islam) | Extended ACL blocking HQ Guest VLAN 30 from Internal 10.10.0.0/16", HQ_ACL_M2),
            ("Core-R1-VTY-ACL20.cfg", "Member 2 (@Ara-Fat-Islam) | Standard VTY Management ACL 20 Restricting CLI to DC & NOC", CORE_VTY_ACL_M2),
            ("DC-Core-SW1.cfg", "Member 2 (@Ara-Fat-Islam) | National Data Center Switch (VLAN 100 + Sticky Port Security)", sw_cfgs["DC-Core-SW1"]),
            ("HQ-Core-SW1.cfg", "Member 2 (@Ara-Fat-Islam) | Banani HQ Core 802.1Q Trunk Switch (VLAN 10/20/30)", HQ_CORE_SW_CFG),
            ("HQ-Admin-SW2.cfg", "Member 2 (@Ara-Fat-Islam) | Banani HQ Admin Access Switch (VLAN 10 + PortSec Shutdown)", sw_cfgs["HQ-Admin-SW2"]),
            ("HQ-NOC-SW3.cfg", "Member 2 (@Ara-Fat-Islam) | Banani HQ NOC Engineering Switch (VLAN 20 + PortSec Shutdown)", sw_cfgs["HQ-NOC-SW3"]),
            ("HQ-Guest-SW4.cfg", "Member 2 (@Ara-Fat-Islam) | Banani HQ Guest Wi-Fi Switch (VLAN 30 + PortSec Restrict)", sw_cfgs["HQ-Guest-SW4"]),
            ("Public-Cloud-SW1.cfg", "Member 2 (@Ara-Fat-Islam) | Public Cloud / BDIX / GGC Access Switch", PUB_SW_CFG),
        ]
        for fname, comment, cfg in m2_exports:
            write_cfg_file("member2-security-services", fname, comment, cfg)

        for sw_name, sw_cfg in m3_switches:
            write_cfg_file("member3-subbranches-vlsm", f"{sw_name}.cfg", "Member 3 (@udoy395) | Divisional POP / /24 Sub-Branch Switch + Sticky Port Security", sw_cfg)


def verify_vlsm():
    cidrs = [
        "10.10.0.0/21", "10.10.8.0/21", "10.10.16.0/20", "10.10.32.0/20",
        "10.10.48.0/21", "10.10.56.0/21", "10.10.64.0/21", "10.10.72.0/22",
        "10.10.76.0/22",
        "10.10.80.0/24", "10.10.81.0/24", "10.10.82.0/24", "10.10.83.0/24",
        "10.10.84.0/24", "10.10.85.0/24", "10.10.86.0/24",
        "10.10.96.0/22", "10.10.100.0/22", "10.10.104.0/24",
        "10.10.250.0/30", "10.10.250.4/30", "10.10.250.8/30", "10.10.250.12/30",
        "10.10.250.16/30", "10.10.250.20/30", "10.10.250.24/30", "10.10.250.28/30",
        "10.10.250.32/30", "10.10.250.36/30",
    ]
    nets = [ipaddress.ip_network(c) for c in cidrs]
    for i in range(len(nets)):
        for j in range(i + 1, len(nets)):
            assert not nets[i].overlaps(nets[j]), f"Overlap {nets[i]} & {nets[j]}"
    print(f"VLSM zero-overlap verified across {len(nets)} blocks inside 10.10.0.0/16 ({sum(n.num_addresses for n in nets)} allocated/reserved IPs).")


def main():
    verify_vlsm()
    build_stage(1, OUT_M1)
    build_stage(2, OUT_M2)
    build_stage(3, OUT_M3)
    build_stage(4, OUT_FINAL)
    for out_p in (OUT_M1, OUT_M2, OUT_M3, OUT_FINAL):
        dec = decode(str(out_p), "pkt")
        print(f"Verified decode {out_p.name}: {len(dec.xml)} bytes")


if __name__ == "__main__":
    main()
