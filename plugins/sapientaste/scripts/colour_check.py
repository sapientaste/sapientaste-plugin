#!/usr/bin/env python3
"""Sapientaste · colour_check.py — does this screenshot follow the colour system? Pass / fail with numbers.

  python3 colour_check.py <screenshot.png> [--primary "#HEX"] [--secondary "#HEX"] [--type TYPE] [--brand] [--photo]
                          [--content "#HEX"] [--mono-ok] [--profile PATH]
  TYPE: onboarding | paywall | success | home | detail | list | settings | form | empty   (default: home)
  --brand   the never-list colours are the person's own brand (skip check 2)
  --photo   the screen is mostly photos or video (skip checks 3 and 5)
  --mono-ok monochrome is a deliberate decision (skip check 7)
  --content "#HEX"  the ONE content-true art colour written in the profile (leaf green for a plant, skin in a portrait).
            Flat art in that hue is then counted as art, not as a UI fill (the total limit of 3 families still applies).

Checks (T1 = must pass):
  1 T1  Page is a pure neutral (white / grey / black). A warm tint (cream, ivory, beige) fails.
  1b T2 A tinted grey page: light ≤ chroma 0.005 leaning ± 40° toward the primary; dark ≤ chroma 0.009 (colour-system C1).
  2 T1  No never-list fill ≥ 1.5 % of the screen: purple / violet, indigo, pink, skin / beige / sand / peach,
        terracotta / rust / clay.
        Exception (2026-12-15): the soft fade of the --primary glow into white. A pixel is exempt only when it is an exact
        mix of the primary and white AND sits on a soft ramp; a flat peach card, a rust shade or a glow over grey still fails.
  3 T1  At most 2 hue families as UI fills (primary + secondary). At most 3 in total when art is counted.
  4 T2  Two families are ≥ 60° apart (complement 150–210° is best). Under 40° apart reads as a mismatch.
  5 T2  Coloured area fits the screen type: settings / list / form ≤ 6 %, home / detail / empty ≤ 20 %,
        onboarding / paywall / success ≤ 45 %.
  6 T1  With --primary / --secondary: every UI family on the screen is one of those two.
  7 T1  Colour floor: on home / detail / onboarding / paywall / success screens at least 1 % of the screen is coloured
        (any pixel with OKLCH chroma ≥ 0.05, art included). Under 1 % the app reads monochrome / unfinished.
        Skipped with --mono-ok, or when the project profile (.sapientaste/profile.md, found by walking up from the image,
        then from the current folder; or --profile PATH) contains the words "monochrome on purpose".
  3b    A blurred gradient field (soft steps, colour moving over ~16 pt, no hard edge) counts as ONE art family,
        whatever its hues; over 120° of hue it is a T2 warning (the gradients guide: 3–4 neighbour hues ≤ 120°).
        Its colours still meet the never-list (check 2) unless --brand.
  8 T1  A pale tint (primary / secondary tint) sits only on white. A flat tint fill touching a flat light-grey surface
        (#F5F5F5, #EBEBEB) reads as a dirty blue-grey and fails (colour-system C14). Thin anti-aliased edges and soft
        shadows are ignored.
  9 T1  An app that already exists keeps its page and theme (.sapientaste/keep.json, see keep_check.py). Its own colours are
        exempt from checks 1–6: they are the brand, not a mistake. A different page without the person's yes fails.
Exit code 1 when a T1 check fails.
Runs on any Python 3: Pillow is used when present, else a stdlib PNG reader (no numpy, no venv needed).
"""
import argparse, math, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _img  # Pillow when present, else a stdlib PNG reader: this check runs on any Python 3, no venv needed
import keep_check

M1 = ((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566),
      (0.0883024619, 0.2817188376, 0.6299787005))
M2 = ((0.2104542553, 0.7936177850, -0.0040720468), (1.9779984951, -2.4285922050, 0.4505937099),
      (0.0259040371, 0.7827717662, -0.8086757660))
FAMILIES = ((15, "pink"), (34, "red"), (70, "orange"), (110, "yellow"), (135, "lime"), (165, "green"), (200, "teal"),
            (235, "sky"), (272, "blue"), (285, "indigo"), (310, "violet"), (345, "purple"), (361, "pink"))
