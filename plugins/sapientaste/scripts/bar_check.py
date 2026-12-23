#!/usr/bin/env python3
"""bar_check.py: does the line of a tab bar run into its icons or into the round middle button?

  python3 bar_check.py <screenshot.png> [...] [--scale 3] [--side]      (--side: a bar that stands along the right edge)

Runs inside capture_check.py and duo_check.py, so every screen gets it. T1 = must pass before showing:
  - the icons, and a big middle button that sits IN the bar, start 8 pt or more under the bar's top edge (its hairline, or
    the step from the page to the bar's own colour); a row of icons fails under 6;
  - a round button that stands OUT of the bar has 4 pt or more of free page all round it: the bar opens around it, and the
    line stops or curves away before it. A line that ends at the button's side, or runs behind it, is a slip.
  - no other line (the foot of a chart, a card, a divider) passes closer than 8 pt over that round button.
Points = pixels / scale. Nothing is uploaded. No tab bar in the picture = nothing to report."""
import argparse, os, sys
try:
    import numpy as np
    from PIL import Image
except ImportError:
    for _py in (os.path.expanduser("~/.sapientaste/venv/bin/python3"), os.environ.get("SAPIENTASTE_PYTHON", "")):
        if _py and os.path.isfile(_py) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.expanduser("~/.sapientaste/venv")):
            os.execv(_py, [_py] + sys.argv)
    sys.exit("bar_check needs numpy + Pillow: sh scripts/setup-kit.sh --commands prints the commands for the person to run in Terminal.")

ROOM, TIGHT, FREE = 8, 6, 4                         # pt under the edge we build; what fails for a row of icons (well-made apps: 6 to 16); pt of page around a button that stands out


def far(p, q): return np.abs(p - q).sum(-1)


def runs(on, join=0):
    """[(first, last)] of the True stretches; stretches closer than `join` are one"""
    i = np.where(on)[0]
    if not len(i): return []
    cut = np.where(np.diff(i) > join + 1)[0]; return list(zip(i[np.r_[0, cut + 1]], i[np.r_[cut, len(i) - 1]]))


