"""
enelib - a small Python mirror of the parts of ENE (the ECT / Ohio University
Educational Network Emulator, https://www.its.ohio.edu/ene) that this lab
depends on:

  * the topology JSON schema (v=2) and its lz-string URL state code
  * the WiFi RF model in "Physical Scale" mode (12.5 px per foot)

The RF model here is a line-by-line port of the JavaScript in ENE's app.js
(Topology module, sections W1/W2/W6/D2/D3). It exists so the lab author can
*verify* that a starter topology actually produces the intended coverage
pattern (which rooms are usable, which are dead, where a second AP fixes it)
before publishing the ENE link.

If ENE's model changes, re-check the constants at the top of this file
against app.js.
"""

import json
import math

import lzstring

# ---------------------------------------------------------------------------
# Physical scale (ENE "Physical Scale (2 ft Grid)" mode, topology.physicalScale)
# ---------------------------------------------------------------------------

PX_PER_FOOT = 12.5          # the fine 25 px snap grid square = 2 ft
PHYS_REF_FT = 10.0          # log-distance path-loss anchor
PHYS_REF_RSSI = -48.0
PHYS_PLE_DB = 32.0          # 10 * path-loss exponent 3.2 (a walled office)

WIFI_BAND5_WALL_FACTOR = 1.6    # 5 GHz penetrates walls ~1.6x worse
WIFI_COCHANNEL_MAX_DB = 22.0    # peak penalty from one strong co-channel neighbor
WIFI_COCHANNEL_CAP_DB = 32.0

RFO_RADIUS = 30.0           # px - the baseline half-radius (a 60x60 RF object)
RFO_MAX_ATTEN_DB = 25.0     # dB at the cone center just past the obstruction
RFO_FALLOFF_DIST = 600.0    # px - shadow length for a default-sized obstruction
RFO_SHADOW_LEN_MAX_RATIO = 3.0

RFJ_MAX_ATTEN_DB = 55.0
RFJ_MAX_RANGE = 266.0

# W11: RF obstructions and jammers are the only devices whose SIZE is
# physical. Dragging one bigger widens the shadow it throws / stretches the
# area it jams. Absent w/h means the legacy 60x60 box, so pre-W11 projects
# compute identically.
RF_DEFAULT_SIZE = 60.0
RF_MIN_SIZE = 20.0
RF_MAX_SIZE = 600.0


def is_rf_object(dev):
    return dev.get("type") in ("rfo", "rfj")


def rf_geom(dev):
    """Rendered footprint of an RF object, matching Topology.rfGeom."""
    w = dev.get("w")
    h = dev.get("h")
    w = float(w) if isinstance(w, (int, float)) else RF_DEFAULT_SIZE
    h = float(h) if isinstance(h, (int, float)) else RF_DEFAULT_SIZE
    w = max(RF_MIN_SIZE, min(RF_MAX_SIZE, w))
    h = max(RF_MIN_SIZE, min(RF_MAX_SIZE, h))
    sc = dev.get("iconScale")
    if isinstance(sc, (int, float)) and sc != 1:
        sc = max(0.2, min(1.0, float(sc)))
        w, h = float(js_round(w * sc)), float(js_round(h * sc))
    return w, h


def rfo_effective_radius(rfo, ux, uy):
    """Half-width of the silhouette perpendicular to the AP -> RFO direction."""
    w, h = rf_geom(rfo)
    a, b = w / 2.0, h / 2.0
    return math.sqrt(a * a * uy * uy + b * b * ux * ux)


def rfo_shadow_length(rfo, ux, uy):
    ratio = rfo_effective_radius(rfo, ux, uy) / RFO_RADIUS
    if not math.isfinite(ratio) or ratio <= 0:
        ratio = 1.0
    return RFO_FALLOFF_DIST * min(ratio, RFO_SHADOW_LEN_MAX_RATIO)


def rfj_size_scale(jammer):
    w, h = rf_geom(jammer)
    sx, sy = w / RF_DEFAULT_SIZE, h / RF_DEFAULT_SIZE
    return (sx if sx > 0 else 1.0), (sy if sy > 0 else 1.0)

