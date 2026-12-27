#!/usr/bin/env python3
"""duo_shots.py — folds the iPhone Duo simulator for you: pictures closed, open and half open, then runs duo_check.py.

  duo_shots.py --bundle com.me.app --udid <Duo simulator> [--tap Markets] [--type 3600] [--then "Other item"] [--args "-demo"]
               [--out <dir>] [--name chart] [--no-check]

Launches the installed app, taps each --tap (a button's label or a field's grey hint, or the start of it, in order), types --type into the field
that has the keyboard, then moves the hinge to 0°, 180° and 130° in ONE run, so you also see whether the tab, the open item
and a typed value survive the fold. --then taps come last, half open, and give a fourth picture (<name>-then.png): pick another item
and see that nothing typed for the old one is left. Writes <name>-closed.png, <name>-open.png, <name>-half.png. Exit 1 when the check fails
or a label is not found. Needs Xcode 27.1+ and xcodegen. No permission prompt; `simctl` itself has no fold command.
"""
import argparse, glob, json, os, subprocess, sys, tempfile, time
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--bundle", required=True); ap.add_argument("--udid", default=os.environ.get("SIM_UDID"))
ap.add_argument("--tap", action="append", default=[]); ap.add_argument("--type", default=""); ap.add_argument("--then", action="append", default=[]); ap.add_argument("--args", default="")
ap.add_argument("--out", default="."); ap.add_argument("--name", default="duo"); ap.add_argument("--no-check", action="store_true")
a = ap.parse_args()

devs = [d for v in json.loads(subprocess.run(["xcrun", "simctl", "list", "devices", "-j"], capture_output=True, text=True).stdout)["devices"].values() for d in v]
duos = [d for d in devs if "iPhone-Duo" in d.get("deviceTypeIdentifier", "")]
if not a.udid and len(duos) == 1:
    a.udid = duos[0]["udid"]
if a.udid not in [d["udid"] for d in duos]:
    sys.exit("pass the iPhone Duo simulator with --udid. Found: " + (", ".join(f'{d["name"]} {d["udid"]}' for d in duos) or
             "none. Make one: xcrun simctl create \"iPhone Duo\" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo"))

R = os.path.join(tempfile.gettempdir(), "sapientaste-duo")
SWIFT = '''import XCTest
@MainActor final class Fold: XCTestCase {
    func testFold() throws {
        let e = ProcessInfo.processInfo.environment
        let app = XCUIApplication(bundleIdentifier: e["DUO_BUNDLE"] ?? "")
        XCUIDevice.shared.orientation = .portrait
        XCUIDevice.shared.hinge?.angle = 0; sleep(2)
        app.launchArguments = (e["DUO_ARGS"] ?? "").split(separator: " ").map(String.init)
        app.launch(); sleep(3)
        func tapAll(_ key: String) { for l in (e[key] ?? "").split(separator: "\\u{1f}").map(String.init) {
            let all = app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH[c] %@ OR placeholderValue BEGINSWITH[c] %@", l, l)).allElementsBoundByIndex
            guard let hit = all.first(where: { $0.isHittable && $0.label == l }) ?? all.first(where: { $0.isHittable }) else { print("DUOSHOT MISSING \\(l)"); continue }
            hit.tap(); usleep(900_000)
        } }
        tapAll("DUO_TAPS")
        if let s = e["DUO_TYPE"], !s.isEmpty { app.typeText(s); usleep(600_000) }
        for (name, deg) in [("closed", 0.0), ("open", 180.0), ("half", 130.0)] {
            XCUIDevice.shared.hinge?.angle = deg * .pi / 180; sleep(3)
            print("DUOSHOT READY \\(name)"); sleep(3)
        }
        if !(e["DUO_THEN"] ?? "").isEmpty { tapAll("DUO_THEN"); sleep(1); print("DUOSHOT READY then"); sleep(5) }
    }
}
'''
def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path).read() != text:
        open(path, "w").write(text); return True
    return False
