#!/usr/bin/env python3
"""Sapientaste · layout probe: two "basic" layout checks measured on a SCREENSHOT (what is drawn, not the code).

  layout_probe.py <capture.png> [--root] [--pt-width 402] [--status-pt 56] [--json]

WHEN: every capture in sapientaste:check step 3 (rows 25 and 26). Use --root on a root / tab screen (Home, a tab).
CHECKS
  A · title top (first-try L11, T1, root screens only):
      the first ink below the status bar must start ≤ status + 24 pt (56 + 24 = 80 pt on a 874 pt iPhone).
      FAIL example: a native large title under an EMPTY 44 pt nav row → ink top 131 pt. PASS: title in the bar row
      (`.toolbarTitleDisplayMode(.inlineLarge)`) → 69 pt.
  B · leading circle in a pill bar (first-try L4, T1): every full-width bar (≥ 60 % of the screen wide, 36–60 pt tall —
      a taller shape is a card, not a pill bar — one fill colour, different from the page) is found; the circle / ring / thumb at its leading end is measured on
      its OUTERMOST DRAWN EDGE (a ring drawn outside a frame counts). Pass: padding top = bottom = leading ± 1 pt, and
      for a capsule bar: bar radius = circle radius + leading padding ± 1 pt (concentric).
      FAIL example: a ring drawn 4 pt outside a 44 pt thumb in a 60 pt bar → circle 54.7 pt, padding 2.7 / 2.7 / 6.7.
  C · content under a bar (first-try L13 + F6, T1): for every bar found in B whose bottom edge is within 110 pt of the
      screen bottom (pinned button, mini-cart bar, floating pill, a pill above the tab bar), the 1–4 pt strip just ABOVE its straight top edge must be page colour. Ink there (text, a card, another
      button) means content continues under the bar at rest. Run it on the default AND the largest-text capture.
      FAIL example: at the largest text size a basket bar sits on top of the inline "Add to basket" button, or on a
      row label ("Fruit & veg") → ink in 40–90 % of the strip. PASS: the content ends above the bar, or a page-colour
      fade band sits between them.
Prints one line per check and `RESULT: PASS` or `RESULT: FAIL`; `--json` prints the numbers as JSON instead.
Runs with the stdlib PNG reader when Pillow is missing (slower).
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _img  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__.split("\n")[1], formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("image")
ap.add_argument("--root", action="store_true", help="root / tab screen: run check A (title top)")
ap.add_argument("--pt-width", type=float, default=402.0, help="screen width in points (402 = iPhone 17 Pro)")
ap.add_argument("--status-pt", type=float, default=56.0, help="status-bar height in points (56 on Dynamic Island iPhones)")
ap.add_argument("--json", action="store_true")
a = ap.parse_args()

SCALE = 2  # analyse at 2 px per point → numbers are in 0.5 pt steps
W, H, px = _img.load_rgb(a.image, width=int(a.pt_width * SCALE))
pt = lambda v: round(v / SCALE, 1)  # noqa: E731


def dist(c1, c2):
    return abs(c1[0] - c2[0]) + abs(c1[1] - c2[1]) + abs(c1[2] - c2[2])


# page colour = the most common colour of the row just under the status bar
y0 = int(a.status_pt * SCALE) + 2
row = px[y0]
counts = {}
for c in row:
    k = (c[0] // 8, c[1] // 8, c[2] // 8)
    counts[k] = counts.get(k, 0) + 1
kk = max(counts, key=counts.get)
page = next(c for c in row if (c[0] // 8, c[1] // 8, c[2] // 8) == kk)
page_top = page  # check A reads the row under the status bar
# checks B and C: the page is the colour at the screen's side edges (1–4 pt in) between 30 % and 90 % of the height.
# On a sheet the row under the status bar is the dimmed backdrop, not the page, so it can't be used there.
counts = {}
for y in range(int(H * 0.3), int(H * 0.9), SCALE):
    for x in list(range(SCALE, 4 * SCALE)) + list(range(W - 4 * SCALE, W - SCALE)):
        c = px[y][x]
        k = (c[0] // 8, c[1] // 8, c[2] // 8)
        counts[k] = (counts.get(k, (0, c))[0] + 1, c)
if counts:
    page = max(counts.values(), key=lambda v: v[0])[1]

def sheet():
    """a sheet near the screen's edges covers the lower part of the page → its own colour, else None. Buttons on it sit on the
    sheet, not on the dimmed page around it."""
    s = px[int(H * 0.72)][14 * SCALE]
    if dist(s, page) < 12:
        return None
    for x in (14 * SCALE, W - 1 - 14 * SCALE):
        y = int(H * 0.72)
        if dist(px[y][x], s) > 6:
            return None
        up = down = y
        while up > 0 and dist(px[up - 1][x], s) <= 6:
            up -= 1
        while down < H - 1 and dist(px[down + 1][x], s) <= 6:
            down += 1
        if down - up < 150 * SCALE or H - down > 48 * SCALE:       # 48 = the sheet's round lower corner
            return None
    return s


page = sheet() or page
res = {"image": os.path.basename(a.image), "page": "#%02X%02X%02X" % tuple(page), "checks": []}
ok_all = True

# ---- A · title top -------------------------------------------------------------------------------------------------
if a.root:
    top = None
    for y in range(y0, min(H, int((a.status_pt + 160) * SCALE))):
        r = px[y]
        n = sum(1 for x in range(int(8 * SCALE), W // 2) if dist(r[x], page_top) > 120)
        if n >= 3:
            top = y
            break
    limit = a.status_pt + 24
    passed = top is not None and pt(top) <= limit
    ok_all &= passed
    res["checks"].append({"id": "L11", "check": "title top", "ink_top_pt": pt(top) if top else None,
                          "limit_pt": limit, "pass": passed})

# ---- B · pill bars with a leading circle ---------------------------------------------------------------------------
def long_run(r):
    """longest run of one colour (≠ page) in a row → (len, x0, x1, colour)"""
    best = (0, 0, 0, None)
    x = 0
    while x < W:
        c = r[x]
        if dist(c, page) < 40:
            x += 1
            continue
        s = x
        while x < W and dist(r[x], c) < 18:
            x += 1
        if x - s > best[0]:
            best = (x - s, s, x - 1, c)
    return best


flag = {}
for y in range(y0, H):
    n, x0_, x1_, c = long_run(px[y])
    if n >= 0.6 * W:
        flag[y] = c
bars, ys = [], sorted(flag)
i = 0
while i < len(ys):
    j = i
    while j + 1 < len(ys) and ys[j + 1] - ys[j] <= 90 * SCALE and dist(flag[ys[j + 1]], flag[ys[i]]) < 30:
        j += 1
    bars.append((ys[i], ys[j], flag[ys[i]]))
    i = j + 1

for (fy0, fy1, fill) in bars:
    # exact top / bottom along the bar's centre column
    cx = W // 2
    t = fy0
    while t > 0 and dist(px[t - 1][cx], fill) < 30:
        t -= 1
    b = fy1
    while b < H - 1 and dist(px[b + 1][cx], fill) < 30:
        b += 1
    h = b - t + 1
    if not (36 * SCALE <= h <= 120 * SCALE) or t <= y0:  # t ≤ y0: the dimmed backdrop above a sheet, not a bar
        continue
    mid = (t + b) // 2
    # a bar has a straight top edge; the crest of a wave or a hill behind the page does not
    e = int(1.5 * SCALE)
    cols = range(int(W * 0.2), int(W * 0.8), 4 * SCALE)
    if sum(1 for x in cols if dist(px[t + e][x], fill) < 30 <= dist(px[t - e][x], fill)) < 0.8 * len(cols):
        continue
    left = next((x for x in range(W) if dist(px[mid][x], page) > 40), None)
    if left is None:
        continue
    right = next((x for x in range(W - 1, left, -1) if dist(px[mid][x], page) > 40), left)
    # C · content under the bar: the strip 1–4 pt above the straight part of its top edge must be page colour
    sx0, sx1 = left + h // 2, right - h // 2
    # only bars that live at the bottom (pinned button, mini-cart bar, a pill above the tab bar): bottom edge within
    # 110 pt of the screen bottom. A card in the middle of the page is not a floating bar.
    if sx1 - sx0 > 40 * SCALE and t > y0 + 8 * SCALE and H - b <= 110 * SCALE:
        # skip the bar's own anti-aliased / resampled top edge: rows within 1.5 pt of the edge, and any pixel that is
        # just a blend of page and bar fill (2026-12-07: a plain pinned button read 13.8 % "ink" from its own edge)
        def blend(c):
            k = [(c[i] - page[i]) / (fill[i] - page[i]) for i in range(3) if abs(fill[i] - page[i]) > 24]
            return bool(k) and all(-0.05 <= v <= 1.05 for v in k) and max(k) - min(k) < 0.12
        rows = range(t - 4 * SCALE, t - int(1.5 * SCALE) + 1)
        strip = [px[y][x] for y in rows for x in range(sx0, sx1)]
        ink = lambda c: dist(c, page) > 60 and not blend(c)  # noqa: E731
        inked = sum(1 for c in strip if ink(c)) / max(1, len(strip))
        cols = [x for x in range(sx0, sx1) if any(ink(px[y][x]) for y in rows)]
        passed_c = inked <= 0.03
        ok_all &= passed_c
        res["checks"].append({"id": "L13", "check": "content under a bar", "bar_top_pt": pt(t), "bar_height_pt": pt(h),
                              "ink_in_strip_pct": round(100 * inked, 1),
                              "ink_x_pt": [pt(cols[0]), pt(cols[-1])] if cols else None, "pass": passed_c})
    # leading element: first pixel after the bar edge that differs from the fill, then flood-fill its connected shape
    seed = next((x for x in range(left + 2, min(W, left + h)) if dist(px[mid][x], fill) > 30), None)
    if seed is None:
        continue
    seen, stack = {(seed, mid)}, [(seed, mid)]
    bx0 = bx1 = seed
    by0 = by1 = mid
    while stack:
        x, y = stack.pop()
        bx0, bx1, by0, by1 = min(bx0, x), max(bx1, x), min(by0, y), max(by1, y)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q in seen or not (left <= q[0] < W and t <= q[1] <= b):
                    continue
                if dist(px[q[1]][q[0]], fill) > 30:
                    seen.add(q)
                    stack.append(q)
        if len(seen) > 40000:
            break
    cw, chh = bx1 - bx0 + 1, by1 - by0 + 1
    # a pill bar is short (≤ 60 pt): a taller full-width shape is a card (e.g. a 118 pt pet card with a 48 pt tile)
    if h > 60 * SCALE or abs(cw - chh) > 3 * SCALE or cw > h or cw < 24 * SCALE:  # not a round leading thumb / ring (text, glyph, icon row) → skip
        continue
    pad_t, pad_b, pad_l = by0 - t, b - by1, bx0 - left
    # the shape spans the bar's full height with no padding on top, bottom and leading edge: that is the pill's own
    # rounded cap (anti-aliased on a dark card), not a thumb inside it (false positive, dark next-task pill 2026-12-07)
    if pad_t <= SCALE and pad_b <= SCALE and pad_l <= SCALE:
        continue
    capsule_r = h / 2
    conc = capsule_r - (cw / 2 + pad_l)
    passed = abs(pad_t - pad_b) <= SCALE and abs(pad_t - pad_l) <= SCALE and abs(conc) <= SCALE
    ok_all &= passed
    res["checks"].append({"id": "L4", "check": "leading circle in pill bar", "bar_top_pt": pt(t), "bar_height_pt": pt(h),
                          "circle_pt": [pt(cw), pt(chh)], "padding_pt": {"top": pt(pad_t), "bottom": pt(pad_b),
                          "leading": pt(pad_l)}, "concentric_gap_pt": pt(conc), "pass": passed})

res["result"] = "PASS" if ok_all else "FAIL"
if a.json:
    print(json.dumps(res, indent=1))
else:
    for c in res["checks"]:
        if c["id"] == "L13":
            print(f"L13 bar at y {c['bar_top_pt']} ({c['bar_height_pt']} pt tall): ink in {c['ink_in_strip_pct']} % of the strip above its top edge"
                  + (f" (x {c['ink_x_pt'][0]}–{c['ink_x_pt'][1]} pt)" if c['ink_x_pt'] else "") + " → "
                  + ("PASS" if c["pass"] else "FAIL: content runs under the bar at rest — end the content above it (bottom inset = bar + 16 pt), "
                     "or at accessibility sizes move the bar out (cart bar → basket button in the nav row; pinned button → inline, F5)"))
        elif c["id"] == "L11":
            print(f"L11 title top: ink at {c['ink_top_pt']} pt (limit {c['limit_pt']}) → {'PASS' if c['pass'] else 'FAIL: put the title in the bar row (.toolbarTitleDisplayMode(.inlineLarge)) — no empty nav row above it'}")
        else:
            p = c["padding_pt"]
            print(f"L4 pill bar at y {c['bar_top_pt']} ({c['bar_height_pt']} pt tall): circle {c['circle_pt'][0]}×{c['circle_pt'][1]} pt, "
                  f"padding top {p['top']} / bottom {p['bottom']} / leading {p['leading']}, concentric gap {c['concentric_gap_pt']} → "
                  + ("PASS" if c["pass"] else "FAIL: draw the ring INSIDE the thumb frame (no negative padding); circle = bar height − 2 × pad"))
    if not res["checks"]:
        print("no root title checked (add --root on root screens) and no bar found")
    print("RESULT:", res["result"])
sys.exit(0 if ok_all else 1)