# Material -> default dB, straight out of ENE's WALL_MATERIALS table.
WALL_MATERIALS = {
    "glass": 2,
    "drywall": 3,
    "wood": 4,
    "brick": 8,
    "concrete": 12,
}

WIFI_CHANNELS_24 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
WIFI_CHANNELS_5 = [36, 40, 44, 48, 149, 153, 157, 161, 165]


def ft(feet):
    """Feet -> ENE canvas pixels."""
    return feet * PX_PER_FOOT


def px_to_ft(px):
    return px / PX_PER_FOOT


def js_round(v):
    """JavaScript Math.round: halves go toward +Infinity (Python's round() does not)."""
    return math.floor(v + 0.5)


# ---------------------------------------------------------------------------
# Device geometry. ENE anchors a device at its top-left and computes an RF
# center per type; get this wrong and every distance is off by half an icon.
# ---------------------------------------------------------------------------

CENTER_OFFSETS = {
    "client": (40, 30),
    "server": (30, 40),
    "cloud": (62.5, 37.5),
    "rfo": (30, 30),
    "rfj": (30, 30),
}
DEFAULT_CENTER_OFFSET = (40, 40)     # switch (incl. APs), router, firewall


def center_offset(dtype):
    return CENTER_OFFSETS.get(dtype, DEFAULT_CENTER_OFFSET)


def anchor_for_center(dtype, cx, cy):
    """Top-left x/y that puts this device type's RF center at (cx, cy)."""
    ox, oy = center_offset(dtype)
    return cx - ox, cy - oy


def device_center(dev):
    if is_rf_object(dev):
        w, h = rf_geom(dev)
        return dev["x"] + w / 2.0, dev["y"] + h / 2.0
    ox, oy = center_offset(dev["type"])
    return dev["x"] + ox, dev["y"] + oy


# ---------------------------------------------------------------------------
# Signal model
# ---------------------------------------------------------------------------

def wifi_signal_rssi(dist_px, tx_power=3, band="24"):
    """Distance -> RSSI dBm, physical-scale curve. Mirrors Topology.wifiSignalRssi."""
    lvl = int(tx_power) or 3
    bonus = (lvl - 3) * 8
    feet = max(1.0, px_to_ft(dist_px))
    dec = math.log10(feet / PHYS_REF_FT)
    rssi = js_round(PHYS_REF_RSSI - PHYS_PLE_DB * dec) + bonus
    if band == "5":
        rssi += js_round(6 - 10 * dec)
    return rssi


def wifi_signal_bars(rssi):
    if rssi >= -50:
        return 4
    if rssi >= -60:
        return 3
    if rssi >= -70:
        return 2
    if rssi >= -80:
        return 1
    return 0


def _cross(ox, oy, px, py, qx, qy):
    return (px - ox) * (qy - oy) - (py - oy) * (qx - ox)


def segments_intersect(a, b, c, d):
    """ENE's segment-segment test, including the touching/collinear cases."""
    d1 = _cross(c[0], c[1], d[0], d[1], a[0], a[1])
    d2 = _cross(c[0], c[1], d[0], d[1], b[0], b[1])
    d3 = _cross(a[0], a[1], b[0], b[1], c[0], c[1])
    d4 = _cross(a[0], a[1], b[0], b[1], d[0], d[1])
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True

    def on_seg(p, q, r):
        return (min(p[0], q[0]) <= r[0] <= max(p[0], q[0]) and
                min(p[1], q[1]) <= r[1] <= max(p[1], q[1]))

    if d1 == 0 and on_seg(c, d, a):
        return True
    if d2 == 0 and on_seg(c, d, b):
        return True
    if d3 == 0 and on_seg(a, b, c):
        return True
    if d4 == 0 and on_seg(a, b, d):
        return True
    return False


def wall_attenuation(ap_c, peer_c, walls):
    total = 0.0
    for w in walls:
        db = w.get("blockDb", 3)
        if db <= 0:
            continue
        a = (w["a"]["x"], w["a"]["y"])
        b = (w["b"]["x"], w["b"]["y"])
        if segments_intersect(ap_c, peer_c, a, b):
            total += db
    return total


