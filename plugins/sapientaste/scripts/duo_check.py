#!/usr/bin/env python3
"""duo_check.py — three iPhone Duo mistakes you can see in a picture.

  python3 duo_check.py [--closed closed.png] [--open open.png] [--half half.png] [--scrolls]

Pictures: `xcrun simctl io <Duo> screenshot --display=1 closed.png` (outer screen) and `--display=3` (inner screen).
  1 · strip: iOS keeps 84 pt on one side for the bars. A row of tab icons at the bottom while that strip is empty = FAIL.
  2 · wide:  a button, field or picker wider than one part (420 pt) = FAIL (a stretched phone layout).
  3 · fold:  half open, text or a control on the middle 40 pt = FAIL. --scrolls: one scrolling list crosses it on purpose.
The pictures stay on this computer. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _img  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for n in ("closed", "open", "half"):
    ap.add_argument("--" + n)
ap.add_argument("--scrolls", action="store_true")
a = ap.parse_args()
if not (a.closed or a.open or a.half):
    ap.error("give at least one picture")
fails, seen = [], []


def dist(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])


def load(path, name, want):
    """1 pixel = 1 point"""
    w, h, _ = _img.load_rgb(path, width=100)
    wide = w > h
    pts = {"closed": 678 if wide else 466, "inner": 951 if wide else 669}[want]
    W, H, px = _img.load_rgb(path, width=pts)
    full = {(466, 678), (678, 466)} if want == "closed" else {(951, 669), (669, 951)}
    if not any(abs(W - x) <= 1 and abs(H - y) <= 2 for x, y in full):
        sys.exit(f"duo_check: {name} is not a full {'outer' if want == 'closed' else 'inner'} iPhone Duo screen ({W} × {H} pt). "
                 "Take it with simctl, not cropped.")
    return W, H, px


def clusters(marks, gap):
    out = []
    for x in marks:
        if out and x - out[-1][1] <= gap:
            out[-1][1] = x
        else:
            out.append([x, x])
    return out


def ink_cols(px, xs, y0, y1, page):
    return [x for x in xs if any(dist(px[y][x], page) > 90 for y in range(y0, y1))]


def mode(cells):
    n = {}
    for c in cells:
        k = tuple(v // 6 for v in c)
        n[k] = (n.get(k, (0, c))[0] + 1, c)
    return max(n.values(), key=lambda v: v[0])[1]


def bar_edge(name, path, want):
    """the bar's line against its icons: along the bottom, and turned a quarter for a bar in the side strip"""
    try:
        from PIL import Image
        import bar_check
    except (ImportError, SystemExit):
        return
    im = Image.open(path)
    s = im.width / ({"closed": 678, "inner": 951} if im.width > im.height else {"closed": 466, "inner": 669})[want]
    for turned in (im, im.transpose(Image.ROTATE_270)):
        slips, what = bar_check.tab_bar(turned, s)
        fails.extend(f"{name}: {x}." for x in slips)
        if what and not slips:
            seen.append(f"{name}: icons and buttons clear of the bar's line")


def strip(name, W, H, px):
    if H > W and W > 500:                  # open, tall: no strip
        return
    top = 180
    for x0, x1 in ((W - 80, W - 8), (8, 80)):
        page = mode([px[y][x] for y in range(top, H - 40, 3) for x in range(x0, x1, 3)])
        used = sum(1 for y in range(top, H - 30) if any(dist(px[y][x], page) > 90 for x in range(x0, x1)))
        if x0 > W / 2:
            right_used = used
    free = range(12, W - 90)
    # a tab bar: 3 to 6 separate marks, evenly spread, in one row of the lowest 110 pt
    best = None
    for y in range(H - 110, H - 40, 4):
        page = mode([px[yy][x] for yy in range(y, y + 28, 4) for x in range(0, W - 90, 3)])
        c = [k for k in clusters(ink_cols(px, free, y, y + 28, page), 14) if 8 <= k[1] - k[0] <= 84]
        if 3 <= len(c) <= 6:
            mid = [(p + q) / 2 for p, q in c]; step = [q - p for p, q in zip(mid, mid[1:])]
            if min(step) >= 48 and max(step) <= 1.45 * min(step) and mid[-1] - mid[0] >= 0.5 * len(free):
                best = (y, len(c))
    if best and right_used < 24:
        fails.append(f"{name}: {best[1]} tabs lie at the bottom (y {best[0]} pt) while the side strip is empty. Stand them up in the strip (iphone-duo, Step 1).")
    else:
        seen.append(f"{name}: side strip " + ("used" if right_used >= 24 else "free, and no tab bar at the bottom"))


