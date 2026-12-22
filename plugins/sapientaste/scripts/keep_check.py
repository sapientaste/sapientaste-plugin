#!/usr/bin/env python3
"""Sapientaste · keep_check.py — an app that already exists keeps its own look and its own features.

The Keep list lives in .sapientaste/keep.json. It is written BEFORE any design work on an existing app, and nothing on it
changes without the person's yes. The direction board, the palette script, the colour check and the proof all read it.

  keep_check.py read <screenshot.png>                 measure the app's theme, page and strongest colours (to fill `init`)
  keep_check.py init --app "Tidemark" --theme dark --page "#171A26" --primary "#5E7BF0"
                     [--colour surface=#222636 --colour buy=#4F9A6B --colour sell=#D0504A] [--font "Manrope"]
                     [--nav "Home|Chart|Trade (centre)|Chat|More"] [--token-file app/theme.ts]
                     [--screen "Chart=price scale|indicators|sell and buy buttons with live prices|7 timeframes"]
  keep_check.py show                                  print the list and the question to ask before changing anything
  keep_check.py allow <item> --to "<new value>" --words "<what the person typed>"
                     items: theme · font · nav · colour.<name> (page, primary, …) · feature:<screen>/<feature>
  keep_check.py check --screen Chart --has "price scale=right edge|indicators=row under the timeframes|…"
                     [--capture after.png] [--nav "…"] [--font "…"]
                     PASS only when every kept feature is there, with WHERE you see it on the capture (open the picture and
                     read it off, never from memory), and the capture keeps the app's theme and page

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
        a, b = ("dark", "light") if is_dark(own) else ("light", "dark")
        return f"the app is {a} ({own}) and this page is {b} ({page}). " + ask("background", f"{a} {own}", f"{b} {page}")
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
    p = sub.add_parser("show")
    p = sub.add_parser("allow"); p.add_argument("item"); p.add_argument("--to", required=True); p.add_argument("--words", required=True)
    p = sub.add_parser("check"); p.add_argument("--screen", required=True); p.add_argument("--has", required=True)
    p.add_argument("--capture"); p.add_argument("--nav"); p.add_argument("--font"); p.add_argument("--primary")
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

    path, k = find(a.file or os.getcwd(), strict=a.cmd not in ("init", "new", "read"))
    target = path or os.path.join(a.file if a.file and os.path.isdir(a.file) else os.getcwd(), FILE)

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
        save(target, k)
        print(f"Saved to {target}"); print("\n".join(summary(k)))
        return 0

    if not k:
        print("FAIL no Keep list: run `init` for an existing app, or `new` for a new one."); return 1
    if a.cmd == "show":
        if not existing(k):
            print(f"{k.get('app')} is a new app: nothing to keep."); return 0
        print("\n".join(summary(k)))
        print('Before changing any of it, ask: "Keep your colours and layout as they are (recommended), or change something?"')
        return 0
    if a.cmd == "allow":
        if not existing(k):
            print("Nothing to allow: this is a new app."); return 0
        ok = a.item.lower() in ("theme", "font", "nav") or re.match(r"(colour\.[a-z0-9 _-]+|feature:.+/.+)$", a.item, re.I)
        if not ok:
            print("FAIL unknown item. Use theme · font · nav · colour.<name> · feature:<screen>/<feature>"); return 1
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
    if a.capture:
        page = measure(a.capture)[0][0]
        pp = None if in_brand(k, page) else page_problem(k, page)   # a card-heavy screen can be mostly `surface`
        if pp:
            fails.append(pp)
        else:
            print(f"page {page}: the app's own")
    for f in fails:
        print("FAIL", f)
    ok = not fails
    k.setdefault("checked", {})[a.screen] = {"ok": ok, "at": datetime.datetime.now().timestamp(), "capture": bool(a.capture)}
    save(path, k)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
