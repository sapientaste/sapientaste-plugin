#!/usr/bin/env python3
"""Sapientaste · keep_check.py — an app that already exists keeps its own look, its own features and what each control DOES.

The Keep list lives in .sapientaste/keep.json. It is written BEFORE any design work on an existing app, and nothing on it
changes without the person's yes. The direction board, the palette script, the colour check and the proof all read it.

  keep_check.py read <screenshot.png>                 measure the app's theme, page and strongest colours (to fill `init`)
  keep_check.py init --app "Tidemark" --theme dark --page "#171A26" --primary "#5E7BF0"
                     [--colour surface=#222636 --colour buy=#4F9A6B --colour sell=#D0504A] [--font "Manrope"]
                     [--nav "Home|Chart|Trade (centre)|Chat|More"] [--token-file app/theme.ts]
                     [--label "LIVE=#FFFFFF on #D2574E" --label "Trade=#FFFFFF on #2FA8A0"]   what stands on each coloured fill
                     [--screen "Chart=price scale|indicators|sell and buy buttons with live prices|7 timeframes"]
                     --does "Chart/7 timeframes=tap redraws the chart for that time (code)"   one per thing a person can tap, drag or
                     see moving: what HAPPENS, then where you know it from: (code) read in the code · (they said) · (guess) only a
                     picture. --does none = nothing on it can be tapped
  keep_check.py does "<screen>/<name>=<what happens>" … --words "<what the person typed>"      their answer replaces a guess
  keep_check.py does --no-answer                      asked, no reply: the guess stays, and you tell them
  keep_check.py show                                  print the list and the question to ask before changing anything
  keep_check.py allow <item> --to "<new value>" --words "<what the person typed>"
                     items: theme · font · nav · colour.<name> (page, primary, …) · label.<name> · feature:<screen>/<feature>
                            · behaviour:<screen>/<name>
  keep_check.py check --screen Chart --has "price scale=right edge|indicators=row under the timeframes|…"
                     [--capture after.png] [--nav "…"] [--font "…"] [--label "LIVE=#FFFFFF on #BF4339"]
                     PASS only when every kept feature is there, with WHERE you see it on the capture (open the picture and
                     read it off, never from memory), and the capture keeps the app's theme and page
                     --tried "7 timeframes=before.png>after.png"   one per control (or several with | between): tap it in the running app, one capture before
                     and one after (moving things: two captures a second apart). No simulator: "7 timeframes=code App/Chart.swift:88"
  keep_check.py dead [folder]                         buttons whose action is empty (works for a new app too)

A new app has no Keep list. Say so once: keep_check.py new --app "<name>" (the direction board asks for one or the other).
Exit code 1 = something on the list changed without a yes. Runs on any Python 3, no installs.
"""
import argparse, datetime, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(".sapientaste", "keep.json")
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
SAME = 0.03        # OKLab distance under which two colours are the same colour (screenshots shift a hex by 1-3 steps)


def oklab(h):
    c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def dist(a, b):
    return math.dist(oklab(a), oklab(b))


def hue(h):
    _, a, b = oklab(h)
    return math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def is_dark(h):
    return oklab(h)[0] < 0.5


def problem(k):
    """what is wrong with a keep.json (hand-written ones miss fields); None when it can be trusted."""
    if not isinstance(k, dict) or k.get("kind") not in ("new", "existing"):
        return '"kind" must be "existing" or "new"'
    if k["kind"] == "new":
        return None
    c = k.get("colours")
    if not isinstance(c, dict) or not HEX.match(str(c.get("page"))):
        return '"colours" needs the app\'s page hex'
    if not HEX.match(str(c.get("primary"))) and not k.get("mono"):
        return '"colours" needs the app\'s main colour'
    if any(not HEX.match(str(v)) for v in c.values()):
        return "every colour must be a #RRGGBB hex"
    if not isinstance(k.get("screens"), dict) or not k["screens"] or any(not isinstance(v, list) or not v for v in k["screens"].values()):
        return '"screens" needs every feature of each screen'
    return None


def find(*starts, strict=True):
    """walk up from each start (file or folder) to the nearest .sapientaste/keep.json → (path, data) or (None, None)."""
    seen = set()
    for s in starts:
        if not s:
            continue
        d = os.path.abspath(s)
        if not os.path.isdir(d):
            d = os.path.dirname(d)
        while d not in seen:
            seen.add(d)
            p = os.path.join(d, FILE)
            if os.path.isfile(p):
                try:
                    k = json.load(open(p, encoding="utf-8")); bad = problem(k)
                except ValueError:
                    k, bad = None, "not valid JSON"
                if bad and strict:   # fail closed: a broken list never counts as "nothing to keep"
                    sys.exit(f"RESULT: FAIL — the Keep list {p} cannot be read: {bad}. Never write it by hand: run "
                             "keep_check.py init (it replaces a broken file).")
                return p, None if bad else k
            d = os.path.dirname(d)
    return None, None


