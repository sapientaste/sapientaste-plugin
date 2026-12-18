#!/usr/bin/env python3
"""Sapientaste · overlay probe: chips, pills and buttons floating on an image / card, measured on a SCREENSHOT.

  overlay_probe.py <capture.png> --card L,T,R,B --fill "#FFFFFF" --fill "#066EFD" [--pt-width 402] [--json]
  (L,T,R,B = the card or picture edges in pt; --fill = each overlay's fill colour from the theme tokens, e.g. `page`
   for a white chip and `primary` for the button — exact colours make the measurement reliable on any art)
  overlay_probe.py <capture.png> --card L,T,R,B --fill-at X,Y [--fill-at X,Y] …
  (see-through controls — material / glass, taste rule 2026-11-29: their fill changes with the art, so take this capture
   with Reduce Transparency ON (iOS then draws materials solid) and give a point in pt inside each overlay, away from
   its label; the fill is sampled there)

WHEN: every capture where something floats on a picture, map, video or card (a tag, a chip, a button, a timer, a
      live bar) — sapientaste:check row 29. Run it light and dark.
CHECKS (all T1)
  D1 · same row, same inset: overlays in the top band (or the bottom band) share ONE top (bottom) inset ± 1 pt.
  D2 · corner overlays sit on equal insets both ways: side inset = top / bottom inset ± 1 pt.
  D3 · paired overlays (one left, one right in the same band) have the same height ± 1 pt.
  D4 · concentric corners (with --card-radius R): an overlay in a card corner has radius r (capsule = height / 2, or
       --overlay-radius) and the card corner must be R = r + inset ± 2 pt. FAIL example (Ride Club, 2026-11-29): card 28,
       48 pt capsule (r 24) at inset 12 → needs 36.
  FAIL example (Ride Club, 2026-11-29): tag top inset 12, button top inset 16 — the button's 44 pt tap frame
  (`.frame(minHeight: 44)`) added 4 pt of LAYOUT. Fix: enlarge the hit area with `.contentShape(Rectangle().inset(by: -4))`
  or a transparent overlay, never with a bigger frame.
Prints one line per overlay and per check, then `RESULT: PASS` or `RESULT: FAIL`.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _img  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("capture"); ap.add_argument("--card", required=True, help="L,T,R,B in pt")
ap.add_argument("--pt-width", type=int, default=402); ap.add_argument("--json", action="store_true")
ap.add_argument("--band", type=float, default=110, help="pt from the top / bottom card edge to search")
ap.add_argument("--fill", action="append", default=[], help="overlay fill hex (repeat)")
ap.add_argument("--fill-at", action="append", default=[], help="X,Y in pt inside an overlay: sample its fill there (repeat)")
ap.add_argument("--card-radius", type=float); ap.add_argument("--overlay-radius", type=float)
a = ap.parse_args()
w, h, px = _img.load_rgb(a.capture, width=a.pt_width)
L, T, R, B = (round(float(v)) for v in a.card.split(","))
if not a.fill and not a.fill_at: ap.error("give --fill <hex> or --fill-at X,Y")
for xy in a.fill_at:
    fx, fy = (round(float(v)) for v in xy.split(","))
    a.fill.append("#%02X%02X%02X" % tuple(int(v) for v in px[fy][fx][:3]))
near = lambda c, d, t=7: max(abs(c[i] - d[i]) for i in range(3)) <= t


def hexrgb(hx):
    hx = hx.lstrip("#"); return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))


def blobs(y0, y1):
    """Each overlay = a connected patch of one token fill colour (text inside is bridged), at least 60 % solid."""
    out = []
    for fill in (hexrgb(f) for f in a.fill):
        mask = {(x, y) for y in range(y0, y1) for x in range(L, R) if near(px[y][x], fill, 8)}
        seen = set()
        for start in sorted(mask, key=lambda p: (p[1], p[0])):
            if start in seen: continue
            stack, comp = [start], []
            seen.add(start)
            while stack:
                x, y = stack.pop(); comp.append((x, y))
                for dx in range(-4, 5):                    # bridge glyph gaps inside the pill
                    for dy in (-1, 0, 1):
                        q = (x + dx, y + dy)
                        if q in mask and q not in seen: seen.add(q); stack.append(q)
            xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
            bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
            hh, ww = by1 - by0 + 1, bx1 - bx0 + 1
            if not (20 <= hh <= 72 and 36 <= ww <= (R - L) - 24): continue
            if len(comp) / (hh * ww) < 0.6: continue                         # clouds, foam, not a pill
            # grow each edge over its anti-aliased rim (half-blended pixels belong to the drawn shape)
            my, mx = (by0 + by1) // 2, (bx0 + bx1) // 2
            half = lambda p: sum(abs(p[i] - fill[i]) for i in range(3)) < sum(abs(px[min(h - 1, by1 + 12)][mx][i] - fill[i]) for i in range(3)) * 0.5 + 12
            while bx0 - 1 > L and half(px[my][bx0 - 1]): bx0 -= 1
            while bx1 + 1 < R and half(px[my][bx1 + 1]): bx1 += 1
            while by0 - 1 > T and half(px[by0 - 1][mx]): by0 -= 1
            while by1 + 1 < B and half(px[by1 + 1][mx]): by1 += 1
            out.append(dict(x0=bx0, x1=bx1, y0=by0, y1=by1, c=fill))
    return out


top = [dict(b, band="top") for b in blobs(T, min(B, T + int(a.band)))]
bot = [dict(b, band="bottom") for b in blobs(max(T, B - int(a.band)), B)]
fails, lines = [], []
for band, items in (("top", top), ("bottom", bot)):
    if not items: continue
    for b in items:
        b["edge"] = (b["y0"] - T) if band == "top" else (B - b["y1"])
        b["side"] = min(b["x0"] - L, R - b["x1"])
        b["h"] = b["y1"] - b["y0"] + 1
        lines.append(f"{band:6} overlay x {b['x0']}–{b['x1']} · {band} inset {b['edge']} · side inset {b['side']} · height {b['h']} pt")
    edges = [b["edge"] for b in items]
    if max(edges) - min(edges) > 1: fails.append(f"D1 {band}: insets differ {sorted(edges)} (one row = one inset)")
    for b in items:
        if abs(b["side"] - b["edge"]) > 1 and b["side"] < 60:
            fails.append(f"D2 {band}: corner overlay at x {b['x0']} has side {b['side']} vs {band} {b['edge']}")
    if a.card_radius is not None:
        for b in items:
            if b["side"] < 60:                                   # sits in a corner
                r = a.overlay_radius if a.overlay_radius is not None else b["h"] / 2
                need = r + (b["edge"] + b["side"]) / 2
                if abs(a.card_radius - need) > 2:
                    fails.append(f"D4 {band}: card radius {a.card_radius:g} but overlay radius {r:g} + inset {(b['edge'] + b['side']) / 2:g} = {need:g}")
    if len(items) >= 2:
        hs = [b["h"] for b in items]
        if max(hs) - min(hs) > 1: fails.append(f"D3 {band}: paired heights differ {sorted(hs)}")
if a.json:
    print(json.dumps(dict(overlays=top + bot, fails=fails), default=str)); sys.exit(1 if fails else 0)
for l in lines: print(l)
print(*(f"FAIL {f}" for f in fails), sep="\n") if fails else print("D1–D4 PASS" if a.card_radius is not None else "D1–D3 PASS")
print("RESULT:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
