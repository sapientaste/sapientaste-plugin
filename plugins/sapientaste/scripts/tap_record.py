#!/usr/bin/env python3
"""tap_record.py — tap a running iOS-simulator app for real and record what happens (first-try M6).

  tap_record.py --bundle com.me.app --x 113 --y 194 [--udid <sim>] [--args "-screen home"] [--settle 6]
                [--after 4] [--out <dir>] [--name tap] [--drag-to X Y --hold 0.5]   (hold-and-drag: reorder, sheets)
                [--cache-dir <dir>]

Builds (once, cached in --cache-dir: default <project>/work/.tap, where <project> is the nearest folder up from here
with a .sapientaste/ or work/ folder; else $TMPDIR/sapientaste-tap — never ~/.cache) a tiny standalone XCUITest runner that launches the app by
bundle id, waits --settle s, taps (x, y) in points (402 × 874 on iPhone 17 Pro), waits --after s. Meanwhile the
simulator screen is recorded; the clip is trimmed to 1 s before the tap → <out>/<name>.mp4, plus a 12-frame sheet
(<name>-sheet.png) and timings (<name>-motion.json: when motion starts after the tap, how long it runs, the longest
still gap inside it). No simulator-permission prompt and no MCP taps (safe on recording sims). Keep the video out of git.
Needs: Xcode, xcodegen, ffmpeg; the app installed on the simulator. Default sim: --udid, else $SIM_UDID, else the only booted one (2+ booted → it stops and asks).
"""
import argparse, glob, json, os, shutil, signal, subprocess, sys, tempfile, time
ap = argparse.ArgumentParser()
ap.add_argument("--bundle", required=True); ap.add_argument("--x", type=float, required=True); ap.add_argument("--y", type=float, required=True)
ap.add_argument("--udid"); ap.add_argument("--args", default=""); ap.add_argument("--settle", default="6"); ap.add_argument("--after", default="4")
ap.add_argument("--out", default="."); ap.add_argument("--name", default="tap")
ap.add_argument("--drag-to", nargs=2, type=float, metavar=("X", "Y"), help="hold at (x, y) then drag here (reorder, sheets, sliders)")
ap.add_argument("--hold", default="0.5", help="seconds to hold before dragging (with --drag-to)")
ap.add_argument("--cache-dir", help="where the tap runner is built and cached (default <project>/work/.tap, else $TMPDIR/sapientaste-tap)")
a = ap.parse_args()
booted = [l.split("(")[1].split(")")[0] for l in subprocess.run(["xcrun", "simctl", "list", "devices", "booted"],
          capture_output=True, text=True).stdout.splitlines() if "Booted" in l]
udid = a.udid or os.environ.get("SIM_UDID") or (booted[0] if len(booted) == 1 else None)
if not udid:
    sys.exit("no booted simulator; pass --udid" if not booted else
             f"{len(booted)} simulators are booted; pass the app's one with --udid (or set SIM_UDID): " + ", ".join(booted))


def default_cache():
    d = os.getcwd()
    while True:
        if os.path.isdir(os.path.join(d, ".sapientaste")) or os.path.isdir(os.path.join(d, "work")):
            return os.path.join(d, "work", ".tap")
        nd = os.path.dirname(d)
        if nd == d:
            return os.path.join(tempfile.gettempdir(), "sapientaste-tap")
        d = nd


R = os.path.abspath(os.path.expanduser(a.cache_dir)) if a.cache_dir else default_cache(); os.makedirs(R, exist_ok=True)
if not os.path.exists(f"{R}/TapRunner.xcodeproj"):
    os.makedirs(f"{R}/Host", exist_ok=True); os.makedirs(f"{R}/Tests", exist_ok=True)
    open(f"{R}/Host/Host.swift", "w").write("import SwiftUI\n@main struct HostApp: App { var body: some Scene { WindowGroup { Text(\"tap runner\") } } }\n")
    open(f"{R}/Tests/Tap.swift", "w").write('''import XCTest
final class Tap: XCTestCase {
    func testTap() throws {
        let e = ProcessInfo.processInfo.environment
        let app = XCUIApplication(bundleIdentifier: e["TAP_BUNDLE"] ?? "")
        app.launchArguments = (e["TAP_ARGS"] ?? "").split(separator: " ").map(String.init)
        app.launch()
        Thread.sleep(forTimeInterval: Double(e["TAP_SETTLE"] ?? "6") ?? 6)
        print("TAPREC TAPNOW")
        let origin = app.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: Double(e["TAP_X"] ?? "0") ?? 0, dy: Double(e["TAP_Y"] ?? "0") ?? 0))
        if let tx = Double(e["TAP_TO_X"] ?? ""), let ty = Double(e["TAP_TO_Y"] ?? "") {
            start.press(forDuration: Double(e["TAP_HOLD"] ?? "0.5") ?? 0.5, thenDragTo: origin.withOffset(CGVector(dx: tx, dy: ty)))
        } else {
            start.tap()
        }
        Thread.sleep(forTimeInterval: Double(e["TAP_AFTER"] ?? "4") ?? 4)
        print("TAPREC END")
    }
}
''')
    open(f"{R}/project.yml", "w").write('''name: TapRunner
options: {bundleIdPrefix: dev.sapientaste, deploymentTarget: {iOS: "17.0"}}
targets:
  TapHost: {type: application, platform: iOS, sources: [Host], settings: {base: {GENERATE_INFOPLIST_FILE: YES, INFOPLIST_KEY_UILaunchScreen_Generation: YES, CODE_SIGNING_ALLOWED: "NO", PRODUCT_BUNDLE_IDENTIFIER: dev.sapientaste.taphost}}}
  TapTests: {type: bundle.ui-testing, platform: iOS, sources: [Tests], dependencies: [{target: TapHost}], settings: {base: {GENERATE_INFOPLIST_FILE: YES, CODE_SIGNING_ALLOWED: "NO", TEST_TARGET_NAME: TapHost, PRODUCT_BUNDLE_IDENTIFIER: dev.sapientaste.taptests}}}
schemes: {TapRunner: {build: {targets: {TapHost: all, TapTests: [test]}}, test: {targets: [TapTests]}}}
''')
    subprocess.run(["xcodegen", "generate", "-q"], cwd=R, check=True)
