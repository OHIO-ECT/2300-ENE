"""
End-to-end check: load each generated starter link in a real browser running
the real ENE application, then interrogate the live app.

This answers the questions a schema round-trip cannot:

  * does ENE actually decode the URL, or does it show "Could not decode"?
  * after ENE's own rehydrate pass, is the topology still the one we built -
    same devices, walls, materials, AP radios, SSID/VLAN bindings?
  * does ENE's WiFi engine agree with the Python port in tools/enelib.py at
    every survey point, to the dB?

It drives headless Chrome (or Edge) over the DevTools Protocol. Nothing is
installed and the user's own browser profile is never touched: Chrome runs
with a throwaway --user-data-dir under the system temp directory, which also
means localStorage starts empty - and an empty workspace list is exactly the
case where ENE imports a submission URL straight in with no conflict prompt.

Run:  python tools/verify_in_ene.py            # both parts
      python tools/verify_in_ene.py part1      # just one
      python tools/verify_in_ene.py --show     # headed, to watch it happen
"""

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enelib as E

try:
    import websocket  # websocket-client
except ImportError:
    sys.exit("pip install websocket-client")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "tools", "out")

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
]


def find_browser():
    for p in BROWSERS:
        if os.path.exists(p):
            return p
    found = shutil.which("chrome") or shutil.which("chromium") or shutil.which("msedge")
    if found:
        return found
    sys.exit("no Chrome/Edge found")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Browser:
    def __init__(self, headless=True):
        self.exe = find_browser()
        self.port = free_port()
        self.profile = tempfile.mkdtemp(prefix="ene-verify-")
        args = [
            self.exe,
            "--remote-debugging-port=%d" % self.port,
            "--user-data-dir=" + self.profile,
            "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", "--disable-background-networking",
            "--disable-component-update", "--disable-sync",
            "--window-size=1600,1000",
            "about:blank",
        ]
        if headless:
            args.insert(1, "--headless=new")
            args.insert(2, "--disable-gpu")
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
        self.ws = None
        self._id = 0
        self.events = []
        self._connect()

    def _http(self, path, timeout=30):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(
                        "http://127.0.0.1:%d%s" % (self.port, path), timeout=2) as r:
                    return json.loads(r.read().decode("utf-8"))
            except Exception as e:      # devtools port not up yet
                last = e
                time.sleep(0.25)
        raise RuntimeError("devtools not reachable: %s" % last)

    def _connect(self):
        targets = self._http("/json/list")
        pages = [t for t in targets if t.get("type") == "page"]
        if not pages:
            raise RuntimeError("no page target")
        # suppress_origin keeps DevTools happy without having to loosen the
        # browser's origin policy via --remote-allow-origins.
        self.ws = websocket.create_connection(pages[0]["webSocketDebuggerUrl"],
                                              timeout=60, suppress_origin=True,
                                              max_size=64 * 1024 * 1024)
        for domain in ("Page", "Runtime", "Log"):
            self.send(domain + ".enable")

    def send(self, method, params=None, timeout=60):
        self._id += 1
        mid = self._id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        deadline = time.time() + timeout
        while time.time() < deadline:
            self.ws.settimeout(max(1.0, deadline - time.time()))
            try:
                msg = json.loads(self.ws.recv())
            except websocket.WebSocketTimeoutException:
                continue
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError("%s: %s" % (method, msg["error"]))
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg)
        raise RuntimeError("timeout waiting for %s" % method)

    def navigate(self, url):
        self.send("Page.navigate", {"url": url})

    def evaluate(self, expression, timeout=60):
        r = self.send("Runtime.evaluate", {
            "expression": expression, "returnByValue": True,
            "awaitPromise": True, "timeout": timeout * 1000,
        }, timeout=timeout + 10)
        if r.get("exceptionDetails"):
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
        return r.get("result", {}).get("value")

    def wait_for(self, expression, timeout=45, poll=0.4):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            try:
                last = self.evaluate(expression)
                if last:
                    return last
            except RuntimeError:
                pass
            time.sleep(poll)
        raise RuntimeError("timed out waiting for: %s (last=%r)" % (expression, last))

    def console_errors(self):
        out = []
        for ev in self.events:
            if ev.get("method") == "Log.entryAdded":
                e = ev["params"]["entry"]
                if e.get("level") in ("error", "warning"):
                    out.append("%s: %s" % (e["level"], e.get("text", "")[:200]))
            if ev.get("method") == "Runtime.exceptionThrown":
                d = ev["params"]["exceptionDetails"]
                out.append("exception: %s" % (d.get("text") or "")[:200])
        return out

    def close(self):
        try:
            if self.ws:
                self.ws.close()
        except Exception:
            pass
        # Chrome's renderer/GPU children outlive a terminate() on the parent
        # and keep a handle on the profile directory, so kill the whole tree.
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            self.proc.terminate()
            self.proc.wait(timeout=10)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass
        for _ in range(10):
            shutil.rmtree(self.profile, ignore_errors=True)
            if not os.path.exists(self.profile):
                break
            time.sleep(0.5)