def one_rfo_attenuation(ap_c, rfo_c, peer_c, rfo=None):
    dx = rfo_c[0] - ap_c[0]
    dy = rfo_c[1] - ap_c[1]
    d_ap_rfo = math.hypot(dx, dy)
    if d_ap_rfo < 1:
        return 0.0
    ux, uy = dx / d_ap_rfo, dy / d_ap_rfo
    t = (peer_c[0] - ap_c[0]) * ux + (peer_c[1] - ap_c[1]) * uy
    if t <= d_ap_rfo:
        return 0.0                     # peer is in front of / beside the obstruction
    clx = ap_c[0] + ux * t
    cly = ap_c[1] + uy * t
    perp = math.hypot(peer_c[0] - clx, peer_c[1] - cly)
    r = RFO_RADIUS if rfo is None else rfo_effective_radius(rfo, ux, uy)
    half_w = r * (t / d_ap_rfo)
    if perp >= half_w:
        return 0.0                     # outside the shadow cone
    center_weight = 1 - (perp / half_w)
    shadow_len = (RFO_FALLOFF_DIST if rfo is None
                  else rfo_shadow_length(rfo, ux, uy))
    dist_weight = max(0.0, 1 - (t - d_ap_rfo) / shadow_len)
    return RFO_MAX_ATTEN_DB * center_weight * dist_weight


def rfo_attenuation(ap_c, peer_c, devices):
    return sum(one_rfo_attenuation(ap_c, device_center(d), peer_c, d)
               for d in devices if d["type"] == "rfo")


def _rfj_angle_gate(pattern, heading_deg, bearing_deg):
    if pattern == "circle":
        return 1

    def in_lobe(center_deg, half_deg):
        diff = ((bearing_deg - center_deg + 540) % 360) - 180
        return 1 if abs(diff) <= half_deg else 0

    if pattern == "cone":
        return in_lobe(heading_deg, 45)
    if pattern == "figure8":
        return max(in_lobe(heading_deg, 45), in_lobe(heading_deg + 180, 45))
    if pattern == "cross":
        return max(in_lobe(heading_deg + a, 30) for a in (0, 90, 180, 270))
    return 0


def rfj_attenuation(peer_c, devices):
    total = 0.0
    for d in devices:
        if d["type"] != "rfj":
            continue
        jam = (d.get("config") or {}).get("jamming") or {}
        if not jam.get("on"):
            continue
        lvl = min(5, max(1, int(jam.get("txPower", 3) or 3)))
        scale = lvl / 3.0
        rng = RFJ_MAX_RANGE * scale
        jc = device_center(d)
        sx, sy = rfj_size_scale(d)
        ddx, ddy = (peer_c[0] - jc[0]) / sx, (peer_c[1] - jc[1]) / sy
        dist = math.hypot(ddx, ddy)
        if dist >= rng:
            continue
        bearing = math.degrees(math.atan2(ddy, ddx))
        if not _rfj_angle_gate(jam.get("pattern", "circle"), jam.get("heading", 0) or 0, bearing):
            continue
        total += RFJ_MAX_ATTEN_DB * scale * (1 - dist / rng)
    return total


def is_ap(dev):
    return dev["type"] == "switch" and (dev.get("config") or {}).get("kind") == "ap"


def ap_band24_enabled(ap):
    return not (ap.get("config") or {}).get("radio24Disabled")


def ap_band5_enabled(ap):
    b5 = (ap.get("config") or {}).get("band5")
    return bool(b5 and b5.get("enabled"))


def ap_band_tx_power(ap, band):
    cfg = ap.get("config") or {}
    if band == "5":
        return int(((cfg.get("band5") or {}).get("txPower")) or 3)
    return int(cfg.get("txPower") or 3)


def ap_channel(ap, band):
    cfg = ap.get("config") or {}
    if band == "5":
        return int((cfg.get("band5") or {}).get("channel") or 36)
    return int(cfg.get("channel") or 6)


def channel_overlap_factor(band, c1, c2):
    if band == "5":
        return 1.0 if c1 == c2 else 0.0
    d = abs(c1 - c2)
    return 0.0 if d >= 5 else (5 - d) / 5.0


