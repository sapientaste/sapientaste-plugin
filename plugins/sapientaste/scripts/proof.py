#!/usr/bin/env python3
"""Proof of checks: before a screen is shown or called done, prove the captures exist, are current and passed.

Records each capture with the checks run on it in .sapientaste/proof.json, then `verify` refuses a hand-off that
is missing a required state, uses a capture older than the code, or has a failed check.

  proof.py record <capture.png> --screen home --state light --primary "#0056BD" [--secondary "#HEX"] [--type home] [--root]
  proof.py record <capture.png> --screen home --state dark  --primary "#4E91F4" --root
  proof.py record <capture.png> --screen home --state large-text
  proof.py verify [--need light,large-text] [--src <project dir>]

Modes (2026-12-31): not every app needs dark mode. `verify` asks for the modes the app HAS: an existing app = its Keep list,
a new app = the profile's line `Appearance: light` | `dark` | `light + dark ("<their words>", <date>)`. Two modes without the
person's words (or `the app had both`) in the brackets fail, and so does a capture of a mode the line does not name.

States: light, dark, large-text, scrolled (any extra name is allowed). `record` runs colour_check.py on light and dark
captures (when --primary is given) and layout_probe.py on every capture (--root for root and tab screens), and keeps
each script's exit code and last line. `verify` exits 1 and lists every problem; exit 0 means the proof is complete.
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import keep_check  # noqa: E402
SRC_EXT = {".swift", ".tsx", ".ts", ".jsx", ".js", ".kt"}
SKIP_DIRS = {".tap", "build", "DerivedData", "node_modules", ".git", ".sapientaste", "Pods", ".expo", "dist"}


def proof_file(root: Path) -> Path:
    return root / ".sapientaste" / "proof.json"


def load(root: Path) -> dict:
    p = proof_file(root)
    return json.loads(p.read_text()) if p.exists() else {"screens": {}}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


WAIVERS: list = []  # (check id, reason) from the profile's `waive:` lines


def load_waivers(root: Path) -> None:
    """Person-kept choices and known false positives (2026-12-07). One line each in .sapientaste/profile.md:
    `waive: <check id> · <reason> (<who>, <date>)` — check id = `colour <n>` (colour_check check n), `L13`, `L4` …
    A failing line whose id is waived no longer fails the proof; it is printed as WAIVED with its reason."""
    import re
    prof = root / ".sapientaste" / "profile.md"
    if prof.exists():
        for m in re.finditer(r"^\s*[-*]?\s*waive:\s*([A-Za-z]+\s*\d+|[A-Z]{1,3}\d+[a-z]?|[a-z][a-z-]+)\s*[·:-]\s*(.+)$", prof.read_text(), re.M | re.I):
            WAIVERS.append((m.group(1).strip().lower(), m.group(2).strip()))


def fail_ids(lines: list) -> list:
    import re
    ids = []
    for l in lines:
        m = re.match(r"FAIL (\d+) T", l)  # colour_check
        if m:
            ids.append((f"colour {m.group(1)}", l)); continue
        m = re.match(r"([A-Z]{1,3}\d+[a-z]?)\b.*FAIL", l)  # layout_probe
        if m:
            ids.append((m.group(1).lower(), l))
    return ids


def run(cmd: list) -> dict:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        lines = [l for l in (r.stdout + r.stderr).strip().splitlines() if l.strip()]
        out = {"cmd": " ".join(cmd[1:3]), "code": r.returncode, "last": lines[-1] if lines else ""}
        if r.returncode == 1 and WAIVERS:
            fails = fail_ids(lines)
            w = dict(WAIVERS)
            if fails and all(i in w for i, _ in fails):
                out.update(code=0, last="WAIVED: " + "; ".join(f"{i} ({w[i]})" for i, _ in fails), waived=[i for i, _ in fails])
        return out
    except Exception as e:  # a missing script or a crash is a failed check, never a silent pass
        return {"cmd": " ".join(cmd[1:3]), "code": 99, "last": f"could not run: {e}"}


def newest_source(src: Path) -> float:
    newest = 0.0
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".xcodeproj")]
        for f in filenames:
            if Path(f).suffix in SRC_EXT:
                newest = max(newest, os.path.getmtime(os.path.join(dirpath, f)))
    return newest


def record(a) -> int:
    root = Path(a.src).resolve()
    load_waivers(root)
    cap = Path(a.capture).resolve()
    if not cap.exists():
        print(f"FAIL no such capture: {cap}")
        return 1
    checks = []
    if a.state in ("light", "dark") and a.primary:
        cmd = [sys.executable, str(HERE / "colour_check.py"), str(cap), "--primary", a.primary]
        if a.type:
            cmd += ["--type", a.type]
        if a.secondary:
            cmd += ["--secondary", a.secondary]
        if a.content:  # the ONE content-true art colour (water blue, leaf green): same exemption colour_check gives it
            cmd += ["--content", a.content]
        if a.mono_ok:
            cmd += ["--mono-ok"]
        prof = root / ".sapientaste" / "profile.md"
        if prof.exists():
            cmd += ["--profile", str(prof)]
        checks.append(run(cmd))
    # L11 (title top) does not apply at accessibility sizes: big type grows down (core rule 17a)
    cmd = [sys.executable, str(HERE / "layout_probe.py"), str(cap)] + (["--root"] if a.root and a.state != "large-text" else [])
    checks.append(run(cmd))
    data = load(root)
    data["screens"].setdefault(a.screen, {})[a.state] = {
        "capture": str(cap), "sha256": sha(cap), "captured": os.path.getmtime(cap), "recorded": time.time(), "checks": checks,
    }
    proof_file(root).parent.mkdir(parents=True, exist_ok=True)
    proof_file(root).write_text(json.dumps(data, indent=1))
    bad = [c for c in checks if c["code"] != 0]
    for c in checks:
        print(f"{'PASS' if c['code'] == 0 else 'FAIL'}  {Path(c['cmd'].split()[0]).name}  {c['last']}")
    print(f"recorded {a.screen} / {a.state}: {'all checks pass' if not bad else f'{len(bad)} check(s) failed'}")
    return 1 if bad else 0


ASK = 'ask once, after the first screen is approved: "It is light only now. Do you also want dark mode?" No answer = one mode'


def modes(root: Path):
    """(modes, reason) from the profile's Appearance line; (set(), "") when there is no such line or it is still the template."""
    prof = root / ".sapientaste" / "profile.md"
    m = re.search(r"\bAppearance:[ \t]*([^\n]*)", prof.read_text()) if prof.exists() else None
    line = re.split(r"\s{3,}-\s", m.group(1))[0].strip().strip("`*") if m else ""
    said = line.split("(", 1)[0].lower()
    if "|" in said:
        return set(), ""
    why = line.split("(", 1)[1].rsplit(")", 1)[0].strip() if "(" in line else ""
    return {x for x in ("light", "dark") if re.search(rf"\b{x}\b", said)}, "" if "<" in why else why