# ---------------------------------------------------------------------------
# The probe that runs inside the page
# ---------------------------------------------------------------------------

PROBE = r"""
(function () {
  var pts = __POINTS__;
  if (typeof Topology === "undefined" || !Topology.getTopology) return null;
  var t = Topology.getTopology();
  if (!t || !t.devices || !t.devices.length) return null;

  function isAp(d) { return d.type === "switch" && d.config && d.config.kind === "ap"; }

  var mats = {};
  (t.walls || []).forEach(function (w) {
    var k = (w.material || "(none)") + "/" + (typeof w.blockDb === "number" ? w.blockDb : 3);
    mats[k] = (mats[k] || 0) + 1;
  });

  var aps = t.devices.filter(isAp).map(function (d) {
    var c = d.config;
    return {
      hostname: d.hostname,
      tx: c.txPower, ch24: Topology.apChannel(d, "24"),
      band5: !!(c.band5 && c.band5.enabled),
      tx5: c.band5 ? c.band5.txPower : null,
      ch5: Topology.apChannel(d, "5"),
      eth0: c.portConfig && c.portConfig.eth0,
      ssids: (c.ssids || []).map(function (s) {
        return { name: s.name, psk: s.psk, vlan: s.vlan | 0, band: s.band || "both" };
      })
    };
  });

  var clients = t.devices.filter(function (d) {
    return (d.type === "client" || d.type === "server");
  }).map(function (d) {
    return {
      hostname: d.hostname, mode: d.config.mode,
      known: (d.config.knownNetworks || []).map(function (k) { return k.ssid; })
    };
  });

  var assoc = (t.links || []).filter(function (l) { return l.assoc; })
    .map(function (l) {
      var ep = Topology.apEndpoint(l);
      var sig = Topology.wifiSignalForLink(l);
      return {
        id: l.id, ssid: l.assoc.ssid, verified: !!l.assoc.verified,
        peer: ep && ep.peer ? ep.peer.hostname : null,
        ap: ep && ep.ap ? ep.ap.hostname : null,
        creds: Topology.assocCredentialsValid(l),
        vlan: Topology.assocVlan(l),
        rssi: sig ? sig.rssi : null, bars: sig ? sig.bars : null,
        inRange: sig ? sig.inRange : null
      };
    });

  // Signal at each survey point, using ENE's own heatmap sampler and its own
  // per-AP evaluator - the exact code paths the canvas and `wifi` use.
  var samples = pts.map(function (p) {
    var best = null, bestAp = null;
    t.devices.forEach(function (d) {
      if (!isAp(d)) return;
      var peer = { type: "client", x: p.x - 40, y: p.y - 30, config: {} };
      var s = Topology.hypotheticalWifiSignal(d, peer);
      if (s && (best === null || s.rssi > best.rssi)) { best = s; bestAp = d.hostname; }
    });
    return {
      name: p.name,
      heatmap: Topology.maxApSignalAt(p.x, p.y),
      ap: bestAp,
      rssi: best ? best.rssi : null,
      bars: best ? best.bars : null,
      band: best ? best.band : null,
      distance_ft: best ? Topology.pxToFeet(best.distance) : null,
      wall_loss: best ? best.wallLoss : null,
      cochannel: best ? best.cochannel : null
    };
  });

  var banners = [];
  document.querySelectorAll("[class*='banner']").forEach(function (el) {
    var txt = (el.textContent || "").trim();
    if (txt) banners.push(txt.slice(0, 180));
  });

  return {
    wsName: (document.querySelector(".ws-label") || {}).textContent || "",
    physicalScale: !!Topology.physicalScaleOn(),
    advanced: !!t.advanced,
    counts: {
      devices: t.devices.length, links: (t.links || []).length,
      walls: (t.walls || []).length, zones: (t.zones || []).length,
      texts: (t.texts || []).length
    },
    hostnames: t.devices.map(function (d) { return d.hostname; }).sort(),
    wallMaterials: mats,
    aps: aps, clients: clients, assoc: assoc, samples: samples,
    banners: banners,
    zoom: t.canvas && t.canvas.zoom
  };
})()
"""


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