def band_rssi_raw(ap, peer_c, band, topo):
    ap_c = device_center(ap)
    dist = math.hypot(ap_c[0] - peer_c[0], ap_c[1] - peer_c[1])
    walls = wall_attenuation(ap_c, peer_c, topo["walls"])
    wloss = walls * WIFI_BAND5_WALL_FACTOR if band == "5" else walls
    return (wifi_signal_rssi(dist, ap_band_tx_power(ap, band), band)
            - rfo_attenuation(ap_c, peer_c, topo["devices"])
            - wloss
            - rfj_attenuation(peer_c, topo["devices"]))


def cochannel_penalty_db(serving_ap, peer_c, band, topo):
    my_ch = ap_channel(serving_ap, band)
    total = 0.0
    for other in topo["devices"]:
        if other is serving_ap or not is_ap(other):
            continue
        enabled = ap_band5_enabled(other) if band == "5" else ap_band24_enabled(other)
        if not enabled:
            continue
        ov = channel_overlap_factor(band, my_ch, ap_channel(other, band))
        if ov <= 0:
            continue
        strength = (band_rssi_raw(other, peer_c, band, topo) + 85) / 40.0
        if strength <= 0:
            continue
        total += WIFI_COCHANNEL_MAX_DB * min(1.0, strength) * ov
    return min(total, WIFI_COCHANNEL_CAP_DB)


def signal_at(ap, peer_c, topo, band=None):
    """{distance_ft, rssi, bars, band, in_range, wall_loss, cochannel} at a point."""
    ap_c = device_center(ap)
    dist = math.hypot(ap_c[0] - peer_c[0], ap_c[1] - peer_c[1])
    atten = rfo_attenuation(ap_c, peer_c, topo["devices"])
    walls = wall_attenuation(ap_c, peer_c, topo["walls"])
    jam = rfj_attenuation(peer_c, topo["devices"])

    if band in ("24", "5"):
        bands = [band]
    else:
        bands = []
        if ap_band24_enabled(ap):
            bands.append("24")
        if ap_band5_enabled(ap):
            bands.append("5")

    best = None
    for b in bands:
        wloss = walls * WIFI_BAND5_WALL_FACTOR if b == "5" else walls
        coch = cochannel_penalty_db(ap, peer_c, b, topo)
        rssi = wifi_signal_rssi(dist, ap_band_tx_power(ap, b), b) - atten - wloss - jam - coch
        if best is None or rssi > best["rssi"]:
            best = {"band": b, "rssi": rssi, "wall_loss": wloss, "cochannel": coch}
    if best is None:
        best = {"band": band or "24", "rssi": -200, "wall_loss": walls, "cochannel": 0}

    return {
        "distance_ft": px_to_ft(dist),
        "rssi": best["rssi"],
        "bars": wifi_signal_bars(best["rssi"]),
        "band": best["band"],
        "in_range": wifi_signal_bars(best["rssi"]) >= 2,
        "wall_loss": best["wall_loss"],
        "rfo_loss": atten,
        "cochannel": best["cochannel"],
    }


def best_signal_at(peer_c, topo, band=None):
    """Strongest AP at a point: (ap, signal-dict) or (None, None)."""
    best_ap, best_sig = None, None
    for d in topo["devices"]:
        if not is_ap(d):
            continue
        sig = signal_at(d, peer_c, topo, band)
        if best_sig is None or sig["rssi"] > best_sig["rssi"]:
            best_ap, best_sig = d, sig
    return best_ap, best_sig


def client_center_at(fx, fy):
    """RF center of a client icon dropped so that its center lands on (fx, fy) feet."""
    return (ft(fx), ft(fy))


# ---------------------------------------------------------------------------
# Topology construction helpers
# ---------------------------------------------------------------------------