def existing(k):
    return bool(k) and k.get("kind") == "existing"


def allowed(k, item):
    """the value the person agreed to for this item, or None. The newest yes wins."""
    for a in reversed(k.get("allowed") or []):
        if a["item"].lower() == item.lower():
            return a["to"]
    return None


def current(k, name):
    """the colour that must be on screen now: the agreed new one, else the app's own."""
    v = allowed(k, f"colour.{name}")
    if v and HEX.match(v):
        return v
    return (k.get("colours") or {}).get(name)


def brand_colours(k):
    return {n: current(k, n) for n in (k.get("colours") or {}) if current(k, n)}


def in_brand(k, h, tol=SAME):
    return any(dist(h, c) <= tol for c in brand_colours(k).values())


def brand_hue(k, h_deg, span=28):
    """is this hue one of the app's own colours?"""
    for c in brand_colours(k).values():
        ch, hh = hue(c)
        if ch >= 0.04 and min(abs(hh - h_deg) % 360, 360 - abs(hh - h_deg) % 360) <= span:
            return True
    return False


def themes(k):
    """themes the app may be shown in: {"dark"}, {"light"} or both."""
    t = (allowed(k, "theme") or k.get("theme") or "").lower()
    return {x for x in ("light", "dark") if x in t} or {"light", "dark"}


def shade(h):
    return "dark" if is_dark(h) else "light"


def own_page(k, h):
    """may this colour fill the screen? One of the app's own, in a theme the app has: white text on a dark app's list is no white page"""
    return in_brand(k, h) and shade(h) in themes(k)


def ask(what, now, new):
    return f'ASK FIRST: "Your app\'s {what} is {now}. Keep it (recommended), or change it to {new}?" No answer = keep.'


def page_problem(k, page):
    """None when `page` is the app's own page colour (or an agreed one); else the reason, with the question to ask."""
    own = current(k, "page")
    if not own:
        return None
    pages = [c for n, c in brand_colours(k).items() if n.startswith("page")]   # page, page-light, page-dark
    if any(dist(page, c) <= SAME for c in pages):
        return None
    if is_dark(page) != is_dark(own) and not any(is_dark(c) == is_dark(page) for c in pages):
        if allowed(k, "theme") and shade(page) in themes(k):          # they said yes to this second theme
            return None
        a, b = ("dark", "light") if is_dark(own) else ("light", "dark")
        return (f"the app is {a} ({own}) and this page is {b} ({page}). " + ask("background", f"{a} {own}", f"{b} {page}") +
                f' They want a {b} theme next to it: keep_check.py allow theme --to "light + dark" --words "<what they typed>".')
    return f"the app's page is {own}, this one is {page}. " + ask("background", own, page)


def primary_problem(k, prim):
    own = current(k, "primary")
    if not own or not prim or not HEX.match(prim) or dist(prim, own) <= SAME:
        return None
    return f"the app's main colour is {own}, this one is {prim}. " + ask("main colour", own, prim)


def norm(s):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(s).lower()).split())


def split(s):
    return [x.strip() for x in str(s or "").split("|") if x.strip()]


def missing_features(k, screen, has):
    want = next((v for n, v in (k.get("screens") or {}).items() if norm(n) == norm(screen)), None)
    if want is None:
        return None
    have = [norm(h) for h in has]
    return [f for f in want if norm(f) not in have and allowed(k, f"feature:{screen}/{f}") is None]


# ───────────── what each control does ─────────────
CONTROL = re.compile(r"\b(buttons?|tabs?|switch|toggle|menu|search|slider|stepper|star(?! rating)|favourites?|favorites?|heart(?! rate)|likes?(?! count)|timeframes?|close (icon|x|cross)|add|"
                     r"edit|share|filters?|sort|picker|chips?|links?|fields?|swipe|drag|pull|zoom|pinch|scrub\w*|crosshair|checkbox|play|pause)\b", re.I)
