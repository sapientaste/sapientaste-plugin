#!/usr/bin/env python3
"""Sapientaste · check one visual on a screenshot: is it faded, clumsy, off-centre, haloed — or an icon in a visual slot?

  python3 visual_check.py <screenshot.png> x0 y0 x1 y1 [--kind hero|mascot|empty|card|row|3d|photo] [--cutout]
                          [--pt-width 402] [--style line] [--profile PATH] [--ignore x0,y0,x1,y1 ...]
  x0 y0 x1 y1   the slot box in IMAGE pixels: the area the visual is meant to fill
  --ignore      a box in IMAGE pixels to leave out of the art (an overlaid + button, a stepper, a badge). Repeatable.
  --style       the visual style; default: the "Visual style" line of .sapientaste/profile.md, found by walking up from
                the image, then from the current folder (or --profile PATH)
  --pt-width    the screen width in points (402 = iPhone 17 Pro; 393 = iPhone 16)

Prints numbers and PASS / FIX lines (JSON):
- fill: how much of the slot the art covers (a hero / empty-state visual under ~35 % of its slot reads as "an icon in a
  big space"); also flags art smaller than 64 pt in a hero / empty slot = an icon where a visual belongs.
- centring: art centre vs slot centre, in pt (> 8 pt off without a reason = FIX).
- colour strength: the art's strong saturation (75th percentile). Top apps' hero art sits ≈ 0.45–0.55 (library median);
  under 0.25 reads faded. SKIPPED for line / mono / ink styles: there one ink colour is the point, not a fault.
- halo: a light fringe around cut-out art (> 4 % of the edge ring = FIX: re-cut with matting or decontaminate).
- shadow under the art: soft contact shadow (blur ≥ 6 pt, ≤ 20 %) or none; hard or dark (> 25 %) = clumsy.
  Measured against the page under the art: on a dark page (luminance < 60 of 255, e.g. black dark mode) a shadow
  cannot read, so the test is skipped instead of calling the black page a shadow.
- breathing room: gap from the art to the slot edges (≥ 12 pt).
Runs on any Python 3: Pillow is used when present, else a stdlib PNG reader (no numpy, no venv needed).
"""
import argparse, json, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _img

LINE_STYLES = ("line", "mono", "ink", "outline", "stroke", "sketch", "hand-drawn", "monoline", "lineart")


def box(s):
    v = [int(float(x)) for x in re.split(r"[,\s]+", s.strip()) if x]
    if len(v) != 4:
        raise argparse.ArgumentTypeError("a box is x0,y0,x1,y1 in image pixels")
    return v


ap = argparse.ArgumentParser(description="Check one visual (hero, mascot, empty-state art, tile art) on a screenshot.",
                             usage="%(prog)s screenshot.png x0 y0 x1 y1 [--kind KIND] [--cutout] [--pt-width 402] "
                                   "[--style STYLE] [--profile PATH] [--ignore x0,y0,x1,y1 ...]")
ap.add_argument("image"); ap.add_argument("x0", type=int); ap.add_argument("y0", type=int)
ap.add_argument("x1", type=int); ap.add_argument("y1", type=int)
ap.add_argument("--kind", default="hero", choices=["hero", "mascot", "empty", "card", "row", "3d", "photo"])
ap.add_argument("--cutout", action="store_true", help="the art is a cut-out: test for a light halo")
ap.add_argument("--pt-width", type=float, default=402.0)
ap.add_argument("--style", help="visual style (line, mono, ink, flat, clay, …); default from the profile")
ap.add_argument("--profile", help="path to .sapientaste/profile.md")
ap.add_argument("--ignore", type=box, action="append", default=[], metavar="x0,y0,x1,y1",
                help="leave this box (image px) out of the art, e.g. an overlaid + button. Repeatable.")
a = ap.parse_args()
x0, y0, x1, y1 = a.x0, a.y0, a.x1, a.y1
if x1 <= x0 or y1 <= y0:
    ap.error("the slot must have x1 > x0 and y1 > y0")

# style: --style, else the profile's "Visual style" line
style, style_src = (a.style or "").lower(), "--style" if a.style else None
if not style:
    pp, prof = (a.profile, open(a.profile, encoding="utf-8").read()) if a.profile else _img.find_profile(a.image, os.getcwd())
    # the "## Visual style" section as save_style.py writes it ("- **Style:** line (…)"), or by hand
    # ("- Style: line", "- Name: line"), or one line "Visual style: line"
    sec = re.search(r"^#+\s*visual style[^\n]*\n((?:(?!^#).*\n?)*)", prof, re.I | re.M)
    m = (sec and re.search(r"^\s*[-*]\s*\**(?:style|name)\**\s*:\s*\**\s*([A-Za-z][^\n·—]*)", sec.group(1), re.I | re.M)
         or re.search(r"visual style\**\s*[:=]\s*\**([A-Za-z][\w\- ]*)", prof, re.I))
    if m:
        style, style_src = m.group(1).strip().lower(), pp