base = ["xcodebuild", "-project", f"{R}/TapRunner.xcodeproj", "-scheme", "TapRunner", "-destination", f"id={udid}",
        "-derivedDataPath", f"{R}/build", "CODE_SIGNING_ALLOWED=NO", "-quiet"]
subprocess.run(["xcrun", "simctl", "bootstatus", udid, "-b"], capture_output=True)
if not glob.glob(f"{R}/build/Build/Products/*/TapTests-Runner.app"):
    subprocess.run(base + ["build-for-testing"], check=True)
tmp = tempfile.mkdtemp(); mov = f"{tmp}/rec.mov"
rec = subprocess.Popen(["xcrun", "simctl", "io", udid, "recordVideo", "--codec=h264", "--force", mov], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
time.sleep(1.5); t0 = time.time() - 0.5
extra = dict(TEST_RUNNER_TAP_TO_X=str(a.drag_to[0]), TEST_RUNNER_TAP_TO_Y=str(a.drag_to[1]), TEST_RUNNER_TAP_HOLD=a.hold) if a.drag_to else {}
env = dict(os.environ, **extra, TEST_RUNNER_TAP_BUNDLE=a.bundle, TEST_RUNNER_TAP_ARGS=a.args, TEST_RUNNER_TAP_X=str(a.x), TEST_RUNNER_TAP_Y=str(a.y),
           TEST_RUNNER_TAP_SETTLE=a.settle, TEST_RUNNER_TAP_AFTER=a.after)
t = subprocess.Popen([x for x in base if x != "-quiet"] + ["test-without-building"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
tap = None; log = []
for line in t.stdout:
    log.append(line)
    if "TAPREC TAPNOW" in line and tap is None: tap = time.time() - t0
    if "TAPREC END" in line: break
time.sleep(0.5); rec.send_signal(signal.SIGINT)   # SIGINT, never SIGKILL: a killed recorder leaves the sim "busy" until reboot
rec.wait(timeout=30); t.wait(timeout=120)
if tap is None or not os.path.exists(mov): sys.exit("tap or recording failed:\n" + "".join(log[-25:]) + (rec.stderr.read().decode() if rec.stderr else ""))
os.makedirs(a.out, exist_ok=True); clip = f"{a.out}/{a.name}.mp4"
# The simulator records at a VARIABLE frame rate (a still screen writes no frames). Resample to a constant 60 fps FIRST,
# then cut (output seek), so the still frames before the tap are kept and every animation frame survives. Full width:
# shift_check.py needs native pixels (1/3 pt shifts on @3x are 1 px).
start = max(0.0, tap - 1.0)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mov, "-vf", f"tpad=stop_mode=clone:stop_duration={float(a.after) + 2},fps=60", "-ss", f"{start:.3f}",
                "-t", str(float(a.after) + 1.5), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", clip], check=True)
shutil.rmtree(tmp, ignore_errors=True)
# frame analysis (60 fps resample of the variable-rate recording)
try:  # needs numpy + Pillow: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs numpy + Pillow. Run: sh \"$CLAUDE_PLUGIN_ROOT/scripts/setup-visuals.sh\" --check, show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
from PIL import Image; import numpy as np
fd = tempfile.mkdtemp(); subprocess.run(["ffmpeg", "-loglevel", "error", "-i", clip, "-vf", "fps=60,scale=402:-2", f"{fd}/f%04d.png"], check=True)
fr = sorted(glob.glob(f"{fd}/f*.png")); A = [np.asarray(Image.open(f).convert("L"), float) for f in fr]
# 402 px wide and a 0.02 % threshold: a small fade or a symbol swap counts (tested 2026-12-06: 0 noise on still frames)
diff = [float(np.mean(np.abs(A[i] - A[i - 1]) > 6)) * 100 for i in range(1, len(A))]
mv = [i for i, x in enumerate(diff) if x > 0.02]; res = {"tap_at_ms_in_clip": round((tap - start) * 1000), "tap_time_note": "estimated from the test log (can be up to ~1 s early); first_change_ms_in_clip is exact", "frames": len(A)}
if mv:
    s, e = mv[0], mv[-1]; run = best = 0
    for x in diff[s:e + 1]: run = run + 1 if x <= 0.02 else 0; best = max(best, run)
    res.update(first_change_ms_in_clip=round((s + 1) / 60 * 1000), motion_starts_ms_after_tap=round(s / 60 * 1000) - round((tap - start) * 1000), motion_ms=round((e - s + 1) / 60 * 1000),
               longest_still_inside_ms=round(best / 60 * 1000), peak_change_pct=round(max(diff), 1))
    idx = np.linspace(max(0, s - 3), min(len(fr) - 1, e + 6), 12).astype(int); ims = [Image.open(fr[i]) for i in idx]
    w, h = ims[0].size; sheet = Image.new("RGB", (w * 6, h * 2), "white")
    for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * w, (k // 6) * h))
    sheet.save(f"{a.out}/{a.name}-sheet.png")
else:
    res["warning"] = "nothing changed on screen after the tap — the tap missed or the control does nothing (N1)"
shutil.rmtree(fd, ignore_errors=True)
json.dump(res, open(f"{a.out}/{a.name}-motion.json", "w"), indent=1); print(json.dumps(res))