LABEL = re.compile(r"\b(only|just) (shows?|displays?|a label|text|a number)\b|\bnot tappable\b|\bcan('|no)t be tapped\b", re.I)      # said to do nothing
SOURCE = re.compile(r"\s*\((code|they said|guess|guess, asked)\)\s*$", re.I)
VAGUE = re.compile(r"^(tap(ped)?:?\s*)?(it\s+)?(works?|same( as before)?|nothing|none|no action|todo|unknown|not sure|does its job|\?+)\b", re.I)
MOVES = re.compile(r"\b(drifts?|floats?|pulses?|breathes?|loops?|waves?|moves? (slowly|all|by itself|on its own)|all the time|blinks?|shimmers?|spins?|animates?)\b", re.I)
BIG = re.compile(r"\b(opens?|shows?|hides?|reveals?|collapses?|expands?|closes?|full ?screen|goes|jumps?|switch(es)?|changes?|redraws?|slides?|scrolls?|"
                 r"zooms?|filters?|sorts?|search(es)?|plays?|sheet|page|theme)\b", re.I)

SMALL = re.compile(r"\b(in place|its own|numbers?|values?|percent|points|icon|label|badge|star|heart|dot|mark(s|ed)?|lines?|crosshair|tag|tooltip|count|colou?r)\b", re.I)
JOB = 0.025        # a screen with live prices changes 0.7-1.1 % by itself, a real job 12-22 % (measured 2026-12-23)


def does_line(t):
    """'Chart/lightning=tap hides the row (code)' → (screen, name, what, source) or None"""
    left, eq, right = t.partition("="); scr, sl, name = left.partition("/")
    if not (eq and sl and scr.strip() and name.strip()):
        return None
    m = SOURCE.search(right)
    return scr.strip(), name.strip(), SOURCE.sub("", right).strip(), m[1].lower() if m else ""


def screen_key(k, screen):
    return next((n for n in k.get("screens") or {} if norm(n) == norm(screen)), None)


def add_does(k, lines, source=None):
    """write the behaviour lines into the list → problems"""
    bad = []
    for t in lines:
        d = does_line(t)
        if not d:
            bad.append(f'write it as "<screen>/<name>=<what happens> (code)": {t}'); continue
        scr, name, what, src = d; key = screen_key(k, scr); src = source or src
        if key is None or norm(name) not in [norm(f) for f in k["screens"][key]]:
            bad.append(f'"{scr}/{name}" is not on the Keep list. Use the names from --screen: {", ".join(k["screens"].get(key) or k["screens"])}'); continue
        if not LABEL.search(what) and (VAGUE.match(what) or len(what.split()) < 3):
            bad.append(f'{name}: say what happens on the screen ("tap hides or shows the Sell and Buy row"), not "{what}". Nothing in the code? Write your best guess with (guess).'); continue
        if not src:
            bad.append(f"{name}: end the line with where you know it from: (code), (they said) or (guess)"); continue
        k.setdefault("does", {}).setdefault(key, {})[norm(name)] = {"what": what, "from": src}
    return bad


def behaviours(k, screen=None):
    """[(screen, name, what, source)] that must still work; an agreed change wins, a removed feature drops out"""
    out = []
    for scr, m in (k.get("does") or {}).items():
        if screen is not None and norm(scr) != norm(screen):
            continue
        for f in k["screens"].get(scr) or []:
            d = m.get(norm(f))
            if d and allowed(k, f"feature:{scr}/{f}") is None:
                new = allowed(k, f"behaviour:{scr}/{f}")
                out.append((scr, f, new or d["what"], "they said" if new else d["from"]))
    return out


def ask_guesses(k, screen=None):
    g = [(f, w) for _, f, w, src in behaviours(k, screen) if src == "guess"]
    if not g:
        return None
    return ('ASK (Q-G): "I only have a picture, so I can\'t see what these do. My guess: ' + " · ".join(f"{f} = {w}" for f, w in g) +
            '. Is that right?" Then: keep_check.py does "<screen>/<name>=…" --words "<their answer>", or keep_check.py does --no-answer.')


def changed(a, b, level):
    """share of the screen (status bar left out) that differs by at least `level` of 255 between two captures; a turned phone = 1"""
    import _img
    wa, ha, ra = _img.load_rgb(a, width=201); wb, hb, rb = _img.load_rgb(b, width=201)
    if abs(ha - hb) > 2:
        return 1.0
    top, n, d = int(0.055 * ha), 0, 0
    for x, y in zip(ra[top:], rb[top:]):
        for p, q in zip(x, y):
            n += 1; d += max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])) >= level
    return d / max(1, n)


