#!/usr/bin/env python3
"""Measure one card / container on a screenshot: exact edges, corner radius, inner padding per side, border, shadow.

  card_probe.py <image> x0 y0 x1 y1 [--pt-width 393]     # rough box in IMAGE PIXELS (±15 px is fine)

Prints JSON in points: box, radius, padding {top,right,bottom,left} + padding_check (ink top = ink bottom ± 2 pt,
T1), content_left_edge (to check alignment with text
outside the card), border, shadow {top,right,bottom,left extent pt, max darkening %, y_offset, blur, opacity}.
Shadow numbers are estimates from the darkening ramp outside each edge (black shadow assumed).
"""
import json, sys
try:  # needs numpy + Pillow: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs numpy + Pillow. Run: sh \"$CLAUDE_PLUGIN_ROOT/scripts/setup-visuals.sh\" --check, show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
import numpy as np
from PIL import Image


def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def main():
    if any(a in ("-h", "--help") for a in sys.argv[1:]) or len(sys.argv) < 6:
        print(__doc__); sys.exit(0 if len(sys.argv) > 1 else 2)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ptw = 393.0
    if "--pt-width" in sys.argv:
        ptw = float(sys.argv[sys.argv.index("--pt-width") + 1]); args = [a for a in args if a != str(sys.argv[sys.argv.index("--pt-width") + 1])]
    path, x0, y0, x1, y1 = args[0], *map(int, args[1:5])
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    H, W, _ = im.shape; s = W / ptw; L = lum(im)
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    # card fill: the most common colour inside the rough box (text and icons are a minority of pixels)
    inner = im[y0 + 6:y1 - 6, x0 + 6:x1 - 6].reshape(-1, 3).astype(int)
    keys, counts = np.unique(inner // 2, axis=0, return_counts=True)
    fill = keys[counts.argmax()] * 2 + 1
    fl = lum(fill[None, None].astype(float))[0, 0]

    def edge(line, start, step):  # from just inside the rough edge: step inward onto fill if needed, then walk outward
        i, n = start, 0
        while 0 < i < len(line) - 1 and abs(line[i] - fl) >= 2.5 and n < 60:
            i -= step; n += 1
        while 0 < i < len(line) - 1 and abs(line[i] - fl) < 2.5:
            i += step
        return i

    xs = [x0 + int((x1 - x0) * f) for f in (.1, .25, .5, .75, .9)]
    ys = [y0 + int((y1 - y0) * f) for f in (.3, .5, .7)]
    # text and icons only make an edge look closer, so keep the OUTERMOST edge found across the samples
    left = min(edge(L[y], x0 + 8, -1) for y in ys) + 1; right = max(edge(L[y], x1 - 8, +1) for y in ys) - 1
    top = min(edge(L[:, x], y0 + 8, -1) for x in xs) + 1; bottom = max(edge(L[:, x], y1 - 8, +1) for x in xs) - 1
    cy, cx = (top + bottom) // 2, (left + right) // 2
    # page colour: 45 px outside the left edge (beyond most shadows), fallback right
    px = max(0, left - 45); page = L[cy, px] if px > 0 else L[cy, min(W - 1, right + 45)]

    borders = {}

    def ramp(name, vals, rgb):  # outside an edge: a hard 1–4 px line = border; then the soft darkening = shadow
        d = page - np.asarray(vals)
        b = 0
        while b < 5 and b < len(d) and abs(d[b]) > 6:
            b += 1
        if 0 < b <= 4 and (b >= len(d) or abs(d[b]) < max(6, abs(d[0]) * 0.5)):
            borders[name] = (b, rgb[0])
        else:
            b = 0
        d = d[b:]
        ext = 0
        for k, v in enumerate(d):
            if v > 1.2: ext = k + 1
            elif k > 3: break
        return ext, float(d[:max(ext, 1)].max()) if len(d) else 0.0

    out = {}
    for name, (vals, rgb) in {"top": (L[max(0, top - 60):top, cx][::-1], im[max(0, top - 60):top, cx][::-1]),
                              "bottom": (L[bottom + 1:bottom + 61, cx], im[bottom + 1:bottom + 61, cx]),
                              "left": (L[cy, max(0, left - 60):left][::-1], im[cy, max(0, left - 60):left][::-1]),
                              "right": (L[cy, right + 1:right + 61], im[cy, right + 1:right + 61])}.items():
        out[name] = ramp(name, vals, rgb)
    border = None
    if len(borders) >= 3:
        w, c = max(borders.values(), key=lambda x: x[0])
        border = "%s pt #%02X%02X%02X" % (round(w / s, 1), *tuple(int(v) for v in c))
    # inner padding: first content pixel from each edge, over the middle 70 % of the other axis
    def first_content(lines):
        """distance to the first content pixel, skipping the edge's own curve / anti-aliasing (capsules)."""
        best = None
        for line in lines:
            off = np.abs(line - fl) > 18
            k = 0
            while k < len(off) and off[k]:          # still on the rounded edge, not inside yet
                k += 1
            idx = np.where(off[k:])[0]
            if len(idx):
                v = k + idx[0]
                best = v if best is None else min(best, v)
        return best
    band = .15 if (bottom - top) / s > 60 else .40          # short capsules: only the straight middle band
    rows = range(top + int((bottom - top) * band), bottom - int((bottom - top) * band), 3) or [cy]
    cols = range(left + int((right - left) * .15), right - int((right - left) * .15), 3)
    pl = first_content([L[r, left + 4:right] for r in rows]); pr = first_content([L[r, left:right - 4][::-1] for r in rows])
    pt_ = first_content([L[top + 4:bottom, c] for c in cols]); pb = first_content([L[top:bottom - 4, c][::-1] for c in cols])
    # corner radius from the top-left diagonal
    t = 0
    while t < 120 and abs(L[top + t, left + t] - fl) > 2.5:
        t += 1
    radius = t / 0.2929 if t else 0
    sh = {k: round(v[0] / s, 1) for k, v in out.items()}
    dark = max(v[1] for v in out.values())
    shadow = None
    if max(sh.values()) <= 1.5 and dark >= 1.5 and border is None:      # a 1 pt soft edge all round = hairline border
        c = im[cy, max(0, left - 2)].astype(int); border = "≈%s pt hairline #%02X%02X%02X" % (max(sh.values()), *c)
    elif page < 60:                                          # dark page: shadows don't show; depth comes from the fill step
        shadow = {"note": "dark page — a shadow can't be measured here (iOS dark cards use a lighter fill, not shadows)"}
    elif dark / max(page, 1) * 100 > 25:                     # far too dark for a shadow: a neighbour or the edge
        shadow = {"note": "edge darkening > 25 % — a neighbouring element or outline, not a shadow; check by eye"}
    elif max(sh.values()) > 1.5 and dark >= 1.5:
        shadow = {"extent_pt": sh, "max_darkening": round(dark / max(page, 1) * 100, 1),
                  "y_offset_pt": round((sh["bottom"] - sh["top"]) / 2, 1),
                  "blur_pt": round((sh["top"] + sh["bottom"]) / 2 * 1.3, 1),   # calibrated on a known y 4 / blur 12 / 10 % shadow
                  "opacity_est": f"≈{min(40, round(dark / max(page, 1) * 100 * 1.6))} % black (peak darkening ×1.6)"}
    res = {"box_pt": [round(left / s, 1), round(top / s, 1), round((right - left) / s, 1), round((bottom - top) / s, 1)],
           "fill": "#%02X%02X%02X" % tuple(int(v) for v in fill), "page_lum": round(float(page), 1),
           "radius_pt": round(radius / s, 1),
           "padding_pt": {k: (round((v + (4 if k in ('left', 'right', 'top', 'bottom') else 0)) / s, 1) if v is not None else None)
                          for k, v in {"top": pt_, "right": pr, "bottom": pb, "left": pl}.items()},
           "content_left_x_pt": round((left + 4 + (pl or 0)) / s, 1),
           "border": border, "shadow": shadow}
    # even padding (check row 5, T1): the INK gap above the content = the ink gap below it, ± 2 pt (text ink varies ≈ 0.7 pt with the glyphs). Text ink sits
    # ≈ 3 pt below its frame (line leading), so .padding(16) on a card that starts with text reads 19 / 16: trim the
    # top padding by the measured gap (e.g. .padding(.top, 13)) so the drawn gaps match.
    p = res["padding_pt"]
    if p["top"] is not None and p["bottom"] is not None:
        gap = round(p["top"] - p["bottom"], 1)
        res["padding_check"] = ("PASS" if abs(gap) <= 2.0 else
                                f"FIX: ink padding top {p['top']} vs bottom {p['bottom']} pt ({gap:+} pt) — "
                                + ("trim the top" if gap > 0 else "trim the bottom") + f" padding by {abs(gap)} pt so the drawn gaps match")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