def line_over_button(a, ons, s):
    """a big round button in the middle of a row of tab icons, and any line (a chart's, a card's, a divider) that passes close above it"""
    z, W, _ = a.shape; c = W // 2; col = a[:, [int(c - 16 * s), int(c + 16 * s)]]                       # beside the icon in it
    for y0 in range(int(10 * s), z - int(44 * s)):
        tone = np.median(a[y0 + int(8 * s):y0 + int(14 * s), int(c - 14 * s):int(c + 14 * s)].reshape(-1, 3), axis=0); page = np.median(a[y0 - int(3 * s):y0 - int(s), int(c - 6 * s):int(c + 6 * s)].reshape(-1, 3), axis=0)
        if far(tone, page) < 60: continue
        same = far(a[:, c - int(3 * s):c + int(3 * s)], tone).mean(1) <= 40
        if not same[y0:y0 + int(3 * s)].all() or same[y0 - max(2, int(s))]: continue                     # y0 is its top
        near = [i for i, h in enumerate(range(int(40 * s), int(74 * s), 3)) if y0 + h < z and same[y0 + h - int(4 * s):y0 + h - int(s)].all() and not same[min(z - 1, y0 + h + int(s))]]
        if not near: continue
        h = int(40 * s) + 3 * near[0]; m = far(a[y0 + int(h * .42):y0 + int(h * .58)], tone).min(0) <= 40; m = np.convolve(m, np.ones(int(26 * s)), "same") > 0          # the icon in it leaves gaps
        w = runs(m); w = next((r - l + 1 - int(26 * s) for l, r in w if l <= c <= r), 0)
        if not 0.85 <= w / h <= 1.18: continue
        row = a[y0 + int(h * .3):min(z, y0 + int(h * 1.05))]; q, n = np.unique((row[:, ::3] // 4).reshape(-1, 3), axis=0, return_counts=True); bed = q[n.argmax()] * 4 + 2
        cols = [(l, r) for l, r in runs(((far(row, bed) >= 60) & (far(row, page) >= 30)).sum(0) >= max(1, s / 2), int(7 * s)) if 9 * s <= r - l + 1 <= 100 * s]; mid = [(l + r) / 2 for l, r in cols]
        if len(cols) not in (3, 5) or np.diff(mid).max() > 1.45 * np.diff(mid).min() or abs(mid[len(mid) // 2] - c) > 6 * s: return None
        l, r = int(c - h * .5), int(c + h * .5)
        for y in range(y0 - 2, max(0, y0 - int((ROOM - 0.6) * s)), -1):
            if ons[y, l:r].mean() >= 0.7 and ons[y, :W // 3].mean() >= 0.6 and ons[y, -W // 3:].mean() >= 0.4: return (y0 - y) / s
        return None
    return None


def tab_bar(im, scale=3.0, zone=150):
    """(slips, what was measured) for the bar along the bottom of a picture; ([], None) without a bar"""
    a = np.asarray(im.convert("RGB")).astype(np.int32); H, W, _ = a.shape; s = float(scale); z = min(H, int(zone * s)); a = a[H - z:]
    k = max(2, int(round(1.4 * s))); e = max(2, int(round(1.3 * s))); ons = np.zeros((z, W), bool); lines = np.zeros(z)          # k: just clear of a soft line; e: a line is thinner than this
    for y in range(k + e, z - int(24 * s)):
        up, mid, low = a[y - k], a[y], a[y + k]; flat = (far(a[y - k - 1], up) <= 6) & (far(a[y - k - e], up) <= 6) & (far(a[y + k + 1], low) <= 6) & (far(a[y + k + e], low) <= 6)
        line = flat & (far(mid, up) >= 9) & (far(mid, low) >= 9) & (far(up, low) < 60 + far(mid, up)); ons[y] = line | (flat & (far(up, low) >= 9)); lines[y] = line.mean()
    side = W // 4; good = (ons.mean(1) >= 0.45) & (ons[:, :side].mean(1) >= 0.3) & (ons[:, -side:].mean(1) >= 0.3)
    for g0, g1 in reversed(runs(good, 1)):                                     # the lowest edge that has a row of icons under it
        g = np.arange(g0, g1 + 1); hair = g[lines[g] >= 0.4]; y = int(np.median(hair if len(hair) else g)); on = ons[max(0, y - 1):y + 2].any(0)
        under = a[y + k:min(z, y + int(62 * s))]
        if len(under) < 24 * s: continue
        q = (under[:, ::3] // 4).reshape(-1, 3); v, n = np.unique(q, axis=0, return_counts=True); bed = v[n.argmax()] * 4 + 2
        page = np.median(a[y - k][on], axis=0); mark = (far(under, bed) >= 60) & (far(under, page) >= 30)          # the page seen through an opening is not a mark
        ends = under[int(24 * s) - 1][np.r_[1:int(3 * s), W - int(3 * s):W - 1]]
        if (far(ends, bed) <= 24).mean() < 0.8: continue                                               # a floating capsule does not reach the sides: it has no line to run into
        cols = [(x0, x1) for x0, x1 in runs(mark.sum(0) >= max(1, s / 2), int(7 * s)) if 9 * s <= x1 - x0 + 1 <= 100 * s]
        if not 3 <= len(cols) <= 6: continue
        mid = [(p + q) / 2 for p, q in cols]; gap = np.diff(mid)
        if gap.max() > 1.45 * gap.min() or mid[-1] - mid[0] < 0.5 * W: continue                       # icons stand evenly; words of a list do not
        tops = [int(np.argmax(mark[:, x0:x1 + 1].sum(1) >= max(1, s / 2))) for x0, x1 in cols]
        if min(tops) > 34 * s or sum(t < 2 * s - k for t in tops) > 1: continue                          # two or more touch it: this is not the bar's edge
        slips, seen, deep = [], [], []
        for i, ((x0, x1), t) in enumerate(zip(cols, tops)):
            w = x1 - x0; disc = w > 38 * s and mark[t:t + int(24 * s), x0 + w // 6:x1 - w // 6].mean() > 0.6              # a filled button, not an icon over its label
            name = "the round middle button" if len(cols) % 2 and i == len(cols) // 2 and disc else f"icon {i + 1} of {len(cols)}"
            here = np.where(mark[min(t + 1, len(mark) - 1), x0:x1 + 1])[0] + x0; here = here if len(here) else np.arange(x0, x1 + 1); tone = np.median(under[min(t + 1, len(under) - 1), here], axis=0)
            above = a[max(0, y - int(3 * s)), here]                                                     # does the same shape go on above the edge?
            if t <= 1 and (far(above, tone) <= 40).mean() >= 0.3:
                m = far(a[y - 1:y + 2].mean(0), tone) <= 60; on_it = here[m[here]]; l, r = (on_it[0], on_it[-1]) if len(on_it) else (here[0], here[-1])
                while l > 0 and m[l - 1]: l -= 1
                while r < W - 1 and m[r + 1]: r += 1
                f = int(FREE * s); near = on.copy()                                                      # in the button's shadow the edge is still there, only darker
                for v in (y - 1, y, y + 1):
                    p, m1, q1 = a[v - 2], a[v], a[v + 2]
                    near |= (far(p, q1) - np.maximum(far(a[v - 6], p), far(q1, a[v + 6])) >= 8) | (far(m1, p) + far(m1, q1) - far(p, q1) >= 14)
                free = [0 if w.size and w.mean() > 0.4 else 1 for w in (near[max(0, l - f):max(0, l - e)], near[r + e + 1:r + f + 1])]
                seen.append(f"{name} stands out of the bar, " + ("free all round" if all(free) else "touched by the edge"))
                if not all(free): slips.append(f"the bar's edge (line or colour step) runs into {name}, which stands out of the bar: leave {FREE} to 8 pt of page all round it (open the bar around the button), and no line there")
            elif on[x0:x1 + 1].mean() >= 0.5:
                d = (t + k) / s; seen.append(f"{name} {d:.0f} pt under it")
                if not name.startswith("the"): deep.append(d)                                           # one high icon is a badge or a photo: the row counts, not one of them
                elif d < ROOM - 0.6: slips.append(f"{name} starts {d:.0f} pt under the bar's edge ({ROOM} or more): it looks squeezed against the line. Make it smaller, make the bar taller, or let it stand out of the bar with {FREE} to 8 pt of page all round it and no line")
        if len(deep) > 1 and np.median(deep) < TIGHT - 0.4: slips.append(f"the icons start {np.median(deep):.0f} pt under the bar's edge ({ROOM} or more): they look squeezed against the line. Move them down or make the bar taller")
        d = None if slips else line_over_button(a, ons, s)
        return slips + over(d), f"tab bar edge at y {(H - z + y) / s:.0f} pt: " + "; ".join(seen)
    d = line_over_button(a, ons, s)
    return over(d), None if d is None else f"a line {d:.0f} pt over the round middle button"


def over(d):
    return [] if d is None else [f"a line passes {d:.0f} pt over the round middle button ({ROOM} or more): it looks as if it runs into it. Take the line away there, end it before the button, or move it up"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("img", nargs="+"); ap.add_argument("--scale", type=float, default=3); ap.add_argument("--side", action="store_true"); a = ap.parse_args(); bad = 0
    for p in a.img:
        im = Image.open(p); slips, seen = tab_bar(im.transpose(Image.ROTATE_270) if a.side else im, a.scale); bad += bool(slips)
        print(("FAIL" if slips else "PASS") + f" {os.path.basename(p)}: {seen or 'no tab bar with an edge'}"); [print("   T", x) for x in dict.fromkeys(slips)]
    sys.exit(1 if bad else 0)