def tried_problem(root, what, proof):
    """(problem or None, the line to print) for one --tried"""
    m = re.match(r"code\s+(.+):(\d+)$", proof)
    if m:
        p = next((x for x in (m[1], os.path.join(root, m[1])) if os.path.isfile(x)), None)
        lines = open(p, encoding="utf-8", errors="replace").read().split("\n") if p else []
        if not p or not 0 < int(m[2]) <= len(lines):
            return f"{proof[5:]} is not there. Point at the line that runs when it is tapped", ""
        near = range(int(m[2]) - 1, int(m[2]) + 2)
        if any(n in near for n, _ in dead_in(p)):
            return f"the action at {m[1]}:{m[2]} is empty: wire it", ""
        return None, "read in the code, not tapped (say so to the person)"
    a, sep, b = (x.strip() for x in proof.partition(">"))
    if not sep or not a or not b:
        return 'give two captures, "before.png>after.png"', ""
    for x in (a, b):
        if not os.path.isfile(x):
            return f"{x} does not exist", ""
    if os.path.realpath(a) == os.path.realpath(b):
        return "that is the same picture twice", ""
    if MOVES.search(what):
        s = changed(a, b, 3)
        return (None, f"{s * 100:.1f} % of the screen moved") if s >= 0.005 else ("nothing moves between the two captures, it stands still", "")
    s = changed(a, b, 24)
    if s < 0.0002:
        return "nothing changed on the screen after the tap: the button does nothing", ""
    if BIG.search(what) and not SMALL.search(what) and s < JOB:
        return f"only {s * 100:.1f} % of the screen changed: that is its own icon or a live number, not what it should do", ""
    return None, f"{s * 100:.1f} % of the screen changed"


ARGS = r"(?:\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))"
EMPTY = r"(?:\s|//[^\n]*\n|/\*.*?\*/|(?:print|NSLog|debugPrint|console\.(?:log|warn))\([^()]*\);?)*"
DEAD = {".swift": re.compile(r"\bButton\s*" + ARGS + r"?\s*\{" + EMPTY + r"\}|\bButton\s*\((?:[^()]|\([^()]*\))*action:\s*\{" + EMPTY + r"\}", re.S),
        ".tsx": re.compile(r"\bonPress=\{(?:(?:async\s*)?\(\w*\)\s*=>\s*(?:\{" + EMPTY + r"\}|undefined|null|console\.\w+\([^()]*\))|undefined|null|noop)\}", re.S)}
DEAD[".jsx"] = DEAD[".tsx"]
JUST_CLOSES = re.compile(r"role:\s*\.cancel|Button\s*\(\s*\"(OK|Ok|Okay|Got it|Cancel)\"")          # an alert closes itself
NOT_OURS = {"node_modules", "Pods", "build", "Build", "DerivedData", "Carthage", "vendor", "dist", "SourcePackages"}


def dead_in(path):
    """[(line, code)] of buttons in this file whose action is empty"""
    rx = DEAD.get(os.path.splitext(path)[1])
    if not rx:
        return []
    if re.search(r"preview|snapshot|tests?\b|stories", os.path.basename(path), re.I):      # drawn for a picture, never tapped
        return []
    s = open(path, encoding="utf-8", errors="replace").read(); out = []; pre = s.find("#Preview")
    for m in rx.finditer(s):
        start = s.rfind("\n", 0, m.start()) + 1
        if "//" in s[start:m.start()] or JUST_CLOSES.search(m[0]) or 0 <= pre < m.start():
            continue
        end = s.find("\n", m.end()); out.append((s.count("\n", 0, m.start()) + 1, " ".join(s[start:end if end > 0 else None].split())[:110]))
    return out


def dead_buttons(root):
    """[(file:line, code)] in the project; other people's code and build folders are skipped"""
    out = []
    for d, sub, files in os.walk(root):
        sub[:] = sorted(x for x in sub if x not in NOT_OURS and not x.startswith("."))
        for f in sorted(files):
            p = os.path.join(d, f)
            out += [(f"{os.path.relpath(p, root)}:{n}", c) for n, c in dead_in(p)]
    return out


def label_pair(s):
    """'LIVE=#FFFFFF on #D2574E' → (name, label, fill), or None"""
    m = re.match(r"\s*(.+?)\s*=\s*(#[0-9A-Fa-f]{6})\s+on\s+(#[0-9A-Fa-f]{6})\s*$", s)
    return (norm(m[1]), m[2].upper(), m[3].upper()) if m else None