def verify(a) -> int:
    root = Path(a.src).resolve()
    data = load(root)
    newest = newest_source(root)
    problems = []
    _, keep = keep_check.find(str(root))
    has, why = modes(root)
    shown = {st for states in data["screens"].values() for st in states} & {"light", "dark"}
    if keep_check.existing(keep):
        has = keep_check.themes(keep)
    elif len(has) == 2 and not why:
        problems.append("Appearance says light + dark without the person's words. They asked for both: write light + dark (\"<their words>\"). "
                        f"They did not: keep one mode and {ASK}")
    elif not has and data["screens"]:
        problems.append("the profile has no Appearance line: write light, dark, or light + dark (\"<their words>\")")
        has = shown or {"light"}
    if has and not keep_check.existing(keep):
        for extra in sorted(shown - has):
            problems.append(f"a {extra} capture was recorded, but the app is {' + '.join(sorted(has))} only. A second mode needs the person's yes: {ASK}")
    need = [s.strip() for s in a.need.split(",") if s.strip()] if a.need else sorted(has, reverse=True) + ["large-text"]
    if keep_check.existing(keep):   # an app with one theme is proved in that theme only; every kept screen needs its feature check
        need = [s for s in need if s not in ("light", "dark") or s in keep_check.themes(keep)]
        for screen in data["screens"]:
            if not any(keep_check.norm(n) == keep_check.norm(screen) for n in keep.get("screens") or {}):
                continue
            c = next((v for n, v in (keep.get("checked") or {}).items() if keep_check.norm(n) == keep_check.norm(screen)), None)
            if not c:
                problems.append(f"{screen}: keep_check.py check was not run (are the app's own features still there?)")
            elif not c["ok"]:
                problems.append(f"{screen}: keep_check.py failed (a feature, colour or the navigation changed without a yes)")
            elif newest and c["at"] < newest - 1:
                problems.append(f"{screen}: keep_check.py is older than the latest code change; run it again")
    if not data["screens"]:
        problems.append("nothing recorded: run `proof.py record` on each screen's captures first")
    for screen, states in sorted(data["screens"].items()):
        for st in need:
            if st not in states:
                problems.append(f"{screen}: no {st} capture recorded")
        for st, rec in sorted(states.items()):
            cap = Path(rec["capture"])
            if not cap.exists():
                problems.append(f"{screen}/{st}: capture is gone ({cap})")
                continue
            if sha(cap) != rec["sha256"]:
                problems.append(f"{screen}/{st}: capture changed after it was checked; record it again")
            if newest and os.path.getmtime(cap) < newest - 1:
                problems.append(f"{screen}/{st}: capture is older than the latest code change; recapture and record")
            for c in rec["checks"]:
                if c["code"] != 0:
                    problems.append(f"{screen}/{st}: {Path(c['cmd'].split()[0]).name} failed: {c['last']}")
    for screen, states in sorted(data["screens"].items()):
        print(f"{screen}: " + ", ".join(f"{st} {'PASS' if all(c['code'] == 0 for c in r['checks']) else 'FAIL'}" for st, r in sorted(states.items())))
    if problems:
        print("PROOF INCOMPLETE")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("PROOF COMPLETE: every required capture exists, is newer than the code and passed its checks")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("capture")
    r.add_argument("--screen", required=True)
    r.add_argument("--state", required=True)
    r.add_argument("--primary")
    r.add_argument("--secondary")
    r.add_argument("--type")
    r.add_argument("--content", help="content-true art colour from the profile, passed to colour_check.py")
    r.add_argument("--mono-ok", action="store_true", help="monochrome on purpose, passed to colour_check.py")
    r.add_argument("--root", action="store_true")
    r.add_argument("--src", default=".")
    v = sub.add_parser("verify")
    v.add_argument("--need", help="states every screen must have; left out = the modes the app has + large-text")
    v.add_argument("--src", default=".")
    a = ap.parse_args()
    return record(a) if a.cmd == "record" else verify(a)


if __name__ == "__main__":
    sys.exit(main())
