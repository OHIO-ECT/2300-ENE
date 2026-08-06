"""
Build the Part 1 (home WiFi) ENE starter project, then verify - against a
port of ENE's own RF model - that the coverage story the lab depends on is
actually what the emulator will produce:

  * the ISP-supplied gateway AP lives in the garage and cannot be relocated
  * the west half of the house is comfortably covered
  * the east wing (bedroom 2, hall bath, master suite) is NOT usable
  * exactly one of the three wired data drops fixes it

Run:  python tools/build_part1.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enelib as E
from plan_home import P, ROOMS, WALLS, RFOS, SURVEY, DROPS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

SSID = "Bobcat-Home"
PSK = "GoBobcats2026"

LAN = "192.168.1.0/24"
LAN_MASK = "255.255.255.0"
LAN_GW = "192.168.1.254"
POOL_START = "192.168.1.100"
POOL_END = "192.168.1.199"
DNS1 = "209.18.47.61"
DNS2 = "209.18.47.62"
WAN_IP = "24.95.52.37"
WAN_GW = "24.95.52.1"

GW_AP_TX = 4          # the ISP gateway ships at High transmit power


def build():
    t = E.Topo(physical_scale=True, advanced=True)
    t.t["counters"] = {"client": 4, "server": 1, "router": 2, "firewall": 1,
                       "switch": 2, "cloud": 2, "zone": 20, "snm": 1, "ap": 2}

    # ---- rooms (zones sit under the walls, so they read as a floor plan) ---
    # The room tints are the floor plan: zones render beneath the walls, so
    # the project reads as a plan the moment the link opens.
    for name, x0, y0, x1, y1, color in ROOMS:
        a, b = P(x0, y0), P(x1, y1)
        t.zone(name, a[0], a[1], b[0], b[1], color=color, label_pos="top-left")

    # ---- walls -------------------------------------------------------------
    for material, pts in WALLS:
        t.wall_run([P(*p) for p in pts], material=material)

    # ---- RF obstructions ---------------------------------------------------
    for name, fx, fy, note in RFOS:
        t.device("rfo", name, P(fx, fy), {})

    # ---- network -----------------------------------------------------------
    isp = t.device("cloud", "Spectrum", P(6, -14),
                   {"ispId": "spectrum", "mac": "52:54:00:11:22:01"},
                   labelPos="top")

    gw = t.device("router", "HomeGW", P(5, 13), {
        "interfaces": {
            "eth0": {"description": "WAN (Spectrum cable)",
                     "static": {"ip": WAN_IP, "mask": LAN_MASK},
                     "adminUp": True, "mac": "52:54:00:11:22:02"},
            "eth1": {"description": "Home LAN",
                     "static": {"ip": LAN_GW, "mask": LAN_MASK},
                     "adminUp": True, "mac": "52:54:00:11:22:03"},
        },
        "staticRoutes": [{"id": "homegw-def", "destination": "0.0.0.0/0",
                          "nextHop": WAN_GW}],
        "nat": {"enabled": True, "rules": [
            {"id": "homegw-nat0", "ruleNumber": 10, "outboundInterface": "eth0",
             "sourceNetwork": LAN, "translation": "masquerade"}]},
        "dhcpServer": {"enabled": True, "pools": [
            {"iface": "eth1", "enabled": True, "subnet": LAN,
             "defaultGateway": LAN_GW, "dnsServer": DNS1, "dnsServer2": DNS2,
             "leaseDurationSec": 86400, "domainName": "home.arpa",
             "poolStart": POOL_START, "poolEnd": POOL_END}]},
    }, advanced=True, labelPos="center")

    sw = t.device("switch", "SW1", P(5, 22), {
        "ports": 8,
        "portConfig": {
            "1": {"mode": "access", "vlan": 1, "description": "HomeGW eth1"},
            "2": {"mode": "access", "vlan": 1, "description": "GW-AP eth0"},
            "3": {"mode": "access", "vlan": 1, "description": "drop D1 - living room"},
            "4": {"mode": "access", "vlan": 1, "description": "drop D2 - hall closet"},
            "5": {"mode": "access", "vlan": 1, "description": "drop D3 - garage bench"},
            "6": {"mode": "access", "vlan": 1, "description": "PC-Office"},
        },
        "hideUnusedPortLabels": True,
    }, labelPos="center")

    ap1 = t.ap("GW-AP", P(19.5, 16.5),
               ssids=[{"name": SSID, "psk": PSK, "vlan": 1}],
               tx=GW_AP_TX, channel=6, band5=True, band5_tx=GW_AP_TX,
               band5_channel=36, labelPos="center")

    laptop = t.device("client", "Laptop", P(41, 9),
                      E.client_config("laptop", mode="dhcp",
                                      known=[(SSID, PSK)], color="blue"))
    tv = t.device("client", "Smart-TV", P(37.5, 14),
                  E.client_config("smarttv", mode="dhcp",
                                  known=[(SSID, PSK)], color="purple"))
    pc = t.device("client", "PC-Office", P(55, 8),
                  E.client_config("pcoffice", mode="dhcp", color="green"))

    # ---- cabling -----------------------------------------------------------
    t.link(isp, "e0", gw, "eth0", lid="l-wan")
    t.link(gw, "eth1", sw, "1", lid="l-lan")
    t.link(ap1, "eth0", sw, "2", lid="l-ap1")
    t.link(pc, "e0", sw, "6", lid="l-pc")
    # Both wireless clients start associated to the gateway AP.
    t.link(laptop, "e0", ap1, "1", lid="l-wifi-laptop",
           assoc={"ssid": SSID, "psk": PSK, "verified": True})
    t.link(tv, "e0", ap1, "2", lid="l-wifi-tv",
           assoc={"ssid": SSID, "psk": PSK, "verified": True})

    # ---- annotation --------------------------------------------------------
    t.text("ISP demarc - the coax enters here.\n"
           "HomeGW + GW-AP are the ISP's box.\nDO NOT MOVE THEM.",
           P(1.5, 4.0), size=15)
    t.text("Scale: one fine grid square = 2 ft", P(1.0, 44.0), size=13)

    for name, fx, fy, room in SURVEY:
        t.text("%s\n%s" % (name, room), (P(fx, fy)[0] - 2.4, P(fx, fy)[1] - 3.4), size=13)
    for name, fx, fy, room in DROPS:
        t.text("[%s] spare RJ45\n%s" % (name, room),
               (P(fx, fy)[0] - 3.2, P(fx, fy)[1] - 2.4), size=12)

    t.fit()
    return t, {"ap1": ap1, "laptop": laptop, "sw": sw}


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def add_candidate_ap(topo_dict, name, fx, fy, tx=3, channel=6, b5_channel=36):
    """Drop a hypothetical second AP into a COPY of the topology and report."""
    t2 = json.loads(json.dumps(topo_dict))
    cx, cy = E.ft(P(fx, fy)[0]), E.ft(P(fx, fy)[1])
    x, y = E.anchor_for_center("switch", cx, cy)
    t2["devices"].append({
        "id": "dev_candidate", "type": "switch", "x": round(x), "y": round(y),
        "hostname": name,
        "config": {"kind": "ap", "ports": 20,
                   "portConfig": {"eth0": {"mode": "access", "vlan": 1}},
                   "ssids": [{"name": SSID, "psk": PSK, "vlan": 1}],
                   "bssid": "02:AA:BB:CC:DD:EE", "txPower": tx, "channel": channel,
                   "band5": {"enabled": True, "txPower": tx, "channel": b5_channel},
                   "beaconsEnabled": True},
        "advanced": True,
    })
    return t2


def report(t):
    topo = t.t
    pts = [("%s %s" % (n, room), P(fx, fy)[0], P(fx, fy)[1])
           for n, fx, fy, room in SURVEY]

    E.print_survey("Part 1 - STARTER (GW-AP only, TX=%d)" % GW_AP_TX,
                   E.survey(topo, pts))

    for name, fx, fy, room in DROPS:
        cand = add_candidate_ap(topo, "AP2", fx, fy, tx=3, channel=6, b5_channel=36)
        E.print_survey("Part 1 - AP2 at %s (%s), ch 6 / 36 (co-channel with GW-AP)"
                       % (name, room), E.survey(cand, pts))

    best = DROPS[1]
    cand = add_candidate_ap(topo, "AP2", best[1], best[2], tx=3, channel=11, b5_channel=149)
    E.print_survey("Part 1 - AP2 at %s (%s), ch 11 / 149 (clean channels)"
                   % (best[0], best[3]), E.survey(cand, pts))

    print("\n== Coverage raster (. = 0 bars .. @ = 4 bars), 2 ft cells")
    x0, y0 = P(0, 0)
    x1, y1 = P(76, 40)
    for label, topo_v in (("starter", topo),
                          ("with AP2 at D2 ch 11", cand)):
        lines, stats = E.coverage_grid(topo_v, x0, y0, x1, y1, step=2.0)
        print("\n-- %s: %s%% of the floor area is usable (>= 2 bars)" % (label, stats["pct"]))
        for ln in lines:
            print("   " + ln)


def main():
    os.makedirs(OUT, exist_ok=True)
    t, refs = build()
    payload = t.payload(lab="ITS-2300 WiFi Part 1",
                        ws_name="WiFi 1 - Home Coverage")

    ok, why = E.roundtrip_ok(payload)
    print("round-trip validation: %s (%s)" % ("PASS" if ok else "FAIL", why))
    if not ok:
        raise SystemExit(1)

    url = E.encode_url(payload)
    with open(os.path.join(OUT, "part1.url"), "w", encoding="utf-8") as f:
        f.write(url + "\n")
    with open(os.path.join(OUT, "part1.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1)
    print("devices=%d links=%d walls=%d zones=%d texts=%d  url=%d chars"
          % (len(t.t["devices"]), len(t.t["links"]), len(t.t["walls"]),
             len(t.t["zones"]), len(t.t["texts"]), len(url)))

    report(t)


if __name__ == "__main__":
    main()