def label_problems(k, pairs, page):
    """a white label turned black (or the other way round) is a changed colour; near-black on a mid colour never on a light page"""
    import palette                                    # palette imports this file, so only here
    out = []
    had = {x for x in ("light", "dark") if x in (k.get("theme") or "").lower()}      # before any yes
    new_theme = bool(had) and shade(page) not in had        # a theme the app never had: our label rule, not the other theme's labels
    for n, lab, fill in pairs:
        old = None if new_theme else (k.get("labels") or {}).get(n)
        flip = old and is_dark(old[0]) != is_dark(lab)
        if flip and not allowed(k, "label." + n):
            out.append(f"the label on {n} was {old[0]} and is now {lab}. " + ask(f"label on {n}", old[0], lab) +
                       f" White too weak? Keep it white and deepen the fill: {palette.on_fill(old[1])[0]} for an icon or big text, "
                       f"{palette.on_fill(old[1], True)[0]} for small text.")
        elif is_dark(lab) and not is_dark(page) and palette.on_fill(fill)[1] == "#FFFFFF" and palette.oklch(fill)[1] >= 0.04 and not (old and is_dark(old[0])):
            out.append(f"near-black on {fill} ({n}) on a light page: use white on {palette.on_fill(fill)[0]} (icon, big text) or "
                       f"{palette.on_fill(fill, True)[0]} (small text).")
        if palette.contrast(lab, fill) < 3:
            out.append(f"{n}: {lab} on {fill} is {palette.contrast(lab, fill):.2f}:1. Use {palette.on_fill(fill)[0]} (icon, big text) or {palette.on_fill(fill, True)[0]} (small text).")
    return out