def straight(px, xs, t, b, H, get=None):
    """a control has a clear, straight top and bottom edge; a wave, a hill or a gradient behind the page does not"""
    get = get or (lambda y, x: px[y][x])
    if t < 3 or b > H - 4 or not len(xs):
        return False
    up = sum(1 for x in xs if dist(get(t - 3, x), get(t + 3, x)) > 24)
    down = sum(1 for x in xs if dist(get(b + 3, x), get(b - 3, x)) > 24)
    return min(up, down) >= 0.8 * len(xs)


def wide(name, W, H, px):
    page = mode([px[y][x] for y in range(60, H - 60, 6) for x in range(4, W - 4, 9)])
    hits, y = [], 60
    while y < H - 20:
        best = (0, 0, 0)
        x = 0
        while x < W:
            c = px[y][x]; s = x
            while x < W and dist(px[y][x], c) < 14:
                x += 1
            if x - s > best[0] and dist(c, page) > 30:
                best = (x - s, s, x)
            x = max(x, s + 1)
        n, s, e = best
        if 420 < n < W - 100 and s > 4:
            c = px[y][s + 4]
            m = s + 24                                     # left end of the shape, away from its label
            t = b = y
            while t > 0 and dist(px[t - 1][m], c) < 14:
                t -= 1
            while b < H - 1 and dist(px[b + 1][m], c) < 14:
                b += 1
            if 28 <= b - t + 1 <= 84 and straight(px, range(s + 24, e - 24, 6), t, b, H):
                hits.append((n, s, t, b)); y = b + 6; continue
        y += 3
    for n, s, t, b in hits:
        fails.append(f"{name}: a control {n} pt wide at x {s}, y {t}–{b} pt. Never wider than one part (420): give the room to content or a second part (Step 2).")
    if not hits:
        seen.append(f"{name}: no stretched control")


def fold(name, W, H, px):
    wide_ = W > H
    lo, hi = (W // 2 - 14, W // 2 + 14) if wide_ else (H // 2 - 14, H // 2 + 14)      # 28 of the 40 pt: edges may touch the margin
    n, get = (H, lambda i, k: px[i][k]) if wide_ else (W, lambda i, k: px[k][i])
    marks = []
    for i in range(8, n - 36):
        row = [get(i, k) for k in range(lo, hi)]
        base = mode(row)
        if sum(1 for c in row if dist(c, base) > 90) >= 2:
            marks.append(i)
    page = mode([get(i, k) for i in range(8, n - 36, 3) for k in (lo, hi - 1)])
    solid = [i for i in range(8, n - 36) if all(dist(get(i, k), page) > 45 for k in range(lo, hi))]
    bad = [c for c in clusters(marks, 6) if c[1] - c[0] >= 5] + [c for c in clusters(solid, 3) if 28 <= c[1] - c[0] <= 90 and straight(px, range(lo, hi, 3), c[0], c[1], n, get)]
    if bad and not a.scrolls:
        ax = "y" if wide_ else "x"
        fails.append(f"{name}: text or controls on the fold at {ax} " + ", ".join(f"{p}–{q}" for p, q in clusters(sorted(i for p, q in bad for i in range(p, q + 1)), 6)[:6]) +
                     " pt. Put each part on its own side (`TwoParts`, Step 3).")
    else:
        seen.append(f"{name}: " + ("fold crossed by a scrolling list (you said so)" if bad else "nothing on the fold"))


for name, want in (("closed", "closed"), ("open", "inner"), ("half", "inner")):
    path = getattr(a, name)
    if not path:
        continue
    W, H, px = load(path, name, want)
    if _img.blank(path):
        fails.append(f"{name}: " + _img.BLANK)
        continue
    bar_edge(name, path, want)
    if name != "half":
        strip(name, W, H, px)
    if name == "open":
        wide(name, W, H, px)
    if name == "half":
        fold(name, W, H, px)
missing = [n for n in ("closed", "open", "half") if not getattr(a, n)]
for s in seen:
    print("ok  ", s)
for f in fails:
    print("FAIL", f)
if missing:
    print("NOTE not looked at:", ", ".join(missing))
print("RESULT:", "FAIL" if fails else "PASS" if not missing else "INCOMPLETE")
sys.exit(1 if fails else 0)