class Topo:
    def __init__(self, physical_scale=True, advanced=True, pan=(0, 0), zoom=1.0):
        self.t = {
            "v": 2,
            "canvas": {"pan": {"x": pan[0], "y": pan[1]}, "zoom": zoom},
            "counters": {"client": 1, "server": 1, "router": 1, "firewall": 1,
                         "switch": 1, "cloud": 1, "zone": 1, "snm": 1},
            "devices": [],
            "links": [],
            "zones": [],
            "texts": [],
            "walls": [],
            "advanced": advanced,
        }
        if physical_scale:
            self.t["physicalScale"] = True
        self._n = 0

    # -- ids -----------------------------------------------------------------
    def _id(self, prefix):
        self._n += 1
        return "%s_%04x" % (prefix, 0x1000 + self._n * 7919 % 0xEF00)

    # -- devices -------------------------------------------------------------
    def device(self, dtype, hostname, center_ft, config=None, **extra):
        """Place a device by its RF CENTER in feet."""
        cx, cy = ft(center_ft[0]), ft(center_ft[1])
        x, y = anchor_for_center(dtype, cx, cy)
        d = {
            "id": self._id("dev"),
            "type": dtype,
            "x": round(x),
            "y": round(y),
            "hostname": hostname,
            "config": config if config is not None else {},
        }
        d.update(extra)
        self.t["devices"].append(d)
        return d

    def ap(self, hostname, center_ft, ssids, *, tx=3, channel=None, band5=True,
           band5_tx=3, band5_channel=None, ports=20, port_config=None,
           advanced=True, beacons=True, **extra):
        cfg = {
            "kind": "ap",
            "ports": ports,
            "portConfig": port_config or {"eth0": {"mode": "access", "vlan": 1}},
            "ssids": ssids,
            "bssid": _bssid(hostname),
            "txPower": tx,
            "beaconsEnabled": beacons,
            "hideWiredUplink": False,
        }
        if channel is not None:
            cfg["channel"] = channel
        if band5:
            b5 = {"enabled": True, "txPower": band5_tx}
            if band5_channel is not None:
                b5["channel"] = band5_channel
            cfg["band5"] = b5
        else:
            cfg["band5"] = {"enabled": False, "txPower": band5_tx}
        return self.device("switch", hostname, center_ft, cfg, advanced=advanced, **extra)

    def link(self, a_dev, a_port, b_dev, b_port, lid=None, **extra):
        l = {
            "id": lid or self._id("lnk"),
            "a": {"deviceId": a_dev["id"], "port": str(a_port)},
            "b": {"deviceId": b_dev["id"], "port": str(b_port)},
        }
        l.update(extra)
        self.t["links"].append(l)
        return l

    # -- annotations ---------------------------------------------------------
    def wall(self, a_ft, b_ft, material="drywall", db=None, label=None):
        w = {
            "id": self._id("wall"),
            "a": {"x": round(ft(a_ft[0])), "y": round(ft(a_ft[1]))},
            "b": {"x": round(ft(b_ft[0])), "y": round(ft(b_ft[1]))},
            "blockDb": WALL_MATERIALS[material] if db is None else db,
            "material": material,
        }
        if label:
            w["label"] = label
        self.t["walls"].append(w)
        return w

    def wall_run(self, points_ft, material="drywall", db=None, label=None):
        """Chain of wall segments through a list of (fx, fy) points."""
        out = []
        for i in range(len(points_ft) - 1):
            out.append(self.wall(points_ft[i], points_ft[i + 1], material, db, label))
        return out

    def zone(self, label, x0_ft, y0_ft, x1_ft, y1_ft, color="blue",
             label_pos="top-left", zid=None):
        z = {
            "id": zid or self._id("z"),
            "x": round(ft(x0_ft)), "y": round(ft(y0_ft)),
            "w": round(ft(x1_ft - x0_ft)), "h": round(ft(y1_ft - y0_ft)),
            "label": label, "color": color,
            "labelPos": label_pos, "labelOffset": None,
        }
        self.t["zones"].append(z)
        return z

    def text(self, s, at_ft, size=15, align="left", tid=None):
        e = {
            "id": tid or self._id("t"),
            "x": round(ft(at_ft[0])), "y": round(ft(at_ft[1])),
            "text": s, "fontSize": size, "align": align,
        }
        self.t["texts"].append(e)
        return e

    # -- view ----------------------------------------------------------------
    def content_bounds(self):
        xs, ys = [], []

        def add(x, y):
            xs.append(x)
            ys.append(y)

        for d in self.t["devices"]:
            add(d["x"] - 10, d["y"] - 10)
            add(d["x"] + 100, d["y"] + 100)
        for w in self.t["walls"]:
            add(w["a"]["x"], w["a"]["y"])
            add(w["b"]["x"], w["b"]["y"])
        for z in self.t["zones"]:
            add(z["x"], z["y"])
            add(z["x"] + z["w"], z["y"] + z["h"])
        for e in self.t["texts"]:
            add(e["x"] - 10, e["y"] - 20)
            add(e["x"] + 9 * max(len(l) for l in e["text"].split("\n")),
                e["y"] + 20 * (e["text"].count("\n") + 1))
        return min(xs), min(ys), max(xs), max(ys)

    def fit(self, viewport=(1180, 690), pad=24, max_zoom=1.0):
        """Set canvas pan/zoom so the whole project is on screen on open.

        ENE renders with `translate(pan) scale(zoom)`, so screen = pan + world*zoom.
        """
        x0, y0, x1, y1 = self.content_bounds()
        vw, vh = viewport
        zoom = min((vw - 2 * pad) / max(1.0, x1 - x0),
                   (vh - 2 * pad) / max(1.0, y1 - y0), max_zoom)
        zoom = math.floor(zoom * 1000) / 1000.0
        self.t["canvas"]["zoom"] = zoom
        self.t["canvas"]["pan"] = {
            "x": round(pad + (vw - 2 * pad - (x1 - x0) * zoom) / 2 - x0 * zoom),
            "y": round(pad + (vh - 2 * pad - (y1 - y0) * zoom) / 2 - y0 * zoom),
        }
        return zoom

    # -- output --------------------------------------------------------------
    def payload(self, lab, ws_name, ts="2026-08-04T12:00:00.000Z"):
        return {"v": 2, "name": "", "lab": lab, "wsName": ws_name,
                "ts": ts, "topology": self.t}