def measure(path, box=None):
    """dominant colours of a screenshot, the status-bar strip left out → [(hex, share)]"""
    import _img
    from collections import Counter
    w, h, rows = _img.load_rgb(path, width=201, box=box)
    px = [p for r in rows[int(0.055 * h):] for p in r]
    c = Counter((p[0] // 8, p[1] // 8, p[2] // 8) for p in px)
    mem = {}
    for p in px:
        mem.setdefault((p[0] // 8, p[1] // 8, p[2] // 8), []).append(p)
    out = []
    for key, n in c.most_common(40):
        ps = mem[key]
        out.append(("#%02X%02X%02X" % tuple(sorted(p[i] for p in ps)[len(ps) // 2] for i in range(3)), n / len(px)))
    return out


def save(path, k):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(k, fh, indent=1, ensure_ascii=False)


def summary(k):
    cols = ", ".join(f"{n} {c}" for n, c in brand_colours(k).items())
    out = [f"Keep list for {k.get('app', 'this app')}: {k.get('theme')} theme · {cols}"]
    if k.get("font"):
        out.append(f"font: {allowed(k, 'font') or k['font']}")
    if k.get("nav"):
        out.append("navigation: " + " · ".join(split(allowed(k, "nav")) or k["nav"]))
    for n, v in (k.get("screens") or {}).items():
        out.append(f"{n} keeps: " + " · ".join(v))
        out += [f"  {f}: {w} ({src})" for _, f, w, src in behaviours(k, n)]
    for a in k.get("allowed") or []:
        out.append(f"agreed change: {a['item']} → {a['to']} (\"{a['words']}\", {a['date']})")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", help="the project folder (default: the nearest .sapientaste/keep.json above this folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("read"); p.add_argument("image")
    p = sub.add_parser("new"); p.add_argument("--app", required=True)
    p = sub.add_parser("init")
    p.add_argument("--app", required=True); p.add_argument("--theme", required=True, choices=["light", "dark", "light + dark"])
    p.add_argument("--page", required=True); p.add_argument("--primary", required=True, help='hex, or "none" for a black / white app')
    p.add_argument("--colour", action="append", default=[], metavar="NAME=#HEX"); p.add_argument("--font", default="")
    p.add_argument("--nav", default=""); p.add_argument("--token-file", default="")
    p.add_argument("--screen", action="append", default=[], metavar="NAME=a|b|c")
    p.add_argument("--label", action="append", default=[], metavar="NAME=#HEX on #HEX")
    p.add_argument("--does", action="append", default=[], metavar="SCREEN/NAME=what happens (code)")
    p = sub.add_parser("does"); p.add_argument("line", nargs="*"); p.add_argument("--words", default=""); p.add_argument("--no-answer", action="store_true")
    p = sub.add_parser("dead"); p.add_argument("folder", nargs="?", default=".")
    p = sub.add_parser("show")
    p = sub.add_parser("allow"); p.add_argument("item"); p.add_argument("--to", required=True); p.add_argument("--words", required=True)
    p = sub.add_parser("check"); p.add_argument("--screen", required=True); p.add_argument("--has", required=True)
    p.add_argument("--capture"); p.add_argument("--nav"); p.add_argument("--font"); p.add_argument("--primary")
    p.add_argument("--label", action="append", default=[], metavar="NAME=#HEX on #HEX"); p.add_argument("--page")
    p.add_argument("--tried", action="append", default=[], metavar="NAME=before.png>after.png")
    a = ap.parse_args()

    if a.cmd == "read":
        cols = measure(a.image)
        page = cols[0]
        print(f"theme: {'dark' if is_dark(page[0]) else 'light'}")
        print(f"page: {page[0]} ({page[1] * 100:.0f} % of the screen)")
        strong, seen = [], []
        for h, s in cols[1:]:
            c, hh = hue(h)
            if c >= 0.08 and all(min(abs(hh - x), 360 - abs(hh - x)) > 20 for x in seen):
                seen.append(hh); strong.append(f"{h} ({s * 100:.1f} %)")
        print("strong colours:", ", ".join(strong[:6]) or "none")
        print("Read the exact values from the app's theme file when there is one; a screenshot is only the fallback. "
              "Then list every feature you can see on the screen and run `init`.")
        return 0

    if a.cmd == "dead":
        d = dead_buttons(a.folder)
        for w, c in d:
            print(f"FAIL {w}  {c}")
        print(f"RESULT: {'FAIL' if d else 'PASS'}" + (f" ({len(d)} button(s) do nothing: wire each one, or ask the person what it should do)" if d else ""))
        return 1 if d else 0

    path, k = find(a.file or os.getcwd(), strict=a.cmd not in ("init", "new", "read"))
    target = path or os.path.join(a.file if a.file and os.path.isdir(a.file) else os.getcwd(), FILE)

    pairs = [label_pair(x) for x in getattr(a, "label", [])]
    if None in pairs:
        print('FAIL write a label as --label "LIVE=#FFFFFF on #D2574E" (the text or icon colour, then the fill).'); return 1
    if a.cmd in ("new", "init") and existing(k):
        print(f"FAIL a Keep list already exists ({path}). It is never overwritten: use `allow` with the person's words.")
        return 1
    if a.cmd == "new":
        save(target, {"app": a.app, "kind": "new"})
        print(f"{a.app} is a new app: nothing to keep. Saved to {target}.")
        return 0
    if a.cmd == "init":
        cols = {"page": a.page}
        if a.primary.lower() != "none":
            cols["primary"] = a.primary
        for c in a.colour:
            n, _, h = c.partition("=")
            cols[n.strip().lower()] = h.strip()
        bad = [f"{n}={h}" for n, h in cols.items() if not HEX.match(h)]
        if bad:
            print("FAIL not a hex colour: " + ", ".join(bad)); return 1
        th = "dark" if is_dark(a.page) else "light"
        if a.theme != "light + dark" and a.theme != th:
            print(f"FAIL --theme {a.theme} but the page {a.page} is {th}."); return 1
        if a.theme == "light + dark" and not any(n.startswith("page-") for n in cols):
            print("FAIL a light + dark app needs both pages: add --colour page-dark=#HEX (or page-light=#HEX)."); return 1
        screens = {}
        for s in a.screen:
            n, _, v = s.partition("=")
            screens[n.strip()] = split(v)
        if not screens or any(not v for v in screens.values()):
            print('FAIL list what the screen already does: --screen "Chart=price scale|indicators|…" (every control, number '
                  "and tool a person can see).")
            return 1
        lumped = [f for v in screens.values() for f in v if f.count(",") >= 2]
        if lumped:   # five features under one name hide the one that gets lost
            print("FAIL one name per feature, split with |: " + " / ".join(lumped)); return 1
        k = {"app": a.app, "kind": "existing", "theme": a.theme, "colours": {n: h.upper() for n, h in cols.items()},
             "mono": a.primary.lower() == "none", "font": a.font, "nav": split(a.nav), "token_file": a.token_file, "screens": screens, "allowed": []}
        if pairs:
            k["labels"] = {n: [l, f] for n, l, f in pairs}
        k["does"] = {}
        bad = add_does(k, [x for x in a.does if x.strip().lower() != "none"])
        told = {(scr, norm(f)) for scr, f, _, _ in behaviours(k)}
        quiet = [(scr, f) for scr, v in screens.items() for f in v if (scr, norm(f)) not in told]
        need = [f"{scr}/{f}" for scr, f in quiet if CONTROL.search(f)]
        if need:
            bad.append("say what each of these does when a person taps or drags it, one --does each: " + " · ".join(need) +
                       '. Example: --does "' + need[0] + '=tap hides or shows the Sell and Buy row (code)". Read it in the code; (guess) when you only have a picture; it is no button at all: "=only shows … (code)".')
        elif not a.does:
            bad.append('say what the controls do: one --does "<screen>/<name>=<what happens> (code)" each, or --does none when nothing on it can be tapped.')
        if bad:
            print("\n".join("FAIL " + b for b in bad)); return 1
        root = os.path.dirname(os.path.dirname(os.path.abspath(target)))
        k["dead"] = sorted({c for _, c in dead_buttons(root)})         # empty buttons they already had are theirs, not ours
        save(target, k)
        print(f"Saved to {target}"); print("\n".join(summary(k)))
        if quiet:
            print("These only show something, nobody can tap them: " + " · ".join(f for _, f in quiet) + ". Wrong? Add it: keep_check.py does …")
        if ask_guesses(k):
            print(ask_guesses(k))
        return 0

    if not k:
        print("FAIL no Keep list: run `init` for an existing app, or `new` for a new one."); return 1
    if a.cmd == "show":
        if not existing(k):
            print(f"{k.get('app')} is a new app: nothing to keep."); return 0
        print("\n".join(summary(k)))
        print('Before changing any of it, ask: "Keep your colours and layout as they are (recommended), or change something?"')
        return 0
    if a.cmd == "does":
        if not existing(k):
            print("Nothing to keep: this is a new app."); return 0
        if a.no_answer:
            for m in (k.get("does") or {}).values():
                for d in m.values():
                    d["from"] = "guess, asked" if d["from"] == "guess" else d["from"]
            save(path, k); print("kept as guesses. Tell them in your reply which buttons you guessed."); return 0
        known = {(scr, norm(f)): src for scr, f, _, src in behaviours(k)}
        for t in a.line:
            d = does_line(t); src = known.get((screen_key(k, d[0]), norm(d[1]))) if d else None
            if src and len(a.words.strip()) < 2:
                print(f'FAIL "{d[1]}" is already on the list. A guess is replaced with --words "<what the person typed>"; a real change '
                      f'needs their yes: keep_check.py allow "behaviour:{d[0]}/{d[1]}" --to "…" --words "…"'); return 1
            if src and not src.startswith("guess"):
                print(f'FAIL "{d[1]}" is known from {src}. Changing it needs their yes: keep_check.py allow "behaviour:{d[0]}/{d[1]}" --to "…" --words "…"'); return 1
        bad = add_does(k, a.line, "they said" if a.words.strip() else None)
        if bad or not a.line:
            print("\n".join("FAIL " + b for b in bad) or 'FAIL say what: keep_check.py does "<screen>/<name>=<what happens> (code)"'); return 1
        save(path, k); print("\n".join(f"{f}: {w} ({src})" for _, f, w, src in behaviours(k)))
        return 0
    if a.cmd == "allow":
        if not existing(k):
            print("Nothing to allow: this is a new app."); return 0
        ok = a.item.lower() in ("theme", "font", "nav") or re.match(r"(colour\.[a-z0-9 _-]+|label\..+|(feature|behaviour):.+/.+)$", a.item, re.I)
        if not ok:
            print("FAIL unknown item. Use theme · font · nav · colour.<name> · label.<name> · feature:<screen>/<feature> · behaviour:<screen>/<name>"); return 1
        if len(a.words.strip()) < 2:
            print("FAIL --words must hold what the person typed. No yes, no change."); return 1
        if a.item.lower().startswith("colour.") and not HEX.match(a.to):
            print("FAIL --to must be a hex colour."); return 1
        if a.item.lower().startswith("feature:"):
            scr, _, f = a.item[8:].partition("/")
            if f and f not in (missing_features(k, scr, []) or []):
                print(f'FAIL "{f}" is not on the Keep list of {scr}.'); return 1
        k.setdefault("allowed", []).append({"item": a.item, "to": a.to, "words": a.words.strip(), "date": datetime.date.today().isoformat()})
        save(path, k); print(f"agreed: {a.item} → {a.to}")
        return 0

    # check
    if not existing(k):
        print("RESULT: PASS (new app: nothing to keep)"); return 0
    fails = []
    seen = [x.rpartition("=") if "=" in x else (x, "", "") for x in split(a.has)]
    blind = [n for n, _, w in seen if len(w.strip()) < 2]
    if blind:
        fails.append("say where each feature is on the capture (name=place), read off the picture: " + " · ".join(blind))
    miss = missing_features(k, a.screen, [n for n, _, _ in seen])
    if miss is None:
        fails.append(f'"{a.screen}" is not on the Keep list ({", ".join(k["screens"])}). A new screen → no feature check; an old one '
                     "→ add it to keep.json first.")
    for f in miss or []:
        fails.append(f'feature gone: "{f}". Put it back, or ' + f'ASK FIRST: "{a.screen} has {f} today. Keep it (recommended), or remove it?" No answer = keep.')
    if a.nav is not None and k.get("nav"):
        own = split(allowed(k, "nav")) or k["nav"]
        if [norm(x) for x in split(a.nav)] != [norm(x) for x in own]:
            fails.append("navigation changed. " + ask("navigation", " · ".join(own), " · ".join(split(a.nav))))
    if a.font and k.get("font") and norm(a.font) != norm(allowed(k, "font") or k["font"]):
        fails.append("font changed. " + ask("font", allowed(k, "font") or k["font"], a.font))
    if a.primary:
        pr = primary_problem(k, a.primary)
        if pr:
            fails.append(pr)
    page = measure(a.capture)[0][0] if a.capture else a.page or k["colours"]["page"]
    fails += label_problems(k, pairs, page)
    def elsewhere(n):       # "SELL and BUY row" stands on Chart only: nobody can read SELL off a picture of Home
        on = [s for s, fs in (k.get("screens") or {}).items() if any(re.search(r"\b%s\b" % re.escape(norm(n)), norm(f)) for f in fs)]
        return bool(on) and screen_key(k, a.screen) not in on
    lost = [n for n in (k.get("labels") or {}) if n not in [p[0] for p in pairs] and not elsewhere(n)]
    if pairs and lost:
        fails.append("read the label and the fill of these off the capture too: " + " · ".join(lost))
    # what each control does: tried in the running app, not read off a still picture
    must = [b for b in behaviours(k, a.screen) if not LABEL.search(b[2])]          # a label has nothing to try
    a.tried = [x for t in a.tried for x in re.split(r"\|(?=[^|=>]+=)", t)]          # several in one go, like --has
    tried = {norm(n): w.strip() for n, _, w in (t.partition("=") for t in a.tried)}
    if not (k.get("does") or {}).get(screen_key(k, a.screen)) and "does" not in k:
        print("NOTE this list is older and does not say what the controls do. Add it: keep_check.py does "
              f'"{a.screen}/<name>=<what happens> (code)" …, then try each one.')
    todo = [f for _, f, _, _ in must if norm(f) not in tried]
    if todo:
        fails.append("tap each of these in the running app and show it still does its job: " + " · ".join(todo) +
                     f'. One capture before and one after: --tried "{todo[0]}=before.png>after.png" (no simulator: "{todo[0]}=code <file>:<line>").')
    root = os.path.dirname(os.path.dirname(os.path.abspath(path)))
    for _, f, what, _ in must:
        if norm(f) in tried:
            why, line = tried_problem(root, what, tried[norm(f)])
            if why:
                fails.append(f'"{f}" should: {what}. But {why}.')
            else:
                print(f'tried {f}: {line}. Open {tried[norm(f)].rpartition(">")[2].strip()} and see for yourself: {what}?')
    if ask_guesses(k, a.screen):
        fails.append(ask_guesses(k, a.screen))
    told = [f"{f} = {w}" for _, f, w, src in must if src == "guess, asked"]
    if told:
        print("TELL THEM in your reply that you guessed these: " + " · ".join(told))
    for where, code in dead_buttons(root):
        if code in (k.get("dead") or []):
            print(f"NOTE {where} was already an empty button in their app: tell them, ask what it should do. {code}")
        elif "dead" in k:
            fails.append(f"{where} is a button that does nothing: {code}. Wire it, or ask what it should do.")
        else:
            print(f"NOTE {where} is a button that does nothing: {code}")
    if a.capture:
        pp = None if own_page(k, page) else page_problem(k, page)   # a card-heavy screen can be mostly `surface`
        if pp:
            fails.append(pp)
        else:
            print(f"page {page}: " + ("the app's own" if own_page(k, page) else "the theme they agreed to"))
    for f in fails:
        print("FAIL", f)
    ok = not fails
    k.setdefault("checked", {})[a.screen] = {"ok": ok, "at": datetime.datetime.now().timestamp(), "capture": bool(a.capture)}
    save(path, k)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
