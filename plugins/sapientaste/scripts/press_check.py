#!/usr/bin/env python3
"""press_check.py — does an icon slide while a button is pressed? (craft/steady-layout.md, "The press rule")

  press_check.py --code <file or folder> ...                  reads the code, needs no simulator
  press_check.py --bundle com.me.app [--udid <sim>] [--args "-screen home"] [--wait 3] [--most 40] [--json]

WHEN: before showing any screen with something to tap. --code after writing it, --bundle on the running app, once per screen.
WHAT: a button that shrinks while it is pressed pulls every icon that is not in its exact middle inwards, then lets it
      slide back: 4.7 pt in a 370 pt row at scale 0.97. shift_check.py skips the tapped element, so it cannot see this.
--bundle opens the app in the iOS Simulator, holds every button on the screen with a real finger, and follows each small
      layer inside it frame by frame. Touches are cancelled, never released: no action runs. Things that move by
      themselves (a playing wave, a clock hand) are skipped. Needs Xcode and a simulator build of the app.
PRINTS one line per button whose icon goes ≥ 0.34 pt (one pixel), with the cause and the fix, then
      RESULT: PASS · RESULT: FAIL (exit 1) · NOT MEASURED (exit 2: no button was found or held; never call that a pass).
Allowed on purpose? Say it in a comment on the line or up to 8 lines above: `lone sign` (it scales around its own middle) or
`signs stay` (only the back gives, the icons are not inside what scales).
"""
import argparse, hashlib, json, math, os, re, subprocess, sys, tempfile, time

PIXEL = 0.34
FIX = "keep the size, use opacity 0.75 while pressed (get_craft steady-layout, The press rule)"
CODE = [
    (r"\.swift$", r"scaleEffect\([^\n]*(isPressed|[pP]ressed|isDown|\bdown\b)[^\n]*\?", "the button shrinks while pressed: " + FIX),
    (r"\.swift$", r"\.interactive\((?!false)(?![^\n]*([cC]ircle))", "interactive glass swells under the finger and carries its icons: plain .glassEffect for anything with more than one sign"),
    (r"\.[jt]sx?$", r"scale: *\(?[\w.]*[pP]ressed[^\n]*\?|[pP]ressed *&& *\{? *\[?\{? *transform[^\n]*scale|onPressIn[^\n]*scale", "the button shrinks while pressed: " + FIX),
    (r"\.[jt]sx?$", r"while(Tap|Press)=\{\{[^}]*scale|active:scale-", "the button shrinks while pressed: " + FIX),
    (r"\.(css|scss|html)$", r":active[^{}\n]*\{[^}]*scale", "the button shrinks while pressed: " + FIX),
]
SKIP = {"node_modules", "Pods", "build", "DerivedData", ".git", ".build", "dist", ".next"}


def code(paths):
    found = 0
    for top in paths:
        files = [top] if os.path.isfile(top) else [os.path.join(d, f) for d, ds, fs in os.walk(top)
                 if not ds.__setitem__(slice(None), [x for x in ds if x not in SKIP]) for f in fs]
        for path in sorted(files):
            rules = [(r, why) for ext, r, why in CODE if re.search(ext, path)]
            if not rules: continue
            lines = open(path, errors="ignore").read().split("\n")
            for n, line in enumerate(lines):
                near = " ".join(lines[max(0, n - 8): n + 1]).lower()
                if re.search(r"lone sign|signs? (on it |in it |inside )?stay|size\.width", near) or line.lstrip().startswith(("//", "*", "/*")): continue
                why = next((w for r, w in rules if re.search(r, line)), None)
                if why: found += 1; print(f"{path}:{n + 1}  {why}")
    print(f"RESULT: {'FAIL' if found else 'PASS'}  ({found} line(s) make an icon slide on press)")
    return 1 if found else 0


def sim(udid):
    if udid or os.environ.get("SIM_UDID"): return udid or os.environ["SIM_UDID"]
    out = subprocess.run(["xcrun", "simctl", "list", "devices", "booted", "-j"], capture_output=True, text=True).stdout
    on = [d["udid"] for ds in json.loads(out or '{"devices":{}}')["devices"].values() for d in ds if d["state"] == "Booted"]
    if len(on) != 1: sys.exit("no booted simulator" if not on else "several simulators are booted: pass the app's one with --udid " + " | ".join(on))
    return on[0]