line_style = any(re.search(rf"\b{w}\b", style) for w in LINE_STYLES)

W, H, rows = _img.load_rgb(a.image)
s = W / a.pt_width
x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
sw, sh = x1 - x0, y1 - y0
slot = [r[x0:x1] for r in rows[y0:y1]]
ign = [(max(0, i0 - x0), max(0, j0 - y0), min(sw, i1 - x0), min(sh, j1 - y0)) for i0, j0, i1, j1 in a.ignore]
ignored = [[False] * sw for _ in range(sh)]
for i0, j0, i1, j1 in ign:
    for j in range(max(0, j0), max(0, j1)):
        ignored[j][max(0, i0):max(0, i1)] = [True] * max(0, max(0, i1) - max(0, i0))
# background = the slot's most common colour (its page or card), ignored boxes left out
cnt = Counter((p[0] // 4, p[1] // 4, p[2] // 4) for j, r in enumerate(slot) for i, p in enumerate(r) if not ignored[j][i])
order = cnt.most_common(2)
bg = tuple(v * 4 + 2 for v in order[0][0])
card = tuple(v * 4 + 2 for v in order[1][0]) if len(order) > 1 and order[1][1] > 0.15 * sum(cnt.values()) else None
art = [[False] * sw for _ in range(sh)]
for j, r in enumerate(slot):
    aj, ij = art[j], ignored[j]
    for i, p in enumerate(r):
        if ij[i]:
            continue
        if abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > 30 and \
                (card is None or abs(p[0] - card[0]) + abs(p[1] - card[1]) + abs(p[2] - card[2]) > 30):
            aj[i] = True
xs, ys, sats = [], [], []
for j in range(sh):
    for i in range(sw):
        if art[j][i]:
            xs.append(i); ys.append(j)
            p = slot[j][i]; mx, mn = max(p), min(p); sats.append((mx - mn) / mx if mx > 0 else 0.0)
res = {"slot_pt": [round(x0 / s, 1), round(y0 / s, 1), round(sw / s, 1), round(sh / s, 1)], "kind": a.kind,
       "style": style or None}
if a.ignore:
    res["ignored_px"] = a.ignore
fixes, notes = [], []
if len(xs) < 50:
    res["art"] = None; fixes.append("FIX: the slot is empty — a visual belongs here (build one in code or generate + trace)")
else:
    ax0, ax1, ay0, ay1 = min(xs), max(xs), min(ys), max(ys)
    aw, ah = (ax1 - ax0) / s, (ay1 - ay0) / s
    fill = (ax1 - ax0) * (ay1 - ay0) / (sw * sh) * 100
    off = ((ax0 + ax1) / 2 - sw / 2) / s, ((ay0 + ay1) / 2 - sh / 2) / s
    sats.sort(); k = (len(sats) - 1) * 0.75; f = int(k)
    chroma = sats[f] + (sats[min(f + 1, len(sats) - 1)] - sats[f]) * (k - f)   # the art's strong colours
    res.update(art_pt=[round(aw, 1), round(ah, 1)], fill_pct=round(fill, 1),
               centre_offset_pt=[round(off[0], 1), round(off[1], 1)], chroma=round(chroma, 2),
               gaps_pt={"left": round(ax0 / s, 1), "right": round((sw - ax1) / s, 1),
                        "top": round(ay0 / s, 1), "bottom": round((sh - ay1) / s, 1)})
    if a.kind in ("hero", "empty", "mascot", "3d", "photo") and (max(aw, ah) < 64 or fill < 35):
        fixes.append(f"FIX: art is {round(max(aw, ah))} pt / {round(fill)} % of its slot — reads as an icon in a visual slot; "
                     "top apps fill ≈ 15 % of the screen (hero ≈ 300–360 pt wide)")
    if abs(off[0]) > 8:
        fixes.append(f"FIX: art is {round(off[0])} pt off-centre horizontally"
                     + ("" if a.ignore else " (if an overlaid control — a + button, a badge — is counted, pass --ignore x0,y0,x1,y1)"))
    if line_style:
        notes.append(f"colour-strength test skipped: style '{style}' is line / mono / ink art (from {style_src})")
    elif chroma < 0.25 and a.kind not in ("photo", "row"):          # real product photos keep their own colours
        fixes.append(f"FIX: colour strength {round(chroma, 2)} reads faded (top apps ≈ 0.45–0.55); snap to the app's palette, "
                     "trace with true median colours" + ("" if style else
                     " — if the style is line / mono art on purpose, set it in the profile's Visual style or pass --style line"))
    # shading depth (2026-12-07): tone steps inside the art's main hue + light-to-shadow spread, and white-highlight share
    import colorsys
    buckets = {}
    for j in range(sh):
        for i in range(sw):
            if art[j][i]:
                pr, pg, pb = slot[j][i][:3]
                hh, ss, vv = colorsys.rgb_to_hsv(pr / 255, pg / 255, pb / 255)
                if ss >= 0.15 and vv >= 0.15:
                    buckets.setdefault(int(hh * 12) % 12, []).append(0.2126 * pr + 0.7152 * pg + 0.0722 * pb)
    if buckets:
        main = max(buckets.values(), key=len); main.sort()
        bins = {}
        for v in main:
            bins[int(v // 16)] = bins.get(int(v // 16), 0) + 1
        tones = sum(1 for c in bins.values() if c >= 0.04 * len(main))
        spread = main[int(len(main) * 0.9)] - main[int(len(main) * 0.1)]
        whites = sum(1 for j in range(sh) for i in range(sw) if art[j][i] and min(slot[j][i][:3]) > 235)
        white_pct = whites / max(1, len(xs)) * 100
        res["shading"] = {"tones": tones, "spread": round(spread), "white_pct": round(white_pct, 1)}
        if a.kind == "mascot":
            if tones <= 1:
                notes.append("shading: flat (1 tone in the main colour). Depth, if wanted = 2 cel-shadow tones + a ground shadow (house rule)")
            if white_pct > 3:
                notes.append(f"shading: {round(white_pct, 1)} % of the art is near-white — if that is gloss, glint, rim or bounce light, remove it "
                             "(house rule 2026-12-07: no white highlights on flat mascots; eyes are fine)")
    if min(res["gaps_pt"]["left"], res["gaps_pt"]["right"]) < 12 and a.kind not in ("photo", "row"):
        fixes.append("FIX: art crowds the slot edge (< 12 pt) — give it breathing room or let it bleed deliberately")
    lum = [[0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2] for p in r] for r in slot]
    bgl = 0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2]
    # halo: light ring just outside the art (5 × 5 dilation, done as two 1-D passes)
    hz = [[any(r[max(0, i - 2):i + 3]) for i in range(sw)] for r in art]
    ring_n = halo_n = 0
    for j in range(sh):
        col = hz[max(0, j - 2):j + 3]
        for i in range(sw):
            if not art[j][i] and not ignored[j][i] and any(c[i] for c in col):
                ring_n += 1; halo_n += lum[j][i] > bgl + 12
    halo = halo_n / max(ring_n, 1) * 100
    res["halo_pct"] = round(halo, 1)
    if halo > 4 and (a.cutout or a.kind in ("row", "photo", "3d")):   # only cut-outs have halos
        fixes.append(f"FIX: {round(halo, 1)} % light halo around the art — re-cut with matting / decontaminate edges")
    # shadow under the art: darkening ramp below its lowest point, at its centre column, against the page under the art
    cx = (ax0 + ax1) // 2
    below = [lum[j][cx] for j in range(ay1 + 1, min(sh, ay1 + int(40 * s))) if not ignored[j][cx]]
    if below:
        page_l = bgl
        if card is not None and abs(below[-1] - (0.2126 * card[0] + 0.7152 * card[1] + 0.0722 * card[2])) < abs(below[-1] - bgl):
            page_l = 0.2126 * card[0] + 0.7152 * card[1] + 0.0722 * card[2]   # the art sits on the card, not the page
        if page_l < 60:
            res["shadow_below"] = {"skipped": f"page under the art is dark (luminance {round(page_l)} of 255): a shadow can't read here"}
        else:
            d = [page_l - v for v in below]; ext = 0
            while ext < len(d) and d[ext] > 1.5:
                ext += 1
            dark = max(d[:ext]) if ext else 0.0
            pct = dark / page_l * 100
            res["shadow_below"] = {"extent_pt": round(ext / s, 1), "darkening_pct": round(pct, 1)}
            if pct > 25:
                fixes.append("FIX: shadow under the art is too dark (> 25 %) — use a soft contact shadow (blur ≥ 6 pt, ≤ 20 %) or none")
            elif ext and ext / s < 3 and pct > 8:
                fixes.append("FIX: hard-edged shadow under the art — blur it (≥ 6 pt) or remove it")
res["verdict"] = "PASS" if not fixes else "FIX"
res["fixes"] = fixes
if notes:
    res["notes"] = notes
print(json.dumps(res, ensure_ascii=False, indent=1))
