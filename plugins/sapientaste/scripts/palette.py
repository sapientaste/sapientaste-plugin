#!/usr/bin/env python3
"""Sapientaste · palette.py — build (or check) an app's whole colour system from ONE primary colour, the same way on
every model. Pure Python, no installs.

  python3 palette.py --primary "#0870F8"                       # secondary chosen by the pair rule (complement first)
  python3 palette.py --primary "#0870F8" --secondary "#FECD01"  # secondary taken from a reference app
  python3 palette.py --primary none                              # neutral-only app (black / white main button)
  python3 palette.py --primary "#58C800" --pair none             # one primary, no secondary
  python3 palette.py --check "#1A6FE1,#4F8A5B,#D9C7A8,#B46D10"   # check a list of fills an app already uses
  An app that already exists (.sapientaste/keep.json): its own page, surfaces, ink and main colour are printed as they
  are, never rebuilt; another --primary is refused until the person said yes (keep_check.py allow).
  options: --neutral pure|cool   --brand (the person's own brand colour: skips the never-list)   --json

What it decides (rules from craft guide `colour-system`, measured on 6,555 screens of 231 apps):
  page / surface / hairline / ink  = pure neutral greys (never cream, beige, sand or any warm tint)
  primary                           = the one action + selection colour (or neutral black / white)
  secondary                         = the primary's complement when that hue is allowed, else the measured pair
  tints, shades, labels, dark mode  = computed in OKLCH and contrast-checked (WCAG)
  status                            = fixed small-mark colours
  art                               = the same two families + neutrals (+ at most one content-true colour)
Exit code 1 when a never-list colour is used without --brand, or a check fails.
"""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keep_check

# ───────────── colour maths (OKLCH, sRGB gamut, WCAG contrast) ─────────────
def _lin(c): return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
def _gam(c): return 1.055 * (c ** (1 / 2.4)) - 0.055 if c > 0.0031308 else 12.92 * c
def hex2rgb(h):
    h = h.strip().lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def rgb2hex(rgb): return "#%02X%02X%02X" % tuple(max(0, min(255, round(v * 255))) for v in rgb)
def oklch(hexc):
    r, g, b = (_lin(v) for v in hex2rgb(hexc))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b2 = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360