def finger():
    """The small library that presses and watches, built once per version of its source."""
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "press_check.m")
    lib = os.path.join(tempfile.gettempdir(), "sapientaste-press-" + hashlib.sha1(open(src, "rb").read()).hexdigest()[:10] + ".dylib")
    if not os.path.exists(lib):
        arch = "arm64" if os.uname().machine == "arm64" else "x86_64"
        r = subprocess.run(["xcrun", "-sdk", "iphonesimulator", "clang", "-dynamiclib", "-fobjc-arc", "-fmodules", "-target", f"{arch}-apple-ios16.0-simulator",
                            "-framework", "UIKit", "-framework", "QuartzCore", src, "-o", lib + ".new"], capture_output=True, text=True)
        if r.returncode: sys.exit("NOT MEASURED: the checker does not build here\n" + r.stderr[-600:])
        os.replace(lib + ".new", lib)
    return lib


def alive(pid):
    try: os.kill(pid, 0); return True    # an app in the Simulator is a process of this Mac
    except OSError: return False


def record(a):
    udid, ctl = sim(a.udid), ["xcrun", "simctl"]
    home = subprocess.run(ctl + ["get_app_container", udid, a.bundle, "data"], capture_output=True, text=True).stdout.strip()
    if not home: sys.exit(f"NOT MEASURED: {a.bundle} is not installed on that simulator")
    out = os.path.join(home, "Library/Caches/press_check.json")
    if os.path.exists(out): os.remove(out)
    env = dict(os.environ, SIMCTL_CHILD_DYLD_INSERT_LIBRARIES=finger(), SIMCTL_CHILD_PRESS_WAIT=str(a.wait), SIMCTL_CHILD_PRESS_MOST=str(a.most))
    r = subprocess.run(ctl + ["launch", "--terminate-running-process", udid, a.bundle] + a.args.split(), env=env, capture_output=True, text=True)
    if r.returncode: sys.exit("NOT MEASURED: the app did not open\n" + r.stderr[-400:])
    pid, end = int(r.stdout.split(":")[-1]), time.time() + a.wait + 60 + a.most * 2.5
    while not os.path.exists(out) and time.time() < end and alive(pid): time.sleep(.3)
    if not os.path.exists(out): sys.exit("NOT MEASURED: " + ("it took too long; try a smaller --most" if alive(pid) else "the app closed while a button was held: open the crash report in Console"))
    subprocess.run(ctl + ["terminate", udid, a.bundle], capture_output=True)
    return json.load(open(out))


def slide(press):
    """The sign inside one held button that went furthest from its place."""
    frames, down, up, (x, y, w, h) = press["frames"], press["down"], press["up"], press["box"]
    far = lambda way, at: max((math.hypot(q[1] - at[1], q[2] - at[2]) for q in way), default=0)
    worst = None
    for s in frames[down - 1]:
        if not (s[3] < 44 and s[4] < 44 and x - 1 <= s[1] <= x + w + 1 and y - 1 <= s[2] <= y + h + 1): continue
        alone = [q for f in frames[:down - 1] for q in f if q[0] == s[0]]
        held = [q for f in frames[down:up - 2] for q in f if q[0] == s[0]]
        if not held or far(alone, s) > .1: continue
        go, after = far(held, s), [q for q in frames[-1] if q[0] == s[0]]
        if not after or far(after, s) > max(.15, go / 4): continue    # it went somewhere: a change of the screen, not a press
        if go < 24 and (not worst or go > worst["pt"]):
            worst = dict(button=press["name"][:32], size=f"{w:.0f}×{h:.0f}", sign=f"{s[3]:.0f}×{s[4]:.0f}", pt=round(go, 2), scale=round(held[-1][3] / s[3], 3))
    return worst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--code", nargs="+"); ap.add_argument("--bundle"); ap.add_argument("--udid"); ap.add_argument("--args", default="")
    ap.add_argument("--wait", type=float, default=3, help="seconds the screen gets to settle"); ap.add_argument("--most", type=int, default=40, help="most buttons to hold")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.code: return code(a.code)
    if not a.bundle: ap.error("give --code <folder> or --bundle <id>")
    held = [p for p in record(a) if p["up"] - p["down"] >= 5]
    if not held: print("NOT MEASURED: no button was found or held on this screen"); return 2
    signs = [s for s in map(slide, held) if s]
    bad = sorted((s for s in signs if s["pt"] >= PIXEL), key=lambda s: -s["pt"])
    if a.json: print(json.dumps(dict(held=len(held), signs=signs), ensure_ascii=False)); return 1 if bad else 0
    for s in bad:
        why = f"the button shrinks to {s['scale']}: {FIX}" if s["scale"] < .995 else "the button swells: no scale above 1, no interactive glass" if s["scale"] > 1.005 else "something inside is pushed: an offset, padding or alignment changes while pressed"
        print(f"SLIDES  \"{s['button']}\" {s['size']} pt: its {s['sign']} sign goes {s['pt']} pt and back · {why}")
    print(f"RESULT: {'FAIL' if bad else 'PASS'}  ({len(held)} buttons held, {len(bad)} move an icon ≥ {PIXEL} pt)")
    return 1 if bad else 0


if __name__ == "__main__": sys.exit(main())