def _bssid(seed):
    """Stable, obviously-synthetic locally-administered BSSID (02:...)."""
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) & 0xFFFFFFFFFFFF
    b = [(h >> (8 * i)) & 0xFF for i in range(5)]
    return "02:" + ":".join("%02X" % v for v in b)


def client_config(mac_seed, *, mode="dhcp", known=None, color=None, static=None):
    cfg = {"mac": _mac(mac_seed), "mode": mode}
    if static:
        cfg["static"] = static
    if known:
        cfg["knownNetworks"] = [{"ssid": s, "psk": p} for s, p in known]
    if color:
        cfg["color"] = color
    return cfg


def _mac(seed):
    h = 0
    for ch in seed:
        h = (h * 16777619 + ord(ch)) & 0xFFFFFFFF
    b = [(h >> (8 * i)) & 0xFF for i in range(4)]
    return "52:54:00:" + ":".join("%02X" % v for v in b[:3])


# ---------------------------------------------------------------------------
# lz-string state code / URL
# ---------------------------------------------------------------------------

_LZ = lzstring.LZString()
ENE_BASE = "https://www.its.ohio.edu/ene/#"


def strip_for_encode(topology):
    """Mirror of Encoding.stripForEncode - drop values equal to their defaults."""
    t = json.loads(json.dumps(topology))
    c = t.get("canvas")
    if c:
        if c.get("pan") and c["pan"].get("x") == 0 and c["pan"].get("y") == 0:
            del c["pan"]
        if c.get("zoom") == 1:
            del c["zoom"]
    for d in t.get("devices", []):
        if d.get("advanced") is False:
            d.pop("advanced", None)
        for k in ("portPositions", "portLabelOffsets", "signalOffsets"):
            if k in d and not d[k]:
                del d[k]
    for l in t.get("links", []):
        for k in ("suspended", "rateLimit", "color"):
            if k in l and not l[k]:
                del l[k]
        assoc = l.get("assoc")
        if assoc and assoc.get("band") and assoc["band"] != "5":
            del assoc["band"]
    for z in t.get("zones", []):
        if z.get("w") == 240:
            del z["w"]
        if z.get("h") == 160:
            del z["h"]
    for x in t.get("texts", []):
        if x.get("fontFamily") == "sans":
            del x["fontFamily"]
        if x.get("fontSize") == 19:
            del x["fontSize"]
    walls = t.get("walls")
    if isinstance(walls, list):
        for w in walls:
            if w.get("blockDb") == 3:
                del w["blockDb"]
            if not w.get("label"):
                w.pop("label", None)
            if not w.get("material"):
                w.pop("material", None)
        if not walls:
            del t["walls"]
    if not t.get("physicalScale"):
        t.pop("physicalScale", None)
    return t