new = [put(f"{R}/Host/Host.swift", "import SwiftUI\n@main struct HostApp: App { var body: some Scene { WindowGroup { Text(\"fold runner\") } } }\n"),
       put(f"{R}/Tests/Fold.swift", SWIFT),
       put(f"{R}/project.yml", '''name: Fold
options: {bundleIdPrefix: dev.sapientaste, deploymentTarget: {iOS: "27.1"}}
targets:
  FoldHost: {type: application, platform: iOS, sources: [Host], settings: {base: {GENERATE_INFOPLIST_FILE: YES, CODE_SIGNING_ALLOWED: "NO", PRODUCT_BUNDLE_IDENTIFIER: dev.sapientaste.foldhost}}}
  FoldTests: {type: bundle.ui-testing, platform: iOS, sources: [Tests], dependencies: [{target: FoldHost}], settings: {base: {GENERATE_INFOPLIST_FILE: YES, CODE_SIGNING_ALLOWED: "NO", TEST_TARGET_NAME: FoldHost, PRODUCT_BUNDLE_IDENTIFIER: dev.sapientaste.foldtests}}}
schemes: {Fold: {build: {targets: {FoldHost: all, FoldTests: [test]}}, test: {targets: [FoldTests]}}}
''')]
base = ["xcodebuild", "-project", f"{R}/Fold.xcodeproj", "-scheme", "Fold", "-destination", f"id={a.udid}", "-derivedDataPath", f"{R}/build", "CODE_SIGNING_ALLOWED=NO"]
subprocess.run(["xcrun", "simctl", "bootstatus", a.udid, "-b"], capture_output=True)
if subprocess.run(["xcrun", "simctl", "get_app_container", a.udid, a.bundle], capture_output=True).returncode:
    sys.exit(f"{a.bundle} is not installed on that simulator. Build it, then: xcrun simctl install {a.udid} <path to .app>")
if any(new) or not glob.glob(f"{R}/build/Build/Products/*/FoldTests-Runner.app"):
    subprocess.run(["xcodegen", "generate", "-q"], cwd=R, check=True)
    b = subprocess.run(base + ["-quiet", "build-for-testing"], capture_output=True, text=True)
    if b.returncode:
        sys.exit("the fold runner did not build (Xcode 27.1 or newer needed):\n" + (b.stdout + b.stderr)[-1500:])
os.makedirs(a.out, exist_ok=True); shots, missing, log = {}, [], []
env = dict(os.environ, TEST_RUNNER_DUO_BUNDLE=a.bundle, TEST_RUNNER_DUO_ARGS=a.args, TEST_RUNNER_DUO_TAPS="\x1f".join(a.tap), TEST_RUNNER_DUO_TYPE=a.type, TEST_RUNNER_DUO_THEN="\x1f".join(a.then))
subprocess.run(["xcrun", "simctl", "terminate", a.udid, "dev.sapientaste.foldtests.xctrunner"], capture_output=True)      # a leftover of a run that was stopped
t = subprocess.Popen(base + ["-collect-test-diagnostics", "never", "test-without-building"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in t.stdout:
    log.append(line)
    if "DUOSHOT READY" in line:
        n = line.split()[-1]; p = os.path.join(a.out, f"{a.name}-{n}.png")
        for again in range(4):          # the inner screen can light up late: a flat (black) picture is taken again
            ok = not subprocess.run(["xcrun", "simctl", "io", a.udid, "screenshot", f"--display={1 if n == 'closed' else 3}", p], capture_output=True).returncode
            if ok and os.path.getsize(p) > 150_000:
                break
            time.sleep(1)
        if ok:
            shots[n] = p; print("shot", p, flush=True)
    if "DUOSHOT MISSING" in line:
        missing.append(line.split("MISSING", 1)[1].strip())
t.wait()          # never kill it: a killed run leaves the simulator's test service stuck for the next one
if missing:
    print("FAIL not found on the screen: " + ", ".join(missing))
if len(shots) < 3:
    sys.exit("the run stopped early:\n" + "".join(log[-25:]))
if a.no_check:
    sys.exit(1 if missing else 0)
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "duo_check.py")] + [x for n in ("closed", "open", "half") for x in (f"--{n}", shots[n])])
print("Now look at the three pictures: the same tab, item and typed value in all three?")
sys.exit(r.returncode or bool(missing))