def _rgb(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
def hexof(L, C, h):
    """OKLCH → hex; chroma is reduced until the colour fits sRGB."""
    L = max(0.0, min(1.0, L))
    for _ in range(60):
        rgb = _rgb(L, C, h)
        if all(-0.0005 <= v <= 1.0005 for v in rgb):
            break
        C *= 0.96
    return rgb2hex(tuple(_gam(max(0, min(1, v))) for v in rgb))
def lum(hexc):
    r, g, b = (_lin(v) for v in hex2rgb(hexc)); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    x, y = lum(a), lum(b); return (max(x, y) + 0.05) / (min(x, y) + 0.05)
def hdiff(a, b):
    d = abs(a - b) % 360; return min(d, 360 - d)

# ───────────── families and the never-list ─────────────
FAMILIES = ((15, "pink"), (34, "red"), (70, "orange"), (110, "yellow"), (135, "lime"), (165, "green"), (200, "teal"),
            (235, "sky"), (272, "blue"), (285, "indigo"), (310, "violet"), (345, "purple"), (361, "pink"))
def family(h):
    for lim, n in FAMILIES:
        if h < lim:
            return n
def klass(hexc):
    """neutral | never:<name> | <family>"""
    L, C, h = oklch(hexc)
    if C < 0.004 or (C < 0.018 and not 25 <= h <= 115):
        return "neutral"
    if C < 0.018:
        return "never:warm tint (cream / ivory)"
    if 0.018 <= C < 0.10 and 35 <= h <= 100 and 0.60 <= L <= 0.95:
        return "never:skin / beige / sand / peach"
    if 0.08 <= C <= 0.17 and 25 <= h <= 62 and 0.42 <= L <= 0.74:
        return "never:terracotta / rust / clay"
    if C < 0.04:
        return "neutral" if not 25 <= h <= 115 else "never:warm tint (cream / ivory)"
    if 272 <= h < 285:
        return "never:indigo"
    if 285 <= h < 345:
        return "never:purple / violet"
    if (h >= 345 or h < 15) and L >= 0.55:
        return "never:pink"
    return family(h)

# Secondary hue for each primary family. First choice = the complement (hue + 180°) when it lands on an allowed
# family. Green, lime and teal have complements inside the never-list (purple / pink), so they use the pair that real
# apps use most (measured in real apps: green + orange, green + blue, lime + blue, teal + red).
MEASURED_PAIR = {"green": 55, "lime": 262, "teal": 28}
# Natural lightness / strength of a secondary fill per family (bright, readable with a dark label or as art).
SEC_LC = {"red": (0.66, 0.20), "orange": (0.77, 0.17), "yellow": (0.87, 0.17), "lime": (0.86, 0.19),
          "green": (0.72, 0.19), "teal": (0.72, 0.12), "sky": (0.75, 0.13), "blue": (0.60, 0.19)}

def vivid(h, target=None):
    """The lightest L (0.90 → 0.55) at which this hue still reaches the target chroma inside sRGB — a clear, strong
    colour instead of a pale one (a pale yellow-orange reads as sand / skin)."""
    if target is None:  # teal and sky go neon at full strength; real apps keep them softer
        target = 0.12 if 165 <= h < 235 else 0.17
    best = (0.7, 0.0)
    for i in range(36):
        L = 0.90 - i * 0.01
        C = oklch(hexof(L, target, h))[1]
        if C >= 0.95 * target:
            return L, target
        if C > best[1]:
            best = (L, C)
    return best


def secondary_for(h):
    hc = (h + 180) % 360
    if 262 <= hc < 285:  # keep a blue complement clearly blue, away from indigo
        hc = 258
    L, C = vivid(hc)
    if not klass(hexof(L, C, hc)).startswith("never"):
        return hc, "complement (180°)"
    f = family(h)
    if f in MEASURED_PAIR:
        t = MEASURED_PAIR[f]
        return t, f"measured pair ({round(hdiff(h, t))}° apart; the true complement is in the never-list)"
    edge = min((268, 22), key=lambda e: hdiff(hc, e))
    return edge, f"near-complement ({round(hdiff(h, edge))}° apart; the true complement is in the never-list)"

def label_on(fill):
    """Label colour on a fill: white if ≥ 4.5:1, else near-black, else None (fill must change)."""
    if contrast("#FFFFFF", fill) >= 4.5:
        return "#FFFFFF"
    if contrast("#111111", fill) >= 4.5:
        return "#111111"
    return None

def light_hue(L, h):
    """Light fills (yellow, lime, light mint, any fill with OKLCH L >= 0.80) are the only chromatic buttons that take a
    dark label. Measured on 461 coloured CTAs from the library images (2026-12-10): yellow 22 / 22 dark label; orange
    31 / 35, red 29 / 39, teal 21 / 22, blue 262 / 267, violet 20 / 22 and mid greens carry a WHITE label."""
    return L >= 0.80 or 85 <= h <= 125

def fit_button(L, C, h):
    """Label on a chromatic main button:
    WHITE label on every mid or dark saturated fill (orange, red, green, teal, blue, violet). Button labels are
    >= 17 pt semibold = large text, so the floor is 3:1 (WCAG large text); aim for 4.5:1. If white is under 3:1, deepen
    the fill until it reaches 3:1 (real apps keep their bright brand fill; they do not go muddy). Only light fills
    (light_hue) take a near-black label, at >= 4.5:1. Never a black label on orange, red, green, teal or blue."""
    fill = hexof(L, C, h)
    if light_hue(L, h) and contrast("#111111", fill) >= 4.5:
        return fill, "#111111"
    while L > 0.2 and contrast("#FFFFFF", hexof(L, C, h)) < 3.0:
        L -= 0.01
    return hexof(L, C, h), "#FFFFFF"

def on_fill(fill, small=False):
    """(fill, label) for text or an icon on ANY coloured fill: badge, tag, price tag, Buy / Sell, icon button, tab-bar centre
    button, main button. WHITE on red, orange, green, teal, blue, violet; a fill too light for white is deepened, same hue,
    only as far as needed (3:1 for icons and text >= 17 pt semibold, 4.5:1 for smaller text). Near-black only on yellow, lime
    and pale mint. On light screens 19 of 20 measured apps put white on red, green or teal (2026-12-23)."""
    L, C, h = oklch(fill)
    if C < 0.04:                                                      # black, white, grey: whichever reads
        return fill.upper(), label_on(fill) or "#FFFFFF"
    if light_hue(L, h) and contrast("#111111", fill) >= 4.5:
        return fill.upper(), "#111111"
    out = fill.upper()
    while L > 0.2 and contrast("#FFFFFF", out) < (4.5 if small else 3.0):
        L -= 0.004; out = hexof(L, C, h)
    if klass(out).startswith("never") and not klass(fill).startswith("never"):       # deepened into clay or pink: the nearest clean one
        near = [(abs(dl) * 2 + dc + dh / 200, c) for dl in (0, -0.02, -0.04, -0.06, -0.08, -0.12) for dc in (0, 0.02, 0.04, 0.06, 0.08, 0.10)
                for dh in (0, 2, 4, 8, 12) for c in (hexof(L + dl, C + dc, h + (dh if h < 25 else -dh)),)
                if not klass(c).startswith("never") and contrast("#FFFFFF", c) >= (4.5 if small else 3.0)]
        if not near and contrast("#111111", fill) >= 4.5:                              # a small tag on amber: white would need brown
            return fill.upper(), "#111111"
        out = min(near)[1] if near else out
    return out, "#FFFFFF"

NEUTRALS = {
    "pure": {"light": {"page": "#FFFFFF", "surface": "#F5F5F5", "surface2": "#E5E5E5", "hairline": "#E5E5E5",
                       "ink": "#1A1A1A", "ink2": "#434343", "ink3": "#575757"},
             "dark": {"page": "#000000", "surface": "#1A1A1A", "surface2": "#292929", "hairline": "#434343",
                      "ink": "#FFFFFF", "ink2": "#D6D6D6", "ink3": "#8A8A8A"}},
    "cool": {"light": {"page": "#FFFFFF", "surface": "#F4F5F7", "surface2": "#E9EBEF", "hairline": "#DFE2E7",
                       "ink": "#101114", "ink2": "#595D66", "ink3": "#676B74"},
             "dark": {"page": "#000000", "surface": "#1B1C1F", "surface2": "#292B2F", "hairline": "#35373C",
                      "ink": "#FFFFFF", "ink2": "#B1B4BA", "ink3": "#8C9098"}},
}
STATUS = {"light": {"success": "#178548", "warning": "#9A6700", "error": "#D3302F"},
          "dark": {"success": "#4CC37D", "warning": "#F5B54A", "error": "#FF6B61"}}

def text_tone(C, h, tint):
    """Dark-mode "shade" = the colour's TEXT tone (links, labels on its tint). In dark it must be LIGHTER than the fill,
    not darker: the first lightness from 0.70 up that reads ≥ 4.5:1 on #000000, #1A1A1A and the dark tint."""
    for i in range(0, 13):
        c = hexof(0.70 + i * 0.02, C * 0.8, h)
        if min(contrast(c, "#000000"), contrast(c, "#1A1A1A"), contrast(c, tint)) >= 4.5:
            return c
    return hexof(0.94, C * 0.5, h)


def own_theme(keep, mode):
    """the app's own colours for one theme: {token: hex}. Names are ours (page, surface, ink …); a `-dark` / `-light` suffix
    belongs to that theme only, a name without one belongs to the theme of the app's page."""
    c = keep_check.brand_colours(keep); base = "dark" if keep_check.is_dark(c["page"]) else "light"; out = {}
    for n, h in c.items():
        name, _, suf = n.rpartition("-")
        if suf in ("light", "dark"):
            if suf == mode:
                out[name] = h
        elif mode == base or n == "primary":
            out.setdefault(n, h)
    return out


def build(primary, secondary, pair, neutral, brand, keep=None):
    out = {"notes": [], "fail": []}
    N = NEUTRALS[neutral]
    out["light"], out["dark"] = dict(N["light"]), dict(N["dark"])
    if keep:
        brand = True
        pr = keep_check.primary_problem(keep, primary)
        if pr:
            out["fail"].append(pr)
    if primary in (None, "none"):
        out["scheme"] = "neutral only"
        out["light"].update(primary="#111111", onPrimary="#FFFFFF"); out["dark"].update(primary="#FFFFFF", onPrimary="#111111")
        out["notes"].append("Main button is near-black in light and white in dark. This is the most common main button in the library (light: 46 % of measured buttons are black / white / grey; dark: 78 %).")
    else:
        k = klass(primary)
        if k.startswith("never") and not brand:
            out["fail"].append(f"primary {primary} is {k[6:]} — on the never-list. Pick another primary, or pass --brand if it is the person's own brand colour.")
        if k == "neutral":
            out["fail"].append(f"primary {primary} is a neutral; use --primary none for a neutral-only app.")
        L, C, h = oklch(primary)
        fill, lab = fit_button(L, C, h)
        if fill != primary.upper() and not keep:
            out["notes"].append(f"primary {primary} is too light for a white label (3:1); button fill deepened to {fill}. Use {primary} only for large fills and art.")
        out["light"].update(primary=fill, onPrimary=lab, primaryTint=hexof(0.955, 0.03, h), primaryShade=hexof(max(0.2, oklch(fill)[0] - 0.12), C, h))
        # dark mode keeps the white-label fill (a lighter orange would need a black label: never)
        dfill = fill if lab == "#FFFFFF" else hexof(min(0.78, oklch(fill)[0] + 0.04), C * 0.92, h)
        dtint = hexof(0.27, 0.05, h)
        out["dark"].update(primary=dfill, onPrimary=lab if dfill == fill else (label_on(dfill) or "#111111"), primaryTint=dtint, primaryShade=text_tone(C, h, dtint))
        out["scheme"] = "neutral + one primary"
        if pair != "none":
            if secondary:
                Ls, Cs, hs = oklch(secondary); how = "given (from a reference)"
                ks = klass(secondary)
                if ks.startswith("never") and not brand:
                    out["fail"].append(f"secondary {secondary} is {ks[6:]} — on the never-list.")
                if hdiff(h, hs) < 40:
                    out["fail"].append(f"secondary {secondary} is only {round(hdiff(h, hs))}° from the primary: it reads as a mismatched shade. Use a tint / shade of the primary instead, or a hue ≥ 90° away.")
            else:
                hs, how = secondary_for(h); Ls, Cs = vivid(hs)
                secondary = hexof(Ls, Cs, hs)
            ang = round(hdiff(h, hs))
            rel = "complementary" if 150 <= ang <= 210 else "near-complementary" if 120 <= ang < 150 else "contrasting" if 60 <= ang < 120 else "neighbour"
            out["pair"] = {"angle": ang, "relation": rel, "how": how}
            out["light"].update(secondary=secondary.upper(), onSecondary=label_on(secondary) or "#111111", secondaryTint=hexof(0.955, 0.035, hs), secondaryShade=hexof(max(0.25, Ls - 0.14), Cs, hs))
            stint = hexof(0.28, 0.05, hs)
            out["dark"].update(secondary=hexof(min(0.88, Ls + 0.02), Cs * 0.95, hs), onSecondary="#111111" if Ls > 0.6 else "#FFFFFF", secondaryTint=stint, secondaryShade=text_tone(Cs, hs, stint))
            out["scheme"] = "primary + secondary pair"
    for key, base in (("primaryShade", "primary"), ("secondaryShade", "secondary")):  # an orange shade must not land on terracotta
        for mode in ("light", "dark"):
            sh = out[mode].get(key)
            if sh and klass(sh).startswith("never"):
                L0, C0, h0 = oklch(out[mode][base])
                if mode == "light":
                    cands = (hexof(L0 - d, C0, h0) for d in (0.22, 0.30, 0.38))
                else:  # dark: the shade is a text tone, so move LIGHTER and keep ≥ 4.5:1 on #000000 / #1A1A1A
                    cands = (c for c in (hexof(min(0.96, oklch(sh)[0] + d), C0 * 0.8, h0) for d in (0.04, 0.08, 0.12, 0.16, 0.20))
                             if min(contrast(c, "#000000"), contrast(c, "#1A1A1A")) >= 4.5)
                fixed = next((c for c in cands if not klass(c).startswith("never")), None)
                if fixed:
                    out[mode][key] = fixed
                else:
                    out[mode].pop(key)
    for key in ("primaryTint", "secondaryTint"):
        t = out["light"].get(key)
        if t and klass(t).startswith("never"):
            out["light"].pop(key); out["dark"].pop(key, None)
            out["notes"].append(f"no {key}: a pale {key[:-4]} of this hue is a cream / peach ({t}), which is on the never-list. For a soft fill use `surface`; for a highlight use the full colour.")
    for mode in ("light", "dark"):
        out[mode].update(STATUS[mode])
        if out[mode].get("primary") and klass(out[mode]["primary"]) == "green":
            out[mode]["success"] = out[mode]["primary"]
    if keep:   # the app's own colours are printed as they are; ours only fill the tokens it does not have
        live = keep_check.themes(keep)
        for mode in ("light", "dark"):
            own = own_theme(keep, mode)
            out[mode].update(own)
            if "primary" in own:
                pf, lab = on_fill(own["primary"])
                out[mode]["onPrimary"] = lab
                if pf != own["primary"].upper():       # a hair deeper, under a label only: the brand colour itself stays
                    out[mode]["primaryFill"] = pf
                    out["notes"].append(f"{mode}: under a label or an icon use primaryFill {pf} (the same hue, just deep enough for "
                                        f"white); {own['primary']} stays everywhere else. Text under 17 pt: `palette.py --on`.")
        for mode in ("light", "dark"):
            if mode not in live:
                out["notes"].append(f"the app has no {mode} theme: do not add one unless the person asks (these {mode} values are not used).")
        out["scheme"] += " · the app's own colours, kept"
    # contrast checks
    for mode in (sorted(keep_check.themes(keep)) if keep else ("light", "dark")):
        t = out[mode]
        for a, b, need, what in ((t["ink"], t["page"], 7, "ink on page"), (t["ink2"], t["page"], 4.5, "ink2 on page"),
                                 (t["ink3"], t["surface"], 4.5, "ink3 on surface"), (t["onPrimary"], t.get("primaryFill", t["primary"]), 3.0, "label on primary (>= 17 pt semibold = large text)")):
            c = contrast(a, b)
            if c < need:   # on an existing app a weak pair is a question for the person, never a silent new colour
                out["notes" if keep else "fail"].append(f"{mode}: {what} {c:.2f}:1 < {need}:1" + (" (their colours: tell the person and ask before changing it)" if keep else ""))
        if t.get("primary") and contrast(t["primary"], t["page"]) < 3:
            out["notes"].append(f"{mode}: primary {t['primary']} is under 3:1 against the page — never use it for text, icons or thin lines; fills with a label only.")
        if t.get("secondary") and contrast(t["secondary"], t["page"]) < 3:
            out["notes"].append(f"{mode}: secondary {t['secondary']} is under 3:1 against the page — fills, tags and art only; never text or icons.")
    art = ["page", "surface2", "ink"] + [k for k in ("primary", "primaryShade", "primaryTint", "secondary", "secondaryShade", "secondaryTint") if k in out["light"]]
    out["art"] = {"swatches": {k: out["light"][k] for k in art},
                  "rule": "Illustrations use only these swatches. One extra content-true colour is allowed when the subject needs it (leaf green, skin in a portrait, a product's own colour) and it stays inside the art."}
    return out

def check(fills, brand):
    rows, fams, fail = [], {}, []
    status = {v.upper() for m in STATUS.values() for v in m.values()}
    for f in fills:
        if f.upper() in status:
            rows.append((f.upper(), "status mark (not counted as a hue family)", *[round(x, 3) for x in oklch(f)])); continue
        k = klass(f); L, C, h = oklch(f)
        rows.append((f.upper(), k, round(L, 2), round(C, 3), round(h)))
        if k.startswith("never") and not brand:
            fail.append(f"{f} is {k[6:]} (never-list)")
        elif k != "neutral" and not k.startswith("never"):
            fams.setdefault(k, (f, h))
    names = list(fams)
    if len(names) > 2:
        fail.append(f"{len(names)} hue families ({', '.join(names)}): the limit is 2 (primary + secondary) plus small status marks")
    rel = None
    if len(names) == 2:
        ang = round(hdiff(fams[names[0]][1], fams[names[1]][1]))
        rel = "complementary" if 150 <= ang <= 210 else "near-complementary" if 120 <= ang < 150 else "contrasting" if 60 <= ang < 120 else "neighbour"
        if ang < 40:
            fail.append(f"{names[0]} and {names[1]} are {ang}° apart: mismatched neighbours")
        rel = f"{names[0]} + {names[1]}: {ang}° = {rel}"
    return rows, rel, fail

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--primary"); ap.add_argument("--secondary"); ap.add_argument("--pair", default="auto", choices=["auto", "none"])
    ap.add_argument("--neutral", default="pure", choices=["pure", "cool"]); ap.add_argument("--brand", action="store_true")
    ap.add_argument("--check"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--on", metavar="#HEX[,#HEX]", help="what goes on this fill: a badge, tag, price tag, Buy / Sell, icon button")
    a = ap.parse_args()
    if a.on:
        for f in [x.strip() for x in a.on.split(",") if x.strip()]:
            if not keep_check.HEX.match(f):
                ap.error(f"{f} is not a #RRGGBB colour")
            for what, small in (("icon, or text >= 17 pt semibold", False), ("smaller text (LIVE, a price tag)", True)):
                fill, lab = on_fill(f, small)
                print(f"on {f.upper()}  {what:34s} label {lab} on {fill}  {contrast(lab, fill):.2f}:1" + ("" if fill == f.upper() else "  (deepened, same hue)"))
        print("Light theme: never a near-black label on red, orange, green, teal, blue or violet. One pair per meaning: the same red "
              "with the same label on the badge, the price tag and the button.")
        sys.exit(0)
    if a.check:
        fills = [x.strip() for x in a.check.split(",") if x.strip()]
        _, keep = keep_check.find(os.getcwd())
        if keep_check.existing(keep):
            own = [f for f in fills if keep_check.HEX.match(f) and keep_check.in_brand(keep, f)]
            print(f"the app's own colours, kept: {', '.join(own) or 'none of these'}")
            fills = [f for f in fills if f not in own]
        rows, rel, fail = check(fills, a.brand)
        for r in rows:
            print(f"{r[0]}  {r[1]:38s} L {r[2]:.2f}  C {r[3]:.3f}  h {r[4]}°")
        if rel:
            print("pair:", rel)
        print("RESULT:", "FAIL — " + "; ".join(fail) if fail else "PASS")
        sys.exit(1 if fail else 0)
    if not a.primary:
        ap.error("--primary #HEX | none, --check, or --on")
    _, keep = keep_check.find(os.getcwd())
    keep = keep if keep_check.existing(keep) else None
    out = build(a.primary, a.secondary, a.pair, a.neutral, a.brand, keep)
    if a.json:
        print(json.dumps(out, indent=1)); sys.exit(1 if out["fail"] else 0)
    print(f"scheme: {out['scheme']}" + (f" · pair: {out['pair']['angle']}° {out['pair']['relation']} — {out['pair']['how']}" if out.get("pair") else ""))
    keys = ["page", "surface", "surface2", "hairline", "ink", "ink2", "ink3", "primary", "primaryFill", "onPrimary", "primaryTint", "primaryShade",
            "secondary", "onSecondary", "secondaryTint", "secondaryShade", "success", "warning", "error"]
    print(f"{'token':16s}{'light':10s}{'dark':10s}")
    for k in keys:
        if k in out["light"]:
            print(f"{k:16s}{out['light'][k]:10s}{out['dark'].get(k, ''):10s}")
    print("art swatches:", ", ".join(f"{k} {v}" for k, v in out["art"]["swatches"].items()))
    print("art rule:", out["art"]["rule"])
    for n in out["notes"]:
        print("note:", n)
    print("RESULT:", "FAIL — " + "; ".join(out["fail"]) if out["fail"] else "PASS")
    sys.exit(1 if out["fail"] else 0)