# list: 8 % because a shop's list carries the pinned primary mini-cart bar (≈ 5.8 % of a 402 × 874 screen by itself)
# plus its + buttons; settings and forms stay at 6 %.
BUDGET = {"settings": 0.06, "list": 0.08, "form": 0.06, "home": 0.20, "detail": 0.20, "empty": 0.20,
          "onboarding": 0.45, "paywall": 0.45, "success": 0.45}


def oklab(rgb255):
    c = [v / 255 for v in rgb255]
    c = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]
    lms = [math.copysign(abs(x) ** (1 / 3), x) for x in (sum(m * v for m, v in zip(row, c)) for row in M1)]
    return tuple(sum(m * v for m, v in zip(row, lms)) for row in M2)


def lch(rgb):
    L, a, b = oklab(rgb)
    return float(L), float(math.hypot(a, b)), float(math.degrees(math.atan2(b, a)) % 360)


def fam(h):
    for lim, n in FAMILIES:
        if h < lim:
            return n


def hexc(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


def hex2rgb(h):
    h = h.lstrip("#"); return tuple(float(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def median3(pxs):
    """per-channel median of a list of (r, g, b), the way numpy.median does it (mean of the two middles)."""
    out = []
    for k in range(3):
        v = sorted(p[k] for p in pxs); m = len(v) // 2
        out.append(float(v[m]) if len(v) % 2 else (v[m - 1] + v[m]) / 2)
    return out


def hdiff(a, b):
    d = abs(a - b) % 360; return min(d, 360 - d)


def never(L, C, h):
    if 0.004 <= C < 0.018 and 25 <= h <= 115 and L > 0.5:
        return "warm tint (cream / ivory)"
    if 0.018 <= C < 0.10 and 35 <= h <= 100 and 0.60 <= L <= 0.95:
        return "skin / beige / sand / peach"
    if 0.08 <= C <= 0.17 and 25 <= h <= 62 and 0.42 <= L <= 0.74:
        return "terracotta / rust / clay"
    if C >= 0.07 and 272 <= h < 285:
        return "indigo"
    if C >= 0.07 and 285 <= h < 345:
        return "purple / violet"
    if C >= 0.07 and (h >= 345 or h < 15) and L >= 0.55:
        return "pink"
    return None


FLOOR_TYPES = ("home", "detail", "onboarding", "paywall", "success")
ap = argparse.ArgumentParser(description="Does this screenshot follow the Sapientaste colour system? (see the top of this file)")
ap.add_argument("image"); ap.add_argument("--primary"); ap.add_argument("--secondary")
ap.add_argument("--type", default="home", choices=sorted(BUDGET)); ap.add_argument("--brand", action="store_true")
ap.add_argument("--photo", action="store_true")
ap.add_argument("--art-box", help="left,top,right,bottom of the hero picture in points: left out of checks 2-5 (a picture is content, like a photo)")
ap.add_argument("--content", help="the ONE content-true art colour from the profile (leaf green, skin in a portrait): exempt from checks 3 and 6")
ap.add_argument("--mono-ok", action="store_true", help="the app is monochrome on purpose: skip the colour floor (check 7)")
ap.add_argument("--profile", help="path to .sapientaste/profile.md (default: walk up from the image, then from the cwd)")
a = ap.parse_args()
W, Hh, rows_px = _img.load_rgb(a.image, width=201)
def _hide_art(rows, w):   # --art-box: paint the hero picture in the page colour, so only the interface is judged
    if not a.art_box:
        return rows
    k = w / 402.0; L, T, R, B = [float(v) * k for v in a.art_box.replace(" ", "").split(",")]
    inside = lambda x, y: L <= x < R and T <= y < B
    bg = Counter(tuple(p) for y, r in enumerate(rows) for x, p in enumerate(r) if not inside(x, y)).most_common(1)[0][0]
    return [[bg if inside(x, y) else p for x, p in enumerate(r)] for y, r in enumerate(rows)]
rows_px = _hide_art(rows_px, W)
rows_px = rows_px[int(0.055 * Hh):]
px = [[tuple(float(v) for v in p) for p in r] for r in rows_px]
Hp, Wp = len(px), W
flat_px = [p for r in px for p in r]; n = len(flat_px)
# dominant colours (5-bit bins)
key = [(int(p[0]) // 8) * 1024 + (int(p[1]) // 8) * 32 + int(p[2]) // 8 for p in flat_px]
cnt = Counter(key); members = {}
for k_, p in zip(key, flat_px):
    members.setdefault(k_, []).append(p)
doms = []
for k_, c_ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:14]:
    if c_ / n < 0.012:
        break
    rgb = median3(members[k_]); L, C, h = lch(rgb)
    doms.append({"hex": hexc(rgb), "share": c_ / n, "L": L, "C": C, "h": h})
page = doms[0]
# hue clusters (flat = UI fill, textured = art / photo)
flat = []
for y in range(Hp):
    for x in range(Wp):
        if y < Hp - 1 and x < Wp - 1:
            p, q1, q2 = px[y][x], px[y][x + 1], px[y + 1][x]
            flat.append(max(abs(q1[k] - p[k]) for k in range(3)) < 6 and max(abs(q2[k] - p[k]) for k in range(3)) < 6)
        else:
            flat.append(False)
_lab = {}
for p in set(flat_px):
    L_, A_, B_ = oklab(p); _lab[p] = (math.hypot(A_, B_), math.degrees(math.atan2(B_, A_)) % 360)
NAMES = [fam(h) for h in range(360)]
chrom = [_lab[p][0] >= 0.05 for p in flat_px]
names = [NAMES[int(_lab[p][1]) % 360] for p in flat_px]
clusters = []
for f in dict.fromkeys(n_ for _, n_ in FAMILIES):
    idx = [i for i in range(n) if chrom[i] and names[i] == f]
    share = len(idx) / n
    if share < 0.012:
        continue
    rgb = median3([flat_px[i] for i in idx]); L, C, h = lch(rgb)
    clusters.append({"family": f, "hex": hexc(rgb), "share": float(share), "ui": sum(flat[i] for i in idx) / len(idx) >= 0.5,
                     "L": L, "C": C, "h": h})
clusters.sort(key=lambda c: -c["share"])
# gradient field (2026-12-11): a blurred multi-hue gradient is smooth, so each hue band passes the "flat" test and
# used to count as its own UI fill ("3 hue families"). A pixel is "smoothly varying" when, walking K px (≈ 47 pt) right or down,
# every single step is soft (< 6) but the colour has moved (> 8 in total): a gradient, not a flat fill and not a hard
# edge. Clusters made mostly (≥ 50 %) of such pixels merge into ONE "gradient" family, counted as art.
K = 24   # ≈ 47 pt at the 201 px sample width
def _smooth(i):
    y, x = divmod(i, Wp)
    for dy, dx in ((0, 1), (1, 0)):
        if y + K * dy >= Hp or x + K * dx >= Wp:
            continue
        p0, ok = px[y][x], True
        for s in range(1, K + 1):
            a_, b_ = px[y + (s - 1) * dy][x + (s - 1) * dx], px[y + s * dy][x + s * dx]
            if max(abs(a_[k] - b_[k]) for k in range(3)) >= 6:
                ok = False; break
        if ok and max(abs(px[y + K * dy][x + K * dx][k] - p0[k]) for k in range(3)) > 8:
            return True
    return False
gfield = None
if not a.photo:
    gcl, gidx, keep = [], [], []
    for c in clusters:
        idx = [i for i in range(n) if chrom[i] and names[i] == c["family"]]
        sm = [i for i in idx if _smooth(i)]
        if len(sm) >= 0.5 * len(idx):
            gcl.append(c); smset = set(sm); gidx += sm
            rest = [i for i in idx if i not in smset and flat[i]]   # a flat button in the same hue stays a UI fill
            if len(rest) / n >= 0.012:
                rgb_ = median3([flat_px[i] for i in rest]); L_, C_, h_ = lch(rgb_)
                keep.append({"family": c["family"], "hex": hexc(rgb_), "share": len(rest) / n, "ui": True, "L": L_, "C": C_, "h": h_})
    if gcl:
        hs = sorted(_lab[flat_px[i]][1] for i in gidx)
        gaps = [(hs[(j + 1) % len(hs)] - hs[j]) % 360 for j in range(len(hs))]   # circular span = 360 − largest gap
        span = 360 - max(gaps) if len(hs) > 1 else 0.0
        rgb = median3([flat_px[i] for i in gidx]); L, C, h = lch(rgb)
        gfield = {"family": "gradient", "hex": hexc(rgb), "share": float(sum(c["share"] for c in gcl)), "ui": False,
                  "L": L, "C": C, "h": h, "span": span, "parts": [c["family"] for c in gcl], "cl": gcl}
        clusters = [c for c in clusters if c not in gcl] + keep
        clusters.sort(key=lambda c: -c["share"])
fails, warns, rows = [], [], []
_, KEEP = keep_check.find(a.image, os.path.dirname(os.path.dirname(os.path.abspath(a.profile))) if a.profile else None, os.getcwd())
KEEP = KEEP if keep_check.existing(KEEP) else None
if _img.blank(a.image):
    print("FAIL blank: " + _img.BLANK + "\nRESULT: FAIL"); sys.exit(1)
own_page = bool(KEEP) and keep_check.own_page(KEEP, page["hex"])
def own(c):
    """one of the app's own colours (same colour, or a tint / shade of its hue)"""
    return bool(KEEP) and (keep_check.in_brand(KEEP, c["hex"]) or (c["C"] >= 0.03 and keep_check.brand_hue(KEEP, c["h"]))
                           or (c["h"] < 45 and keep_check.brand_hue(KEEP, c["h"], 12)))      # its own red, very thin on white (a price zone); cream lies at 60-100
# 1 page
pn = never(page["L"], page["C"], page["h"])
warm = page["C"] >= 0.004 and 25 <= page["h"] <= 115 and page["L"] > 0.5
rows.append(f"page {page['hex']} ({page['share'] * 100:.0f} % of the screen, chroma {page['C']:.3f})")
if (warm or pn) and not a.brand and not own_page and page["C"] < 0.045:
    fails.append(f"1 T1 page {page['hex']} is a warm tint (cream / beige). Use #FFFFFF or a pure grey (R = G = B).")
# 1b tinted-grey cases (colour-system C1): light lean ≤ 0.005 toward a non-warm primary; dark lean ≤ 0.009
if not a.brand and not own_page and 0.004 <= page["C"] < 0.045 and not warm and not pn:
    if page["L"] > 0.5:
        pr = [lch(hex2rgb(a.primary))[2]] if a.primary and a.primary.lower() != "none" else []
        if page["C"] > 0.005:
            warns.append(f"1b T2 light page {page['hex']} chroma {page['C']:.3f} > 0.005: too tinted for a grey (C1 tinted greys)")
        elif pr and hdiff(page["h"], pr[0]) > 40:
            warns.append(f"1b T2 light page {page['hex']} leans to {page['h']:.0f}°, {hdiff(page['h'], pr[0]):.0f}° from the primary; a tint must lean toward the primary (± 40°)")
    elif page["C"] > 0.009:
        warns.append(f"1b T2 dark page {page['hex']} chroma {page['C']:.3f} > 0.009: that is a coloured page (C8), not a tinted grey")
# 9 an existing app keeps its page (T1)
if KEEP:
    _pp = None if own_page else keep_check.page_problem(KEEP, page["hex"])
    if _pp:
        fails.append("9 T1 " + _pp)
    else:
        rows.append(f"page {page['hex']} is the app's own (Keep list)")
# 2 never-list
_prim = hex2rgb(a.primary) if a.primary and a.primary.lower() != "none" else None
def _fade(i):
    """pixel i is the primary fading softly into white: on the primary → white line, and on a ramp (no flat fill, no hard edge)"""
    p = flat_px[i]; d = [255.0 - v for v in _prim]; dd = sum(v * v for v in d)
    t_ = sum((255.0 - p[k]) * d[k] for k in range(3)) / dd if dd else 0
    if not 0 <= t_ <= 1.02 or max(abs(255.0 - t_ * d[k] - p[k]) for k in range(3)) > 7:
        return False
    y, x = divmod(i, Wp)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        prev = p
        for s in range(1, 13):
            yy, xx = y + s * dy, x + s * dx
            if not (0 <= yy < Hp and 0 <= xx < Wp):
                break
            q = px[yy][xx]
            if max(abs(q[k] - prev[k]) for k in range(3)) >= 24:
                break
            prev = q
            if s >= 3 and max(abs(q[k] - p[k]) for k in range(3)) > 12:
                return True
    return False
def _is_glow(d):
    """≥ 75 % of this colour's pixels are the primary's own glow"""
    if not _prim:
        return False
    if "family" in d:
        ids = [i for i in range(n) if chrom[i] and names[i] == d["family"]]
    else:
        near = hex2rgb(d["hex"]); ids = [i for i in range(n) if max(abs(flat_px[i][k] - near[k]) for k in range(3)) <= 5]
    ids = ids[::max(1, len(ids) // 1500)]
    solid = sum(1 for i in ids if max(abs(flat_px[i][k] - _prim[k]) for k in range(3)) <= 12)   # the primary itself (a button)
    rest = len(ids) - solid
    return rest > 0 and sum(1 for i in ids if _fade(i)) >= 0.75 * rest
if not a.brand:
    seen = set()
    for d in doms[1:8] + clusters + (gfield["cl"] if gfield else []):
        nv = never(d["L"], d["C"], d["h"])
        if nv and own(d):
            continue
        if nv and d["share"] >= 0.015 and nv not in seen and _is_glow(d):
            rows.append(f"glow {d['hex']} on {d['share'] * 100:.1f} % = the primary fading into white: allowed")
            continue
        if nv and d["share"] >= 0.015 and nv not in seen:
            seen.add(nv); fails.append(f"2 T1 never-list colour {d['hex']} = {nv} on {d['share'] * 100:.1f} % of the screen")
# 3 families
if not a.content:  # the profile's content-true colour (2026-12-07): "Content colour: #HEX" or "content-true … #HEX"
    import re as _re
    _pp, _pr = (a.profile, open(a.profile, encoding="utf-8").read()) if a.profile else _img.find_profile(a.image, os.getcwd())
    _m = _re.search(r"content[- ](?:true|colou?r)[^#\n]{0,40}(#[0-9A-Fa-f]{6})", _pr or "", _re.I)
    if _m:
        a.content = _m.group(1)
content_h = lch(hex2rgb(a.content))[2] if a.content else None
for c in clusters:   # flat art drawn in the declared content-true colour is art, not a UI fill
    if content_h is not None and hdiff(c["h"], content_h) <= 28:
        c["ui"] = False; c["content"] = True
kept = [c for c in clusters if own(c)]   # the app's own colours are listed, never counted against it
for c in kept:
    rows.append(f"{c['family']:7s} {c['hex']} {c['share'] * 100:5.1f} %  the app's own colour (Keep list)")
clusters = [c for c in clusters if c not in kept]
ui = [c for c in clusters if c["ui"]]; art = [c for c in clusters if not c["ui"]]
for c in clusters:
    rows.append(f"{c['family']:7s} {c['hex']} {c['share'] * 100:5.1f} %  {'UI fill' if c['ui'] else 'art / photo'}")
if gfield:
    rows.append(f"gradient {gfield['hex']} {gfield['share'] * 100:5.1f} %  one blurred gradient field ({' → '.join(gfield['parts'])}, "
                f"spans {gfield['span']:.0f}°) = 1 family, art")
    if gfield["span"] > 120:
        warns.append(f"3 T2 the gradient field spans {gfield['span']:.0f}°; the gradients guide keeps a hero mesh to 3–4 "
                     "neighbour hues within 120°. Fine when the person asked for these colours (pass --brand); else narrow it.")
if not a.photo:
    if len(ui) > 2:
        fails.append(f"3 T1 {len(ui)} hue families as UI fills ({', '.join(c['family'] for c in ui)}); the limit is 2 (primary + secondary)")
    allc = clusters + ([gfield] if gfield else [])
    if len(allc) > 3:
        fails.append(f"3 T1 {len(allc)} hue families on the screen with art ({', '.join(c['family'] for c in allc)}); the limit is 3")
# 4 relation
two = (ui + art)[:2] if len(ui) < 2 else ui[:2]
if len(clusters) >= 2 and not a.photo:
    x, y = two[0], two[1]; ang = hdiff(x["h"], y["h"])
    rel = "complementary" if 150 <= ang <= 210 else "near-complementary" if 120 <= ang < 150 else "contrasting" if 60 <= ang < 120 else "neighbour"
    rows.append(f"pair {x['family']} + {y['family']}: {ang:.0f}° apart = {rel}")
    if ang < 40:
        fails.append(f"4 T1 {x['family']} {x['hex']} and {y['family']} {y['hex']} are {ang:.0f}° apart: mismatched neighbours. Use one hue with tints, or a pair ≥ 60° apart.")
    elif ang < 60:
        warns.append(f"4 T2 the two families are only {ang:.0f}° apart; a pair should be ≥ 60° (complement 150–210° is best)")
# 5 area
area = float(sum(c["share"] for c in clusters)) if not page["C"] >= 0.045 else float(sum(c["share"] for c in clusters if hdiff(c["h"], page["h"]) > 22))
if gfield and not page["C"] >= 0.045:
    area += gfield["share"]
rows.append(f"coloured area {area * 100:.1f} % (budget for {a.type}: {BUDGET[a.type] * 100:.0f} %)")
if not a.photo and not KEEP and area > BUDGET[a.type]:
    warns.append(f"5 T2 coloured area {area * 100:.0f} % is over the {BUDGET[a.type] * 100:.0f} % budget for a {a.type} screen")
# 7 floor: a monochrome app reads as a template — fail unless the profile says it is on purpose
raw = sum(1 for i in range(n) if chrom[i] and not (page["C"] >= 0.045 and hdiff(_lab[flat_px[i]][1], page["h"]) <= 22)) / n
prof_path, prof = (a.profile, open(a.profile, encoding="utf-8").read()) if a.profile else _img.find_profile(a.image, os.getcwd())
mono = bool(a.art_box) or a.mono_ok or "monochrome on purpose" in prof.lower()
if a.type in FLOOR_TYPES:
    rows.append(f"colour floor: {raw * 100:.2f} % of the screen is coloured (floor for {a.type}: 1 %)"
                + (f"; monochrome on purpose ({'--mono-ok' if a.mono_ok else prof_path})" if mono else ""))
    if raw < 0.01 and not mono:
        fails.append(f"7 T1 only {raw * 100:.2f} % of this {a.type} screen is coloured (floor 1 %): it reads monochrome / "
                     "unfinished. Put the primary on the main action or the art (colour skill), or, if monochrome is a real "
                     "decision, write \"monochrome on purpose\" in .sapientaste/profile.md (or pass --mono-ok).")
# 8 tint on grey (C14): pale tint (≥ 3 px thick at 400 px wide) with a flat light grey 3–5 px away
TW, TH, trows = _img.load_rgb(a.image, width=400); trows = _hide_art(trows, TW)
tp = [[tuple(float(v) for v in q) for q in r] for r in trows]
_lc = {}
def _tl(q):
    if q not in _lc:
        L_, A_, B_ = oklab(q); _lc[q] = (L_, math.hypot(A_, B_))
    return _lc[q]
th_, tw_ = len(tp), TW
tint = [[False] * tw_ for _ in range(th_)]; grey = [[False] * tw_ for _ in range(th_)]
for y in range(th_):
    for x in range(tw_):
        L_, C_ = _tl(tp[y][x])
        tint[y][x] = L_ >= 0.88 and 0.012 <= C_ < 0.06
        if C_ < 0.004 and 0.90 <= L_ <= 0.985 and 0 < y < th_ - 1 and 0 < x < tw_ - 1:
            q = tp[y][x]
            grey[y][x] = all(max(abs(q[k] - n_[k]) for k in range(3)) < 1.5
                             for n_ in (tp[y - 1][x], tp[y + 1][x], tp[y][x - 1], tp[y][x + 1]))
edge_n, ex, ey, tcol = 0, [], [], []
for y in range(5, th_ - 5):
    for x in range(5, tw_ - 5):
        if not (tint[y][x] and tint[y - 1][x] and tint[y + 1][x] and tint[y][x - 1] and tint[y][x + 1]):
            continue
        if any(grey[y][x + d] or grey[y][x - d] or grey[y + d][x] or grey[y - d][x] for d in (3, 4, 5)):
            edge_n += 1; ex.append(x); ey.append(y); tcol.append(tp[y][x])
if edge_n >= 40:
    gx = [tp[y][x] for y in range(th_) for x in range(tw_) if grey[y][x]]
    fails.append(f"8 T1 tint {hexc(median3(tcol))} sits on grey {hexc(median3(gx))} along {edge_n} px of edge (around x "
                 f"{int(sorted(ex)[len(ex) // 2] / tw_ * 100)} %, y {int(sorted(ey)[len(ey) // 2] / th_ * 100)} %). Tints go on "
                 "white only: make that surface white, or mark it with a 2 pt primary ring / primary fill instead of a tint "
                 "(colour-system C14).")
# 6 tokens
allowed = [lch(hex2rgb(x))[2] for x in (a.primary, a.secondary) if x and x.lower() != "none"]
if allowed:
    for c in ui:
        if min(hdiff(c["h"], h) for h in allowed) > 28:
            fails.append(f"6 T1 UI fill {c['hex']} ({c['family']}) is not the primary or the secondary")
print("\n".join(rows))
for w in warns:
    print("WARN", w)
for f in fails:
    print("FAIL", f)
print("RESULT:", "FAIL" if fails else "PASS" + (" with warnings" if warns else ""))
sys.exit(1 if fails else 0)
