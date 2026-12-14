"""
Build the Part 2 (enterprise WiFi) ENE starter project and verify its RF
story against a port of ENE's own model:

  * the office wing is covered by two existing APs (corp everywhere, guest
    added in the lobby)
  * the shop floor has NO usable coverage at all
  * a sane 3-AP shop plan on channels 1 / 6 / 11 covers it, and the same
    3 APs all left on channel 6 measurably do not

Run:  python tools/build_part2.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enelib as E
from plan_shop import P, ROOMS, WALLS, RFOS, RFJS, SURVEY

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

CORP, CORP_PSK = "ACME-CORP", "AcmeCorp!2026"
GUEST, GUEST_PSK = "ACME-GUEST", "welcome2acme"
SHOP, SHOP_PSK = "ACME-SHOP", "ShopFloor!2026"
TOOLS, TOOLS_PSK = "ACME-TOOLS", "ToolNet!2026"

V_OFFICE, V_GUEST, V_MGMT = 10, 20, 99
V_SHOP, V_TOOLS = 30, 40

OFFICE_NET, OFFICE_GW = "172.20.10.0/24", "172.20.10.254"
GUEST_NET, GUEST_GW = "172.20.20.0/24", "172.20.20.254"
MGMT_NET, MGMT_GW = "172.20.99.0/24", "172.20.99.254"
MASK = "255.255.255.0"
WAN_IP, WAN_GW = "74.40.232.18", "74.40.232.1"
DNS1, DNS2 = "132.235.132.73", "132.235.132.79"

# A reference shop design used only to prove the starter is solvable. The
# students derive their own; nothing here ships in the student write-up.
REF_SHOP_APS = [
    ("AP-SHOP1", 88, 30, 1, 36),
    ("AP-SHOP2", 96, 76, 6, 44),
    ("AP-SHOP3", 132, 30, 11, 149),
    ("AP-SHOP4", 138, 74, 1, 157),
]


def ssid(name, psk, vlan, band="both"):
    row = {"name": name, "psk": psk, "vlan": vlan}
    if band != "both":
        row["band"] = band
    return row


def build():
    t = E.Topo(physical_scale=True, advanced=True)
    t.t["counters"] = {"client": 8, "server": 2, "router": 2, "firewall": 1,
                       "switch": 2, "cloud": 2, "zone": 20, "snm": 1, "ap": 3}

    # The room tints are the floor plan: zones render beneath the walls, so
    # the project reads as a plan the moment the link opens.
    for name, x0, y0, x1, y1, color in ROOMS:
        a, b = P(x0, y0), P(x1, y1)
        t.zone(name, a[0], a[1], b[0], b[1], color=color, label_pos="top-left")

    for material, pts in WALLS:
        t.wall_run([P(*p) for p in pts], material=material)

    for name, fx, fy, note in RFOS:
        t.device("rfo", name, P(fx, fy), {})
    for name, fx, fy, note, power in RFJS:
        t.device("rfj", name, P(fx, fy),
                 {"jamming": {"on": True, "pattern": "circle",
                              "heading": 0, "txPower": power}})

    # ---- existing network --------------------------------------------------
    isp = t.device("cloud", "Frontier", P(20, -16),
                   {"ispId": "frontier-verizon", "mac": "52:54:00:33:44:01"},
                   labelPos="top")

    r1 = t.device("router", "R1", P(52, 5), {
        "interfaces": {
            "eth0": {"description": "WAN (Frontier)",
                     "static": {"ip": WAN_IP, "mask": MASK},
                     "adminUp": True, "mac": "52:54:00:33:44:02"},
            "eth1": {"description": "802.1Q trunk to SW1", "adminUp": True,
                     "vlanEnabled": True, "mode": "trunk",
                     "native": V_MGMT, "allowed": "all",
                     "mac": "52:54:00:33:44:03"},
            "eth1.10": {"parent": "eth1", "vlanTag": V_OFFICE,
                        "description": "OFFICE", "addrMode": "static",
                        "static": {"ip": OFFICE_GW, "mask": MASK}, "adminUp": True},
            "eth1.20": {"parent": "eth1", "vlanTag": V_GUEST,
                        "description": "GUEST", "addrMode": "static",
                        "static": {"ip": GUEST_GW, "mask": MASK}, "adminUp": True},
            "eth1.99": {"parent": "eth1", "vlanTag": V_MGMT,
                        "description": "MGMT (native)", "addrMode": "static",
                        "static": {"ip": MGMT_GW, "mask": MASK}, "adminUp": True},
        },
        "staticRoutes": [{"id": "r1-def", "destination": "0.0.0.0/0",
                          "nextHop": WAN_GW}],
        "nat": {"enabled": True, "rules": [
            {"id": "r1-nat10", "ruleNumber": 10, "outboundInterface": "eth0",
             "sourceNetwork": OFFICE_NET, "translation": "masquerade"},
            {"id": "r1-nat20", "ruleNumber": 20, "outboundInterface": "eth0",
             "sourceNetwork": GUEST_NET, "translation": "masquerade"},
            {"id": "r1-nat99", "ruleNumber": 30, "outboundInterface": "eth0",
             "sourceNetwork": MGMT_NET, "translation": "masquerade"}]},
        "dhcpServer": {"enabled": True, "pools": [
            {"iface": "eth1.10", "enabled": True, "subnet": OFFICE_NET,
             "defaultGateway": OFFICE_GW, "dnsServer": DNS1, "dnsServer2": DNS2,
             "leaseDurationSec": 28800, "domainName": "acme.local",
             "poolStart": "172.20.10.100", "poolEnd": "172.20.10.199"},
            {"iface": "eth1.20", "enabled": True, "subnet": GUEST_NET,
             "defaultGateway": GUEST_GW, "dnsServer": DNS1, "dnsServer2": DNS2,
             "leaseDurationSec": 3600, "domainName": "guest.acme.local",
             "poolStart": "172.20.20.50", "poolEnd": "172.20.20.250"}]},
    }, advanced=True, labelPos="center")

    sw1 = t.device("switch", "SW1", P(52, 13), {
        "ports": 24,
        "portConfig": {
            "1": {"mode": "trunk", "native": V_MGMT, "allowed": "all",
                  "description": "TRUNK to R1 eth1"},
            "2": {"mode": "trunk", "native": V_MGMT, "allowed": "all",
                  "description": "TRUNK to AP-LOBBY"},
            "3": {"mode": "trunk", "native": V_MGMT, "allowed": "all",
                  "description": "TRUNK to AP-OFF1"},
            "4": {"mode": "access", "vlan": V_OFFICE, "description": "SRV-FILE"},
            "5": {"mode": "access", "vlan": V_OFFICE, "description": "PC-Acct"},
            "6": {"mode": "access", "vlan": V_OFFICE, "description": "PC-Ship"},
            "7": {"mode": "access", "vlan": 1, "description": "spare - shop drop A"},
            "8": {"mode": "access", "vlan": 1, "description": "spare - shop drop B"},
            "9": {"mode": "access", "vlan": 1, "description": "spare - shop drop C"},
            "10": {"mode": "access", "vlan": 1, "description": "spare - shop drop D"},
        },
        "hideUnusedPortLabels": True,
    }, labelPos="center")

    ap_lobby = t.ap("AP-LOBBY", P(30, 25),
                    ssids=[ssid(CORP, CORP_PSK, V_OFFICE),
                           ssid(GUEST, GUEST_PSK, V_GUEST)],
                    tx=3, channel=1, band5=True, band5_tx=3, band5_channel=36,
                    port_config={"eth0": {"mode": "trunk", "native": V_MGMT,
                                          "allowed": "all",
                                          "description": "trunk to SW1 p2"}},
                    labelPos="center")

    ap_off1 = t.ap("AP-OFF1", P(32, 66),
                   ssids=[ssid(CORP, CORP_PSK, V_OFFICE)],
                   tx=3, channel=6, band5=True, band5_tx=3, band5_channel=44,
                   port_config={"eth0": {"mode": "trunk", "native": V_MGMT,
                                         "allowed": "all",
                                         "description": "trunk to SW1 p3"}},
                   labelPos="center")

    srv = t.device("server", "SRV-FILE", P(61, 9),
                   {"mac": "52:54:00:33:44:10", "mode": "dhcp",
                    "services": {"http": True, "dns": False, "ssh": True},
                    "color": "green"})
    pc_acct = t.device("client", "PC-Acct", P(9, 40),
                       E.client_config("pcacct", mode="dhcp", color="blue"))
    pc_ship = t.device("client", "PC-Ship", P(40, 87),
                       E.client_config("pcship", mode="dhcp", color="blue"))

    laptop = t.device("client", "Laptop", P(20, 44),
                      E.client_config("laptop2", mode="dhcp",
                                      known=[(CORP, CORP_PSK)], color="yellow"))
    guest = t.device("client", "Guest-Phone", P(13, 24),
                     E.client_config("guestphone", mode="dhcp",
                                     known=[(GUEST, GUEST_PSK)], color="orange"))

    # Shop endpoints ship pre-loaded with the SSIDs the students will create,
    # so a correctly-built shop network adopts them the moment it comes up.
    tablet = t.device("client", "Tablet-Shop", P(96, 54),
                      E.client_config("tabletshop", mode="dhcp",
                                      known=[(SHOP, SHOP_PSK)], color="purple"))
    hmi = t.device("client", "HMI-01", P(126, 28),
                   E.client_config("hmi01", mode="dhcp",
                                   known=[(TOOLS, TOOLS_PSK)], color="red"))
    cnc = t.device("client", "TOOL-CNC2", P(92, 74),
                   E.client_config("toolcnc2", mode="dhcp",
                                   known=[(TOOLS, TOOLS_PSK)], color="red"))
    scan = t.device("client", "Scanner-Dock", P(94, 90),
                    E.client_config("scannerdock", mode="dhcp",
                                    known=[(SHOP, SHOP_PSK)], color="purple"))

    # ---- cabling -----------------------------------------------------------
    t.link(isp, "e0", r1, "eth0", lid="l-wan")
    t.link(r1, "eth1", sw1, "1", lid="l-trunk", width=6, color="black")
    t.link(ap_lobby, "eth0", sw1, "2", lid="l-aplobby")
    t.link(ap_off1, "eth0", sw1, "3", lid="l-apoff1")
    t.link(srv, "e0", sw1, "4", lid="l-srv")
    t.link(pc_acct, "e0", sw1, "5", lid="l-pcacct")
    t.link(pc_ship, "e0", sw1, "6", lid="l-pcship")
    t.link(laptop, "e0", ap_off1, "1", lid="l-wifi-laptop",
           assoc={"ssid": CORP, "psk": CORP_PSK, "verified": True})
    t.link(guest, "e0", ap_lobby, "1", lid="l-wifi-guest",
           assoc={"ssid": GUEST, "psk": GUEST_PSK, "verified": True})

    # ---- annotation --------------------------------------------------------
    t.text("IDF / MDF - R1, SW1 and the\nexisting office APs live here.\n"
           "SW1 ports 7-10 are spare drops\nrun to the shop wall.",
           P(46.5, 2.0), size=13)
    t.text("SHOP FLOOR - no wireless coverage today.\n"
           "Wired drops reach the demising wall only.",
           P(70, 34), size=17)
    t.text("Scale: one fine grid square = 2 ft", P(0, 100.0), size=13)

    for name, fx, fy, room in SURVEY:
        t.text("%s\n%s" % (name, room), (P(fx, fy)[0] - 2.6, P(fx, fy)[1] - 3.6), size=13)

    for name, fx, fy, note in RFOS:
        t.text(note, (P(fx, fy)[0] - 5.0, P(fx, fy)[1] + 2.8), size=12)
    for name, fx, fy, note, power in RFJS:
        t.text(note, (P(fx, fy)[0] - 7.0, P(fx, fy)[1] + 2.8), size=12)

    t.fit()
    return t


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def with_shop_aps(topo_dict, aps, tx=3):
    t2 = json.loads(json.dumps(topo_dict))
    for i, (name, fx, fy, ch24, ch5) in enumerate(aps):
        cx, cy = E.ft(P(fx, fy)[0]), E.ft(P(fx, fy)[1])
        x, y = E.anchor_for_center("switch", cx, cy)
        t2["devices"].append({
            "id": "dev_shopap%d" % i, "type": "switch",
            "x": round(x), "y": round(y), "hostname": name,
            "config": {"kind": "ap", "ports": 20,
                       "portConfig": {"eth0": {"mode": "trunk", "native": 99,
                                               "allowed": "all"}},
                       "ssids": [ssid(SHOP, SHOP_PSK, V_SHOP),
                                 ssid(TOOLS, TOOLS_PSK, V_TOOLS)],
                       "bssid": "02:AA:BB:CC:0%d:EE" % i, "txPower": tx,
                       "channel": ch24,
                       "band5": {"enabled": True, "txPower": tx, "channel": ch5},
                       "beaconsEnabled": True},
            "advanced": True,
        })
    return t2


def report(t):
    topo = t.t
    pts = [("%s %s" % (n, room), P(fx, fy)[0], P(fx, fy)[1])
           for n, fx, fy, room in SURVEY]

    E.print_survey("Part 2 - STARTER (office APs only)", E.survey(topo, pts))

    same_ch = [(n, x, y, 6, 36) for n, x, y, _c, _c5 in REF_SHOP_APS]
    E.print_survey("Part 2 - reference 4-AP shop plan, ALL on ch 6 / 36",
                   E.survey(with_shop_aps(topo, same_ch), pts))
    E.print_survey("Part 2 - reference 4-AP shop plan, channels 1/6/11 + clean 5 GHz",
                   E.survey(with_shop_aps(topo, REF_SHOP_APS), pts))

    x0, y0 = P(0, 0)
    x1, y1 = P(170, 96)
    print("\n== Coverage raster (. = 0 bars .. @ = 4 bars), 4 ft cells")
    for label, tv in (("starter", topo),
                      ("reference shop plan, clean channels",
                       with_shop_aps(topo, REF_SHOP_APS))):
        lines, stats = E.coverage_grid(tv, x0, y0, x1, y1, step=4.0)
        print("\n-- %s: %s%% usable (>= 2 bars)" % (label, stats["pct"]))
        for ln in lines:
            print("   " + ln)

    shop_pts = []
    fy = 4.0
    while fy <= 92:
        fx = 70.0
        while fx <= 166:
            shop_pts.append(("shop", P(fx, fy)[0], P(fx, fy)[1]))
            fx += 4
        fy += 4
    for label, tv in (("starter", topo),
                      ("reference plan", with_shop_aps(topo, REF_SHOP_APS))):
        rows = E.survey(tv, shop_pts)
        good = sum(1 for r in rows if r["usable"])
        print("shop floor usable, %s: %d/%d (%.0f%%)"
              % (label, good, len(rows), 100.0 * good / len(rows)))


def main():
    os.makedirs(OUT, exist_ok=True)
    t = build()
    payload = t.payload(lab="ITS-2300 WiFi Part 2",
                        ws_name="WiFi 2 - Enterprise Coverage")

    ok, why = E.roundtrip_ok(payload)
    print("round-trip validation: %s (%s)" % ("PASS" if ok else "FAIL", why))
    if not ok:
        raise SystemExit(1)

    url = E.encode_url(payload)
    with open(os.path.join(OUT, "part2.url"), "w", encoding="utf-8") as f:
        f.write(url + "\n")
    with open(os.path.join(OUT, "part2.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1)
    print("devices=%d links=%d walls=%d zones=%d texts=%d  url=%d chars"
          % (len(t.t["devices"]), len(t.t["links"]), len(t.t["walls"]),
             len(t.t["zones"]), len(t.t["texts"]), len(url)))

    report(t)


if __name__ == "__main__":
    main()