class Check:
    def __init__(self, title):
        self.title = title
        self.rows = []
        self.failed = 0

    def eq(self, label, got, want, tol=None):
        if tol is not None and isinstance(got, (int, float)) and isinstance(want, (int, float)):
            ok = abs(got - want) <= tol
        else:
            ok = got == want
        if not ok:
            self.failed += 1
        self.rows.append((ok, label, got, want))
        return ok

    def note(self, label, value):
        self.rows.append((None, label, value, ""))

    def report(self):
        print("\n== %s" % self.title)
        for ok, label, got, want in self.rows:
            mark = "    " if ok is None else ("  ok" if ok else "FAIL")
            if ok is None:
                print("  %s %-42s %s" % (mark, label, got))
            elif ok:
                print("  %s %-42s %s" % (mark, label, got))
            else:
                print("  %s %-42s got %r, expected %r" % (mark, label, got, want))
        return self.failed


README = os.path.join(REPO, "README.md")

# The link text each part is published under in README.md.
LINK_TEXT = {"part1": "WiFi - Part 1 project in ENE",
             "part2": "WiFi - Part 2 project in ENE"}


def readme_link(part):
    """The URL README.md actually ships for this part.

    Test what students click, not what the last build wrote to tools/out - a
    hand-edit or a forgotten inject_urls.py can leave the write-up pointing at
    a stale project (or, once, at the *other* part's project) while every
    generated artifact on disk is perfectly correct.
    """
    text = open(README, encoding="utf-8").read()
    m = re.search(r"\[" + re.escape(LINK_TEXT[part]) +
                  r"\]\((https://www\.its\.ohio\.edu/ene/#[^)]*)\)", text)
    if not m:
        raise RuntimeError("README.md has no link labelled %r" % LINK_TEXT[part])
    return m.group(1)


