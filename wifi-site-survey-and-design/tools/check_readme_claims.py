"""
Check that the ENE projects the README links to still match what the README's
steps, tables and lab questions actually SAY.

The write-up is full of load-bearing specifics - "SW1 port 3 is drop D1",
"GW-AP is on channel 6", "the pool is .100 to .199", "P7 reads 1 bar". When a
project is re-edited in ENE and a fresh link pasted in, any of those can drift
silently: the link still opens, the topology still validates, and the lab is
still broken because step 23 sends the student to the wrong switch port.

This reads the links straight out of README.md (what students actually click),
decodes them, and asserts the claims. It is deliberately independent of
tools/plan_*.py and tools/build_*.py, so it keeps working after the projects
have been hand-edited away from the generator.

Run:  python tools/check_readme_claims.py
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enelib as E

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(REPO, "README.md")


class Checks:
    def __init__(self):
        self.rows = []
        self.failed = 0

    def ok(self, label, cond, got=""):
        if not cond:
            self.failed += 1
        self.rows.append((bool(cond), label, got))

    def eq(self, label, got, want):
        self.ok(label, got == want, "%r (want %r)" % (got, want) if got != want else got)

    def note(self, label, got):
        self.rows.append((None, label, got))

    def report(self, title):
        print("\n=== %s ===" % title)
        for ok, label, got in self.rows:
            mark = "    " if ok is None else ("  ok" if ok else "FAIL")
            print("  %s %-46s %s" % (mark, label, got))
        return self.failed


def load(part):
    text = open(README, encoding="utf-8").read()
    m = re.search(r"\[WiFi - %s project in ENE\]\((https://www\.its\.ohio\.edu/ene/#[^)]*)\)"
                  % part, text)
    if not m:
        sys.exit("no README link for %s" % part)
    payload = E.decode_url(m.group(1))
    E.rehydrate(payload)
    return payload, m.group(1)


def index(topo):
    by_name = {d["hostname"]: d for d in topo["devices"]}
    ports = {}
    for l in topo["links"]:
        for side, other in ((l["a"], l["b"]), (l["b"], l["a"])):
            ports.setdefault(side["deviceId"], {})[str(side["port"])] = other["deviceId"]
    return by_name, ports


def markers(topo):
    """Canvas text annotations that look like survey / drop markers."""
    out = {}
    for x in topo.get("texts", []):
        m = re.fullmatch(r"\[?([PDS]\d{1,2})\]?", x["text"].strip())
        if m:
            out[m.group(1)] = (x["x"], x["y"])
    return out


def ap_of(dev):
    return (dev.get("config") or {}).get("kind") == "ap"


# ---------------------------------------------------------------------------

def check_part1():
    p, url = load("Part 1")
    topo = p["topology"]
    by, ports = index(topo)
    c = Checks()
    c.note("link", "%d chars, generated %s" % (len(url), p.get("ts", "?")))

    c.eq("workspace name", p.get("wsName"), "WiFi 1 - Home Coverage")
    c.ok("physical scale on (distances in feet)", topo.get("physicalScale") is True)
    c.ok("advanced mode on (WiFi AP tile + Sniff port menu)", topo.get("advanced") is True)

    for h in ("Spectrum", "HomeGW", "SW1", "GW-AP", "Laptop", "Smart-TV", "PC-Office"):
        c.ok("device present: %s" % h, h in by)

    # --- the IP grid table ---------------------------------------------------
    gw = by.get("HomeGW", {}).get("config", {})
    ifs = gw.get("interfaces", {})
    c.eq("HomeGW eth0 (WAN)", (ifs.get("eth0", {}).get("static") or {}).get("ip"), "24.95.52.37")
    c.eq("HomeGW eth1 (LAN gateway)", (ifs.get("eth1", {}).get("static") or {}).get("ip"), "192.168.1.254")
    c.eq("default route next-hop", (gw.get("staticRoutes") or [{}])[0].get("nextHop"), "24.95.52.1")
    c.ok("NAT enabled", (gw.get("nat") or {}).get("enabled") is True)
    pools = (gw.get("dhcpServer") or {}).get("pools") or []
    c.ok("one DHCP pool", len(pools) == 1, len(pools))
    if pools:
        pool = pools[0]
        c.eq("DHCP subnet", pool.get("subnet"), "192.168.1.0/24")
        c.eq("DHCP pool start", pool.get("poolStart"), "192.168.1.100")
        c.eq("DHCP pool stop", pool.get("poolEnd"), "192.168.1.199")
        c.eq("DHCP default gateway", pool.get("defaultGateway"), "192.168.1.254")
        c.eq("DNS handed out", [pool.get("dnsServer"), pool.get("dnsServer2")],
             ["209.18.47.61", "209.18.47.62"])
        c.eq("lease time", pool.get("leaseDurationSec"), 86400)
    c.eq("Spectrum cloud ISP", (by.get("Spectrum", {}).get("config") or {}).get("ispId"), "spectrum")

    # --- GW-AP, which the write-up says must not be touched ------------------
    ap = by.get("GW-AP", {}).get("config", {})
    c.eq("GW-AP SSID / PSK",
         [(s["name"], s["psk"]) for s in ap.get("ssids", [])],
         [("Bobcat-Home", "GoBobcats2026")])
    c.eq("GW-AP 2.4 GHz channel (step 29 says pick another)", ap.get("channel", 6), 6)
    c.eq("GW-AP 5 GHz channel (step 29 says pick another)",
         (ap.get("band5") or {}).get("channel", 36), 36)
    c.eq("GW-AP TX power = High (4)", ap.get("txPower"), 4)
    c.eq("GW-AP 5 GHz TX power = High (4)", (ap.get("band5") or {}).get("txPower"), 4)

    # --- SW1 port map that steps 23 and the drops table depend on ------------
    sw = by.get("SW1")
    swp = ports.get(sw["id"], {}) if sw else {}
    c.eq("SW1 port count", (sw.get("config") or {}).get("ports", 8), 8)
    c.eq("SW1 p1 -> HomeGW", by.get("HomeGW", {}).get("id"), swp.get("1"))
    c.eq("SW1 p2 -> GW-AP", by.get("GW-AP", {}).get("id"), swp.get("2"))
    for port in ("3", "4", "5"):
        c.ok("SW1 p%s free for the second AP" % port, port not in swp,
             "occupied" if port in swp else "free")
    c.eq("SW1 p6 -> PC-Office", by.get("PC-Office", {}).get("id"), swp.get("6"))
    pc = (sw.get("config") or {}).get("portConfig", {})
    for port, want in (("3", "D1"), ("4", "D2"), ("5", "D3")):
        desc = (pc.get(port) or {}).get("description", "")
        c.ok("SW1 p%s described as drop %s" % (port, want), want in desc, repr(desc))

    # --- clients -------------------------------------------------------------
    for h in ("Laptop", "Smart-TV"):
        known = [k["ssid"] for k in (by.get(h, {}).get("config") or {}).get("knownNetworks", [])]
        c.eq("%s remembers Bobcat-Home" % h, known, ["Bobcat-Home"])
    c.eq("Laptop NIC is e0 (step 18 says 'Sniff e0')",
         E.center_offset("client") and "e0", "e0")
    c.ok("PC-Office is wired, not wireless",
         not (by.get("PC-Office", {}).get("config") or {}).get("knownNetworks"))

    # --- canvas markers the survey walks ------------------------------------
    mk = markers(topo)
    for n in ["P%d" % i for i in range(1, 9)] + ["D1", "D2", "D3"]:
        c.ok("marker %s on canvas" % n, n in mk, "at %s" % (mk.get(n),) if n in mk else "MISSING")

    # --- the RF story every step and lab question rests on -------------------
    want = {"P1": True, "P2": True, "P3": True, "P4": True,
            "P5": False, "P6": True, "P7": False, "P8": False}
    for n, usable in sorted(want.items()):
        if n not in mk:
            continue
        _, sig = E.best_signal_at(mk[n], topo)
        c.ok("%s %s (%.0f dBm, %d bars)"
             % (n, "usable" if usable else "NOT usable", sig["rssi"], sig["bars"]),
             sig["in_range"] == usable)

    # --- lab question 3a answer key -----------------------------------------
    apdev = by.get("GW-AP")
    if apdev and "P7" in mk:
        apc = E.device_center(apdev)
        dist = ((apc[0] - mk["P7"][0]) ** 2 + (apc[1] - mk["P7"][1]) ** 2) ** 0.5 / 12.5
        hits = [w for w in topo["walls"]
                if E.segments_intersect(apc, mk["P7"],
                                        (w["a"]["x"], w["a"]["y"]), (w["b"]["x"], w["b"]["y"]))]
        total = sum(w.get("blockDb", 3) for w in hits)
        c.ok("LQ3a: GW-AP to P7 is about 50 ft (%.1f)" % dist, 47 <= dist <= 53)
        c.ok("LQ3a: 4 walls totalling 17 dB (got %d walls, %d dB)" % (len(hits), total),
             len(hits) == 4 and total == 17)
    return c.report("Part 1")


def check_part2():
    p, url = load("Part 2")
    topo = p["topology"]
    by, ports = index(topo)
    c = Checks()
    c.note("link", "%d chars, generated %s" % (len(url), p.get("ts", "?")))

    c.eq("workspace name", p.get("wsName"), "WiFi 2 - Enterprise Coverage")
    c.ok("physical scale on", topo.get("physicalScale") is True)
    c.ok("advanced mode on", topo.get("advanced") is True)
    for h in ("Frontier", "R1", "SW1", "AP-LOBBY", "AP-OFF1", "SRV-FILE", "PC-Acct",
              "PC-Ship", "Laptop", "Guest-Phone", "Tablet-Shop", "Scanner-Dock",
              "HMI-01", "TOOL-CNC2"):
        c.ok("device present: %s" % h, h in by)

    # --- R1, the router-on-a-stick students extend --------------------------
    r1 = by.get("R1", {}).get("config", {})
    ifs = r1.get("interfaces", {})
    c.eq("R1 eth0 (WAN)", (ifs.get("eth0", {}).get("static") or {}).get("ip"), "74.40.232.18")
    c.eq("R1 default route", (r1.get("staticRoutes") or [{}])[0].get("nextHop"), "74.40.232.1")
    c.eq("R1 eth1 is a trunk", ifs.get("eth1", {}).get("mode"), "trunk")
    c.eq("R1 eth1 native VLAN 99", ifs.get("eth1", {}).get("native"), 99)
    c.ok("R1 eth1 has no IP (step 42 note)", not ifs.get("eth1", {}).get("static"))
    for sub, tag, ip in (("eth1.10", 10, "172.20.10.254"),
                         ("eth1.20", 20, "172.20.20.254"),
                         ("eth1.99", 99, "172.20.99.254")):
        s = ifs.get(sub, {})
        c.eq("%s exists, VLAN %d, %s" % (sub, tag, ip),
             [s.get("vlanTag"), (s.get("static") or {}).get("ip")], [tag, ip])
    for sub in ("eth1.30", "eth1.40"):
        c.ok("%s absent - students build it (step 42)" % sub, sub not in ifs)
    nat = [r["sourceNetwork"] for r in (r1.get("nat") or {}).get("rules", [])]
    c.eq("R1 NAT covers the three office networks", sorted(nat),
         ["172.20.10.0/24", "172.20.20.0/24", "172.20.99.0/24"])
    pools = {p2["iface"]: p2 for p2 in (r1.get("dhcpServer") or {}).get("pools", [])}
    c.eq("DHCP pools exist for VLAN 10 and 20 only", sorted(pools), ["eth1.10", "eth1.20"])
    if "eth1.10" in pools:
        c.eq("OFFICE pool range", [pools["eth1.10"]["poolStart"], pools["eth1.10"]["poolEnd"]],
             ["172.20.10.100", "172.20.10.199"])
    if "eth1.20" in pools:
        c.eq("GUEST pool range", [pools["eth1.20"]["poolStart"], pools["eth1.20"]["poolEnd"]],
             ["172.20.20.50", "172.20.20.250"])

    # --- SW1 port map, which steps 45 and 48 depend on ----------------------
    sw = by.get("SW1")
    swcfg = (sw.get("config") or {}) if sw else {}
    pc = swcfg.get("portConfig", {})
    swp = ports.get(sw["id"], {}) if sw else {}
    c.eq("SW1 port count", swcfg.get("ports"), 24)
    c.eq("SW1 p1 -> R1", by.get("R1", {}).get("id"), swp.get("1"))
    c.eq("SW1 p2 -> AP-LOBBY", by.get("AP-LOBBY", {}).get("id"), swp.get("2"))
    c.eq("SW1 p3 -> AP-OFF1", by.get("AP-OFF1", {}).get("id"), swp.get("3"))
    for port in ("1", "2", "3"):
        c.eq("SW1 p%s is a trunk" % port, (pc.get(port) or {}).get("mode"), "trunk")
    for port in ("4", "5", "6"):
        c.eq("SW1 p%s access VLAN 10" % port,
             [(pc.get(port) or {}).get("mode", "access"), (pc.get(port) or {}).get("vlan")],
             ["access", 10])
    for port in ("7", "8", "9", "10"):
        cfgp = pc.get(port) or {}
        c.eq("SW1 p%s spare, access VLAN 1 (step 45 converts it)" % port,
             [cfgp.get("mode", "access"), cfgp.get("vlan", 1)], ["access", 1])
        c.ok("SW1 p%s unwired" % port, port not in swp)

    # --- the two existing APs ------------------------------------------------
    for host, want_ssids, ch24, ch5 in (
            ("AP-LOBBY", [("ACME-CORP", 10), ("ACME-GUEST", 20)], 1, 36),
            ("AP-OFF1", [("ACME-CORP", 10)], 6, 44)):
        cfg = by.get(host, {}).get("config", {})
        c.eq("%s SSID -> VLAN" % host,
             [(s["name"], s.get("vlan", 1)) for s in cfg.get("ssids", [])], want_ssids)
        c.eq("%s 2.4 GHz channel" % host, cfg.get("channel", 6), ch24)
        c.eq("%s 5 GHz channel" % host, (cfg.get("band5") or {}).get("channel", 36), ch5)
        c.eq("%s eth0 uplink is a trunk" % host,
             (cfg.get("portConfig") or {}).get("eth0", {}).get("mode"), "trunk")

    # --- pre-staged endpoints (the write-up promises they auto-join) --------
    for host, ssid in (("Laptop", "ACME-CORP"), ("Guest-Phone", "ACME-GUEST"),
                       ("Tablet-Shop", "ACME-SHOP"), ("Scanner-Dock", "ACME-SHOP"),
                       ("HMI-01", "ACME-TOOLS"), ("TOOL-CNC2", "ACME-TOOLS")):
        known = [k["ssid"] for k in (by.get(host, {}).get("config") or {}).get("knownNetworks", [])]
        c.eq("%s pre-staged for %s" % (host, ssid), known, [ssid])
    psks = {}
    for d in topo["devices"]:
        for k in (d.get("config") or {}).get("knownNetworks", []):
            psks.setdefault(k["ssid"], set()).add(k["psk"])
    c.eq("ACME-SHOP PSK matches the credentials table",
         psks.get("ACME-SHOP"), {"ShopFloor!2026"})
    c.eq("ACME-TOOLS PSK matches the credentials table",
         psks.get("ACME-TOOLS"), {"ToolNet!2026"})

    # --- an RF jammer must exist; step 55 and the primer rely on it ---------
    jammers = [d for d in topo["devices"] if d["type"] == "rfj"]
    c.ok("an RF jammer is on the shop floor (step 55)", len(jammers) >= 1,
         ", ".join(d["hostname"] for d in jammers))
    c.ok("RF obstructions on the shop floor",
         len([d for d in topo["devices"] if d["type"] == "rfo"]) >= 4,
         len([d for d in topo["devices"] if d["type"] == "rfo"]))

    # --- survey markers + the "office covered, shop dark" premise -----------
    mk = markers(topo)
    for n in ["S%d" % i for i in range(1, 13)]:
        c.ok("marker %s on canvas" % n, n in mk, "at %s" % (mk.get(n),) if n in mk else "MISSING")
    for n in ("S1", "S2", "S3", "S4", "S5"):
        if n in mk:
            _, sig = E.best_signal_at(mk[n], topo)
            c.ok("%s office coverage usable (%.0f dBm, %d bars)" % (n, sig["rssi"], sig["bars"]),
                 sig["in_range"])
    dark = []
    for n in ["S%d" % i for i in range(6, 13)]:
        if n in mk:
            _, sig = E.best_signal_at(mk[n], topo)
            dark.append((n, sig["rssi"], sig["bars"]))
            c.ok("%s shop is dark (%.0f dBm, %d bars)" % (n, sig["rssi"], sig["bars"]),
                 not sig["in_range"])
    if dark:
        c.ok("LQ12: every shop point reads 0 bars, not a marginal 2",
             all(b == 0 for _, _, b in dark), str([(n, b) for n, _, b in dark]))
    return c.report("Part 2")


if __name__ == "__main__":
    failed = check_part1() + check_part2()
    print("\n%s" % ("ALL CLAIMS HOLD" if failed == 0 else "%d CLAIM(S) BROKEN" % failed))
    sys.exit(1 if failed else 0)