def encode_payload(payload):
    p = dict(payload)
    p["topology"] = strip_for_encode(p["topology"])
    raw = json.dumps(p, separators=(",", ":"), ensure_ascii=False)
    return _LZ.compressToEncodedURIComponent(raw)


def encode_url(payload):
    return ENE_BASE + encode_payload(payload)


def decode_url(url):
    frag = url.rsplit("#", 1)[-1]
    return json.loads(_LZ.decompressFromEncodedURIComponent(frag))


def roundtrip_ok(payload):
    """Encode then decode; confirm the decoder gets a structurally valid payload."""
    back = decode_url(encode_url(payload))
    if back is None:
        return False, "decode returned None"
    if back.get("v") != 2:
        return False, "payload v != 2"
    t = back.get("topology")
    for field in ("v", "devices", "links", "canvas", "counters"):
        if field not in t:
            return False, "topology missing %s" % field
    if t["v"] != 2:
        return False, "topology v != 2"
    valid_types = {"switch", "client", "server", "cloud", "router",
                   "firewall", "rfo", "rfj", "snm"}
    for d in t["devices"]:
        if not d.get("id") or not d.get("type") or d.get("config") is None:
            return False, "device %r would be dropped by the validator" % d.get("hostname")
        if d["type"] not in valid_types:
            return False, "device %s has invalid type %s" % (d.get("hostname"), d["type"])
    ids = {d["id"] for d in t["devices"]}
    for l in t["links"]:
        if l["a"]["deviceId"] not in ids or l["b"]["deviceId"] not in ids:
            return False, "link %s references a missing device" % l["id"]
    return True, "ok"


def rehydrate(payload):
    """Apply the load-time defaults ENE's Topology.rehydrateDefaults restores."""
    t = payload["topology"]
    t.setdefault("zones", [])
    t.setdefault("texts", [])
    t.setdefault("walls", [])
    for w in t["walls"]:
        w.setdefault("blockDb", 3)
    return t


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def survey(topo, points, band=None):
    """[(name, fx, fy)] -> rows of (name, ap, rssi, bars, dist_ft, walls, coch)."""
    rows = []
    for name, fx, fy in points:
        c = client_center_at(fx, fy)
        ap, sig = best_signal_at(c, topo, band)
        rows.append({
            "name": name, "fx": fx, "fy": fy,
            "ap": ap["hostname"] if ap else "-",
            "rssi": None if sig is None else round(sig["rssi"], 1),
            "bars": 0 if sig is None else sig["bars"],
            "band": "-" if sig is None else sig["band"],
            "dist_ft": None if sig is None else round(sig["distance_ft"], 1),
            "walls": None if sig is None else round(sig["wall_loss"], 1),
            "rfo": None if sig is None else round(sig["rfo_loss"], 1),
            "coch": None if sig is None else round(sig["cochannel"], 1),
            "usable": bool(sig and sig["in_range"]),
        })
    return rows


def print_survey(title, rows):
    print("\n== %s" % title)
    print("  %-26s %-10s %7s %5s %6s %6s %5s %6s %s" %
          ("POINT", "AP", "RSSI", "BARS", "DIST", "WALLS", "RFO", "COCH", "USABLE"))
    for r in rows:
        print("  %-26s %-10s %7s %5s %6s %6s %5s %6s %s" %
              (r["name"], r["ap"], r["rssi"], r["bars"], r["dist_ft"],
               r["walls"], r["rfo"], r["coch"], "yes" if r["usable"] else "NO"))


def coverage_grid(topo, x0, y0, x1, y1, step=2.0, band=None):
    """Coarse raster of usable/unusable coverage, in feet. Returns (rows, stats)."""
    lines = []
    usable = total = 0
    fy = y0
    while fy <= y1:
        row = ""
        fx = x0
        while fx <= x1:
            _, sig = best_signal_at(client_center_at(fx, fy), topo, band)
            total += 1
            if sig is None:
                row += " "
            else:
                bars = sig["bars"]
                row += [".", ":", "+", "#", "@"][bars]
                if bars >= 2:
                    usable += 1
            fx += step
        lines.append(row)
        fy += step
    return lines, {"usable": usable, "total": total,
                   "pct": 0 if not total else round(100.0 * usable / total, 1)}
