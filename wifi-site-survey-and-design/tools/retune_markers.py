"""
Nudge survey markers in an already-published ENE project so a student's
reading no longer depends on exactly where they dropped the laptop.

This edits the project the README currently links to - decode, move the named
text markers, re-encode - so every hand edit made in ENE (renamed devices,
resized RF objects, moved gear, pan/zoom) is preserved. Only the listed
markers move.

Run:  python tools/retune_markers.py          # report + write the new URL
"""

import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enelib as E
from plan_home import OX, OY

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "tools", "out")

# marker -> (new local plan feet, what the write-up needs it to read)
MOVES = {
    "P5": ((58.5, 5.5), "unusable"),   # was 1 bar but flipped in 2/49 of the drop area
    "P6": ((45.5, 28.5), "usable"),    # was exactly -70 dBm, flipped in 13/49
}
SLOP_FT = 4.0        # how far off the pin a student realistically lands


def to_px(fx, fy):
    return round((fx + OX) * 12.5), round((fy + OY) * 12.5)


def markers(topo):
    out = {}
    for x in topo.get("texts", []):
        m = re.fullmatch(r"\[?([PDS]\d{1,2})\]?", x["text"].strip())
        if m:
            out[m.group(1)] = x
    return out


def spread(topo, pt):
    lo, hi, n = 999, -999, 9
    r = SLOP_FT * 12.5
    for i in range(n):
        for j in range(n):
            dx = (i / (n - 1) * 2 - 1) * r
            dy = (j / (n - 1) * 2 - 1) * r
            if math.hypot(dx, dy) > r:
                continue
            _, s = E.best_signal_at((pt[0] + dx, pt[1] + dy), topo)
            lo, hi = min(lo, s["rssi"]), max(hi, s["rssi"])
    return lo, hi


def verdict(lo, hi, want):
    if want == "usable":
        return ("always usable", lo >= -70, lo + 70)
    return ("always unusable", hi <= -70.0001, -70 - hi)


def main():
    text = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
    url = re.search(r"\[WiFi - Part 1 project in ENE\]\((https://[^)]*)\)", text).group(1)
    payload = E.decode_url(url)
    E.rehydrate(payload)
    topo = payload["topology"]
    mk = markers(topo)

    print("marker            before (dBm over +/-%.0f ft)      after" % SLOP_FT)
    for name, (dest, want) in MOVES.items():
        el = mk.get(name)
        if el is None:
            sys.exit("marker %s not found on the canvas" % name)
        old = (el["x"], el["y"])
        lo0, hi0 = spread(topo, old)
        v0, ok0, m0 = verdict(lo0, hi0, want)
        el["x"], el["y"] = to_px(*dest)
        lo1, hi1 = spread(topo, (el["x"], el["y"]))
        v1, ok1, m1 = verdict(lo1, hi1, want)
        print("  %-4s want %-16s %5.0f..%-5.0f %-9s ->  %5.0f..%-5.0f %-9s margin %+.0f dB"
              % (name, want, lo0, hi0, "OK" if ok0 else "FLIPS",
                 lo1, hi1, "OK" if ok1 else "FLIPS", m1))
        if not ok1:
            sys.exit("move for %s does not make it deterministic" % name)

    ok, why = E.roundtrip_ok(payload)
    if not ok:
        sys.exit("re-encode failed validation: %s" % why)
    new_url = E.encode_url(payload)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "part1_retuned.url"), "w", encoding="utf-8") as f:
        f.write(new_url + "\n")
    print("\nwrote tools/out/part1_retuned.url  (%d chars)" % len(new_url))
    print(new_url)


if __name__ == "__main__":
    main()