def verify(part, browser):
    if part == "part1":
        import build_part1 as B
        from plan_home import P, SURVEY
        topo_obj, _ = B.build()
        ws_name = "WiFi 1 - Home Coverage"
    else:
        import build_part2 as B
        from plan_shop import P, SURVEY
        topo_obj = B.build()
        ws_name = "WiFi 2 - Enterprise Coverage"

    url = readme_link(part)
    built = open(os.path.join(OUT, part + ".url"), encoding="utf-8").read().strip()

    # Bail out before the browser if the write-up and the build disagree.
    # Everything downstream compares the loaded project against THIS part's
    # expected topology, so a wrong link produces a cascade of confusing
    # mismatches instead of naming the one thing that is actually broken.
    if url != built:
        c = Check("%s - README link is STALE" % part)
        c.eq("README link matches the built project", False, True)
        try:
            actually = E.decode_url(url).get("wsName")
        except Exception:
            actually = "(does not decode)"
        c.note("README link opens", repr(actually))
        c.note("it should open", repr(ws_name))
        c.note("fix", "python tools/inject_urls.py")
        return c

    topo = topo_obj.t
    points = [{"name": n, "x": E.ft(P(fx, fy)[0]), "y": E.ft(P(fx, fy)[1])}
              for n, fx, fy, _room in SURVEY]

    browser.events.clear()
    # Bounce through about:blank. ENE strips the fragment from the address bar
    # on boot, so navigating straight from one part to the next would be a
    # same-document fragment change and the app would never re-boot.
    browser.navigate("about:blank")
    browser.wait_for("location.href === 'about:blank'", timeout=20)
    browser.navigate(url)
    browser.wait_for("typeof Topology !== 'undefined' && !!Topology.getTopology "
                     "&& typeof Workspaces !== 'undefined'", timeout=60)

    # ENE seeds an empty "Project 1" on a first run, so a submission link
    # always lands on the three-button conflict prompt - the same one the
    # write-up tells students to answer with "Open in a new project".
    prompted = browser.wait_for("""(function () {
        var m = document.getElementById('conflict-modal');
        if (!m || m.classList.contains('hidden')) return null;
        var b = m.querySelector('[data-action="conflict-new"]');
        return b ? b.textContent.trim() : null;
    })()""", timeout=30)
    browser.evaluate("""document.querySelector(
        '#conflict-modal [data-action=\\"conflict-new\\"]').click()""")
    browser.wait_for("Topology.devices().length > 0", timeout=30)
    time.sleep(1.5)   # let the ISP CSV fetch + first render settle
    got = browser.evaluate(PROBE.replace("__POINTS__", json.dumps(points)))
    if got is None:
        raise RuntimeError("probe returned null - the app did not load a topology")

    c = Check("%s - loaded in ENE %s" % (part, url[:46] + "..."))

    bad = [b for b in got["banners"]
           if "could not decode" in b.lower() or "corrupted" in b.lower()
           or "version" in b.lower() and "mismatch" in b.lower()]
    c.eq("no decode/version error banner", bad, [])
    c.eq("README link matches the built project", url == built, True)
    c.eq("import prompt offered 'new project'", prompted, "Open in a new project")
    c.eq("workspace name", got["wsName"].strip(), ws_name)
    c.eq("physical scale on", got["physicalScale"], True)
    c.eq("advanced mode on", got["advanced"], True)

    for k in ("devices", "links", "walls", "zones", "texts"):
        want = len(topo[k] if k != "devices" else topo["devices"])
        c.eq("count: %s" % k, got["counts"][k], want)

    c.eq("hostnames", got["hostnames"],
         sorted(d["hostname"] for d in topo["devices"]))

    want_mats = {}
    for w in topo["walls"]:
        key = "%s/%s" % (w.get("material") or "(none)", w.get("blockDb", 3))
        want_mats[key] = want_mats.get(key, 0) + 1
    c.eq("wall material/dB histogram", got["wallMaterials"], want_mats)

    want_aps = {d["hostname"]: d["config"] for d in topo["devices"] if E.is_ap(d)}
    c.eq("AP count", len(got["aps"]), len(want_aps))
    for ap in got["aps"]:
        w = want_aps.get(ap["hostname"])
        if not w:
            c.eq("AP %s present in source" % ap["hostname"], False, True)
            continue
        c.eq("%s tx / ch24" % ap["hostname"],
             [ap["tx"], ap["ch24"]], [w["txPower"], w.get("channel", 6)])
        c.eq("%s 5GHz on / tx / ch" % ap["hostname"],
             [ap["band5"], ap["tx5"], ap["ch5"]],
             [bool(w["band5"]["enabled"]), w["band5"]["txPower"],
              w["band5"].get("channel", 36)])
        c.eq("%s SSID/VLAN bindings" % ap["hostname"],
             [(s["name"], s["psk"], s["vlan"]) for s in ap["ssids"]],
             [(s["name"], s["psk"], s.get("vlan", 1)) for s in w["ssids"]])
        c.eq("%s eth0 uplink mode" % ap["hostname"],
             ap["eth0"].get("mode"), w["portConfig"]["eth0"].get("mode"))

    want_known = {d["hostname"]: [k["ssid"] for k in d["config"].get("knownNetworks", [])]
                  for d in topo["devices"] if d["type"] in ("client", "server")}
    for cl in got["clients"]:
        c.eq("%s remembers" % cl["hostname"], cl["known"], want_known.get(cl["hostname"], []))

    want_assoc = {l["id"]: l["assoc"] for l in topo["links"] if l.get("assoc")}
    c.eq("associated links", len(got["assoc"]), len(want_assoc))
    for a in got["assoc"]:
        w = want_assoc.get(a["id"])
        c.eq("assoc %s -> %s" % (a["peer"], a["ap"]),
             [a["ssid"], a["verified"], a["creds"]],
             [w["ssid"], True, True])

    # ---- the important one: does ENE's RF engine match the Python port? ----
    print("\n-- %s: RF model, ENE vs tools/enelib.py" % part)
    print("   %-26s %-10s %9s %9s %6s %6s %s"
          % ("POINT", "AP", "ENE dBm", "PY dBm", "BARS", "DELTA", ""))
    worst = 0.0
    for s, (name, fx, fy, room) in zip(got["samples"], SURVEY):
        py_ap, py_sig = E.best_signal_at(E.client_center_at(*P(fx, fy)), topo)
        ene = s["rssi"]
        py = py_sig["rssi"] if py_sig else None
        delta = None if (ene is None or py is None) else abs(ene - py)
        if delta is not None:
            worst = max(worst, delta)
        flag = "" if (delta is not None and delta < 0.05) else "  <-- MISMATCH"
        print("   %-26s %-10s %9s %9s %3s/%-2s %6s%s"
              % (name + " " + room, s["ap"] or "-",
                 "%.1f" % ene if ene is not None else "-",
                 "%.1f" % py if py is not None else "-",
                 s["bars"], py_sig["bars"] if py_sig else "-",
                 "%.2f" % delta if delta is not None else "-", flag))
        c.eq("RF %s: serving AP" % name, s["ap"],
             py_ap["hostname"] if py_ap else None)
        c.eq("RF %s: bars" % name, s["bars"], py_sig["bars"] if py_sig else None)
        c.eq("RF %s: rssi" % name, round(ene, 3) if ene is not None else None,
             round(py, 3) if py is not None else None, tol=0.01)
        c.eq("RF %s: heatmap sampler agrees" % name,
             round(s["heatmap"], 3) if s["heatmap"] is not None else None,
             round(ene, 3) if ene is not None else None, tol=0.01)

    print("   worst RSSI disagreement: %.3f dB" % worst)

    errs = [e for e in browser.console_errors()
            if "favicon" not in e and "isps.csv" not in e]
    if errs:
        c.note("console (non-fatal)", "; ".join(errs[:3]))

    return c


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    headless = "--show" not in sys.argv
    parts = args or ["part1", "part2"]

    for p in parts:
        if not os.path.exists(os.path.join(OUT, p + ".url")):
            sys.exit("missing tools/out/%s.url - run build_%s.py first" % (p, p))

    b = Browser(headless=headless)
    failures = 0
    try:
        print("browser: %s" % b.exe)
        print("profile: %s (throwaway)" % b.profile)
        for p in parts:
            chk = verify(p, b)
            failures += chk.report()
    finally:
        b.close()

    print("\n%s" % ("ALL CHECKS PASSED" if failures == 0
                    else "%d CHECK(S) FAILED" % failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
