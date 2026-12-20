#!/usr/bin/env python3
"""Measure one app screenshot against the engine's rules — the numbers behind /deslop.

  measure_screen.py shot.png [--pt-width 402] [--photo] [--scrolled] [--accept CHECK ...] [--json out.json]
                             [--compare before.json]

Reads a simulator/iPhone screenshot (any @2x/@3x size; 1206 px wide = iPhone 17 Pro 402 pt) and prints, in points:
  text lines (Apple Vision OCR): size, WCAG contrast of each line against its own background
  side margins, distinct type sizes, smallest text, lines under 4.5:1 / 3:1
  non-text contrast: small icons, chevrons and glyphs (not OCR text) against the fill right around them
  label → value gaps: stacked lines on one left edge, converted from the visible gap to the frame gap
  colour: shades covering 90 % of the screen, colour families > 5 %, coloured share (library-comparable method)
  bottom primary button: width, height, top y, side margins, gap to the bottom edge
Then checks each against the engine (taste.md, colour-type-layout §8, accessibility) → PASS / WARN / FAIL
(INFO = not a failure, read it; ACCEPTED = a WARN/FAIL whose check was passed with --accept).
--scrolled: the capture is scrolled, so the first ~100 pt under the status bar sits in the top bar's scroll-edge
  fade; contrast there is reported as "under fade — check at rest", not FAIL (auto-on when the file name has "scroll").
--crop: a crop, not a whole screen (auto when the image is wider than 1 : 1.6): nothing is skipped as status bar;
  its edges are crop edges, not screen edges, so judge the side-margin rows by eye.
--accept NAME (repeatable): a break recorded in the app's docs/design/BREAKS.md; that check prints ACCEPTED instead of
  WARN/FAIL. NAME is the check's name ("left edges", "non-text contrast"…; case, spaces and dashes are ignored).
--compare prints a before → after table against an earlier --json run.
Needs numpy, Pillow and scipy; it switches to the Sapientaste venv by itself.
"""
import argparse, json, os, re, statistics, subprocess, sys
from collections import Counter
try:  # needs numpy + Pillow + scipy: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL, scipy  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs numpy + Pillow + scipy. Run: sh setup-visuals.sh --check (beside this script), show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTHS = {1206: 402, 1179: 393, 1290: 430, 1320: 440, 1170: 390, 1125: 375, 1242: 414, 1284: 428, 1260: 420,
          1180: 393, 750: 375, 828: 414, 640: 320}


def ocr_bin():
    b = os.path.join(HERE, "ocr")
    if not os.path.exists(b):
        subprocess.run(["xcrun", "swiftc", "-O", os.path.join(HERE, "ocr.swift"), "-o", b], check=True)
    return b


def lum(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contrast(a, b):
    la, lb = float(lum(a)), float(lum(b))
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def hexc(c):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in c[:3])


def one_char(t):
    """OCR line with a single visible character: usually an icon read as a letter (a disabled arrow reads as "1")."""
    return len(re.sub(r"\s", "", t)) <= 1


def in_field(a, S, box, line_bg, page_bg):
    """Is this text inside a field-like capsule (search bar, composer)? The fill around the text is 28–64 pt tall and
    ≥ 120 pt wide, and pale against the page (≤ 1.6:1) or bounded by a border."""
    H, W = a.shape[:2]
    X0, Y0, X1, Y1 = box
    c = np.array([int(line_bg[i:i + 2], 16) for i in (1, 3, 5)])
    cy, xs = (Y0 + Y1) // 2, max(0, X0 - int(4 * S))
    col = np.abs(a[:, xs] - c).max(1) <= 10
    if not col[cy]:
        return False
    up = cy
    while up > 0 and col[up - 1]: up -= 1
    dn = cy
    while dn < H - 1 and col[dn + 1]: dn += 1
    row = np.abs(a[cy] - c).max(1) <= 10
    lf = xs
    while lf > 0 and row[lf - 1]: lf -= 1
    rt = min(W - 1, X1)
    while rt < W - 1 and row[rt + 1]: rt += 1
    h, w = (dn - up + 1) / S, (rt - lf + 1) / S
    pg = np.array([int(page_bg[i:i + 2], 16) for i in (1, 3, 5)]) if isinstance(page_bg, str) else np.array(page_bg)
    return 28 <= h <= 64 and w >= 120 and contrast(c, pg) <= 1.6


def glyph_contrast(a, S, text_boxes, top, bottom):
    """Non-text contrast (WCAG 1.4.11): small ink blobs (icons, chevrons, glyphs on fills) that are not OCR text,
    each against the flat fill right around it.
    Surfaces = flat regions (no neighbour step > 8/255) of ≥ 120 pt², ≥ 10 pt on both sides and one even colour
    (or page-sized). Everything else is ink. An ink component is measured when it is 5–40 pt across and not a
    hairline, mostly outside text boxes, has ≤ 12 % other ink within 24 pt (not inside artwork), sits ≥ 60 % on ONE
    surface (not on a photo) and is one colour (antialiased between fill and ink, not an illustration):
    fill = median of a 2 pt ring outside the shape; ink = the 10 % of its pixels furthest from the fill.
    Tuned on a chat app (chevron 1.70:1, dark send arrow 2.74:1 found) and 4 library screens (0 false fails)."""
    H, W = a.shape[:2]
    f = a.astype(np.int16)
    step = np.zeros((H, W), np.int16)
    dx = np.abs(f[:, 1:] - f[:, :-1]).max(2); dy = np.abs(f[1:] - f[:-1]).max(2)
    step[:, 1:] = np.maximum(step[:, 1:], dx); step[:, :-1] = np.maximum(step[:, :-1], dx)
    step[1:] = np.maximum(step[1:], dy); step[:-1] = np.maximum(step[:-1], dy)
    lab, n = ndi.label(step <= 8)
    area = np.bincount(lab.ravel(), minlength=n + 1)
    L = lum(a) * 255
    mean = np.bincount(lab.ravel(), weights=L.ravel(), minlength=n + 1) / np.maximum(area, 1)
    sd = np.sqrt(np.maximum(0, np.bincount(lab.ravel(), weights=(L * L).ravel(), minlength=n + 1) / np.maximum(area, 1) - mean ** 2))
    big = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        # a fill is one even colour (sd ≤ 3/255), or a page-sized gradient; smooth patches inside painted art are neither
        if sl is not None and area[i] >= 120 * S * S and min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) >= 10 * S \
                and (sd[i] <= 3 or area[i] >= 15000 * S * S):
            big[i] = True
    big[0] = False
    surface = big[lab]
    ink = ~surface
    ink[:top] = False; ink[bottom:] = False
    il, m = ndi.label(ink, structure=np.ones((3, 3)))
    tmask = np.zeros((H, W), bool)
    p = int(1 * S)
    for X0, Y0, X1, Y1 in text_boxes:
        tmask[max(0, Y0 - p):Y1 + p, max(0, X0 - p):X1 + p] = True
    cnt = np.bincount(il.ravel(), minlength=m + 1)
    tin = np.bincount(il.ravel(), weights=tmask.ravel(), minlength=m + 1)
    r = max(2, int(2 * S))
    out = []
    for i, sl in enumerate(ndi.find_objects(il), 1):
        if sl is None: continue
        h, w = (sl[0].stop - sl[0].start) / S, (sl[1].stop - sl[1].start) / S
        if max(h, w) > 40 or max(h, w) < 5 or min(h, w) < 1.5 or cnt[i] < 4 * S * S or tin[i] > 0.3 * cnt[i]:
            continue
        if (min(h, w) < 2.5 and max(h, w) > 4 * min(h, w)) or (min(h, w) < 4 and max(h, w) > 6 * min(h, w)):
            continue                                          # a hairline or divider, not an icon
        e = int(24 * S)
        wy, wx = slice(max(0, sl[0].start - e), min(H, sl[0].stop + e)), slice(max(0, sl[1].start - e), min(W, sl[1].stop + e))
        if float((ink[wy, wx] & (il[wy, wx] != i) & ~tmask[wy, wx]).mean()) > 0.12:
            continue                                          # > 12 % other ink within 24 pt: inside artwork, not UI
        ys, xs = slice(max(0, sl[0].start - r - 1), min(H, sl[0].stop + r + 1)), slice(max(0, sl[1].start - r - 1), min(W, sl[1].stop + r + 1))
        shape = ndi.binary_fill_holes(il[ys, xs] == i)
        around = ndi.binary_dilation(shape, iterations=r) & ~shape
        ring = around & surface[ys, xs]
        if ring.sum() < 0.6 * around.sum():
            continue                                          # not sitting on one clean fill (photo, art, crowded)
        rl = lab[ys, xs][ring]
        if not len(rl) or Counter(rl.tolist()).most_common(1)[0][1] < 0.8 * len(rl):
            continue                                          # straddles two fills
        bgc = np.median(a[ys, xs][ring], 0)
        px = a[ys, xs][shape].astype(float)
        d = np.abs(lum(px) - lum(bgc))
        fgc = np.median(px[d >= np.quantile(d, 0.9)], 0)
        v = fgc - bgc
        if float(v @ v) < 1: continue
        t = np.clip((px - bgc) @ v / float(v @ v), 0, 1)
        resid = np.linalg.norm(px - (bgc + t[:, None] * v), axis=1)
        if np.quantile(resid, 0.75) > 18:
            continue                                          # several colours: illustration, avatar, emoji
        out.append({"x": round(sl[1].start / S, 1), "y": round(sl[0].start / S, 1), "w": round(w, 1), "h": round(h, 1),
                    "fg": hexc(fgc), "bg": hexc(bgc), "contrast": round(contrast(fgc, bgc), 2)})
    out.sort(key=lambda g: g["contrast"])
    return out


def label_gaps(lines):
    """L5 from a still: pairs of stacked lines on one left edge (±3 pt), the lower one directly under the upper.
    The visible gap (upper baseline → lower cap top) minus the line-box padding (≈ 0.24 × the upper size below the
    baseline, ≈ 0.25 × the lower size above the cap height, SF Pro) is the frame gap the code set.
    Wrapped lines of one paragraph (same size ±25 % and ink lightness within 16 L*) and display titles (≥ 30 pt) are not pairs.
    Checked against code: a chat app spacing 2 → 0.8 / 1.0 pt, spacing 1 → −0.3 / −0.4 pt; a budget app 2 → 1.0, 4 → 3.8 pt.
    It reads ~1 pt low (±1.5), so the check warns under 3.5 pt measured."""
    pairs = []
    for u in lines:
        if one_char(u["text"]) or "ink_top" not in u: continue
        below = [l for l in lines if l is not u and abs(l["x"] - u["x"]) <= 3 and l["ink_top"] > u["ink_bottom"] - 1
                 and not one_char(l["text"])]
        if not below: continue
        l = min(below, key=lambda b: b["ink_top"])
        x0, x1 = u["x"], u["x"] + max(u["w"], l["w"])
        if any(o is not u and o is not l and o["ink_top"] < l["ink_top"] and o["ink_bottom"] > u["ink_bottom"]
               and o["x"] < x1 and o["x"] + o["w"] > x0 for o in lines):
            continue                                          # something sits between them
        if u["pt"] >= 30: continue                            # display / large title + subtitle: system spacing
        same_size = max(u["pt"], l["pt"]) <= 1.25 * min(u["pt"], l["pt"])
        Ls = to_lab(np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (u["fg"], l["fg"])], float))[:, 0]
        same_ink = abs(Ls[0] - Ls[1]) < 16                    # ink lightness within 16 L*: one text style
        near_same = max(u["pt"], l["pt"]) <= 1.10 * min(u["pt"], l["pt"])
        if (same_size and same_ink) or (near_same and abs(Ls[0] - Ls[1]) < 30):
            continue                                          # one paragraph wrapping (a fade can lighten one line)
        tail = (not u["desc"]) and bool(re.search(r"[QJ]", u["text"]))   # Q/J tails dip ~0.09 em under the baseline
        base = u["ink_bottom"] - (0.21 * u["pt"] if u["desc"] else 0.09 * u["pt"] if tail else 0)
        cap = l["ink_top"] - (0 if l["asc"] else 0.19 * l["pt"])
        vis = cap - base
        if vis > 1.0 * max(u["pt"], l["pt"]): continue        # too far apart to be a label and its value
        pairs.append({"upper": u["text"][:20], "lower": l["text"][:20], "visible": round(float(vis), 1),
                      # SF switches to its Display design at 20 pt, whose line box sits tighter under the baseline
                      "frame": round(float(vis - (0.21 if u["pt"] >= 20 else 0.24) * u["pt"] - 0.25 * l["pt"]), 1), "y": u["y"]})
    return sorted(pairs, key=lambda p: p["frame"])


def measure(path, pt_width=None, crop=False):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    footer = 135 if W == 1180 else 0                     # library shots carry a ~40 pt bar
    H -= footer
    im = im.crop((0, 0, W, H))
    ptw = pt_width or WIDTHS.get(W) or round(W / 3)
    S = W / ptw
    crop = crop or H / W < 1.6                          # a crop (not a full phone) has no status bar to skip
    sb = 0 if crop else 54 * S
    a = np.asarray(im).astype(np.int16)
    # page background: most common colour on the side edges below the status bar
    q = lambda c: (int(c[0]) // 8 * 8, int(c[1]) // 8 * 8, int(c[2]) // 8 * 8)
    edge = [tuple(a[y, x]) for y in range(int(60 * S), H - int(20 * S), int(6 * S)) for x in (int(3 * S), W - int(4 * S))]
    binv = Counter(q(c) for c in edge).most_common(1)[0][0]
    bg = tuple(int(v) for v in np.median(np.array([c for c in edge if q(c) == binv]), 0))
    # text lines
    r = subprocess.run([ocr_bin(), path], capture_output=True, text=True)
    try:
        raw = json.loads(r.stdout.strip().splitlines()[0] or "[]")
    except Exception:
        raw = []
    lines = []
    for t, x0, y0, x1, y1 in raw:
        if y0 < sb or y1 > H or not re.search(r"[A-Za-z0-9]", t):
            continue
        asc = bool(re.search(r"[A-Zbdfhiklt0-9'!?]", t)); desc = bool(re.search(r"[gjpqy,]", t))
        k = 0.95 if (asc and desc) else 0.72 if asc else 0.75 if desc else 0.53   # ink height / font size (SF-like)
        X0, Y0, X1, Y1 = int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))
        if X1 - X0 < 3 or Y1 - Y0 < 3:
            continue
        mch = re.match(r"^(.*?\S)\s*[>›〉»]$", t)
        if mch:   # OCR merged a count/label with its trailing chevron ("2 >"): cut the box at the last ink gap
            colsd = np.abs(lum(a[Y0:Y1, X0:X1]) - lum(np.median(a[Y0:Y1, max(0, X0 - 4):X0].reshape(-1, 3), 0)
                                                    if X0 >= 4 else np.array(bg))).max(0) > 0.04
            runs, inrun = [], False
            for i, v in enumerate(colsd):
                if v and not inrun: runs.append([i, i]); inrun = True
                elif v: runs[-1][1] = i
                else: inrun = False
            if len(runs) >= 2:
                X1 = X0 + runs[-2][1] + 1
                t = mch.group(1)
        box = a[Y0:Y1, X0:X1].reshape(-1, 3)
        pad = max(2, int(2 * S))
        ring = np.concatenate([a[max(0, Y0 - pad):Y0, X0:X1].reshape(-1, 3), a[Y1:Y1 + pad, X0:X1].reshape(-1, 3),
                               a[Y0:Y1, max(0, X0 - pad):X0].reshape(-1, 3), a[Y0:Y1, X1:X1 + pad].reshape(-1, 3)])
        local = np.median(ring, 0) if len(ring) else np.array(bg)
        # text that is part of a photo or artwork (a sign in a street photo, letters in an illustration): the area around
        # the line holds many distinct colours. Flagged so --photo screens judge the UI text only.
        PX = int(14 * S)
        around = a[max(0, Y0 - PX):Y1 + PX, max(0, X0 - PX):X1 + PX].reshape(-1, 3)[::3] // 24
        on_photo = len({tuple(c) for c in around}) > 60
        d = np.abs(lum(box) - lum(local))
        ink = box[d >= np.quantile(d, 0.9)]
        fg = np.median(ink, 0)
        # font size from the ink's real height (OCR boxes include line spacing): rows holding ink
        dm = np.abs(lum(a[Y0:Y1, X0:X1].reshape(Y1 - Y0, X1 - X0, 3)) - lum(local))
        thr = max(0.04, 0.2 * float(dm.max()))
        rows_ink = np.where((dm > thr).sum(1) >= max(1, int(0.3 * S)))[0]
        ink_h = (rows_ink[-1] - rows_ink[0] + 1) / S if len(rows_ink) else (Y1 - Y0) / S
        top = (Y0 + rows_ink[0]) / S if len(rows_ink) else Y0 / S
        lines.append({"on_photo": bool(on_photo), "text": t[:40], "x": round(X0 / S, 1), "y": round(Y0 / S, 1), "w": round((X1 - X0) / S, 1),
                      "pt": round(ink_h / k, 1), "fg": hexc(fg), "bg": hexc(local),
                      "contrast": round(contrast(fg, local), 2),
                      "ink_top": round(top, 1), "ink_bottom": round(top + ink_h, 1), "asc": asc, "desc": desc,
                      "box": [X0, Y0, X1, Y1]})
    for l in lines:   # a "…" line inside a pale field-like capsule is a placeholder, not a cut-off label
        l["field"] = bool(re.search(r"(…|\.\.\.)\s*$", l["text"])) and in_field(a, S, l["box"], l["bg"], bg)
    glyphs = glyph_contrast(a, S, [l["box"] for l in lines if not one_char(l["text"])], int(sb), H)
    lines.sort(key=lambda l: (l["y"], l["x"]))
    narrow = [l for l in lines if l["w"] < ptw - 40]
    # centred lines (equal space left and right) don't define a margin
    left_al = [l for l in narrow if abs(l["x"] - (ptw - l["x"] - l["w"])) > 6]
    centred_share = 1 - len(left_al) / max(1, len(narrow))
    def shared_min(vals):   # smallest edge that at least two lines share (±3 pt): one stray glyph can't set it
        vals = sorted(vals)
        for i, v in enumerate(vals):
            if sum(abs(v - w) <= 3 for w in vals) >= 2: return round(v, 1)
        return round(vals[0], 1) if vals else None
    # content edges from pixels (cards, images, text): first non-background column per row, most common value
    bga = np.array(bg, float)
    Ls, Rs, bleed, nrows = [], [], 0, 0
    for y in range(int(60 * S), H - int(40 * S), max(1, int(2 * S))):
        diff = np.abs(a[y].astype(float) - bga).sum(1) > 24
        idx = np.where(diff)[0]
        if not len(idx): continue
        nrows += 1
        x0, x1 = idx[0] / S, (W - 1 - idx[-1]) / S
        if x0 < 2 and x1 < 2: bleed += 1; continue
        if x0 < ptw / 2: Ls.append(round(x0))
        if x1 < ptw / 2: Rs.append(round(x1))
    mode = lambda v: Counter(v).most_common(1)[0][0] if v else None
    ml, mr = mode(Ls), mode(Rs)
    full_bleed = round(bleed / max(1, nrows), 2)
    tight = min((l["x"] for l in narrow), default=None)
    edges = []
    for v in sorted(l["x"] for l in left_al if l["x"] < 48):
        if edges and v - edges[-1][0] <= 1.5: edges[-1].append(v)
        else: edges.append([v])
    text_edges = [round(statistics.median(e), 1) for e in edges]
    # type sizes: OCR estimates jitter ±1–2 pt, so group sizes within 10 % of each other
    sizes = []
    for v in sorted(l["pt"] for l in lines):
        if sizes and v <= sizes[-1][0] * 1.12: sizes[-1].append(v)
        else: sizes.append([v])
    sizes = [round(statistics.median(g)) for g in sizes]
    # colour, measured like the library (160 px wide)
    small = im.resize((160, max(1, round(160 * H / W))), Image.BOX)
    px = np.asarray(small).reshape(-1, 3).astype(float)
    L = to_lab(px); qb = np.round(L / np.array([6.0, 8.0, 8.0])).astype(int)
    _, cnt = np.unique(qb, axis=0, return_counts=True); cnt = np.sort(cnt)[::-1] / len(qb)
    shades = int(np.searchsorted(np.cumsum(cnt), 0.90) + 1)
    mx, mn = px.max(1) / 255, px.min(1) / 255
    satv = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    colour = (satv > 0.15) & (mx > 0.2)
    fams = 0
    if colour.sum():
        rr, gg, bb = (px[colour] / 255).T
        hue = np.degrees(np.arctan2(np.sqrt(3) * (gg - bb), 2 * rr - gg - bb)) % 360
        fam = np.bincount((hue // 30).astype(int) % 12, minlength=12) / len(px)
        on = {int(i) for i in np.where(fam > 0.05)[0]}
        for i in on:
            if (i - 1) % 12 in on: continue
            n = 0
            while (i + n) % 12 in on and n < 12: n += 1
            fams += (n + 1) // 2
    # bottom primary button: lowest uniform non-background band 36–72 pt tall, ≥ 200 pt wide, in the bottom 30 %
    btn = None
    bar_top = None
    rows = []
    for y in range(int(H * 0.7), H - int(10 * S), 2):
        row = [tuple(a[y, x]) for x in range(0, W, 4)]
        c, n = Counter(q(cc) for cc in row).most_common(1)[0]
        if n / len(row) > 0.55 and abs(float(lum(c)) - float(lum(bg))) > 0.04:
            xs = [i * 4 for i, cc in enumerate(row) if q(cc) == c]
            rows.append((y, c, min(xs), max(xs)))
    if rows:
        groups, cur = [], [rows[0]]
        for rw in rows[1:]:
            if rw[0] - cur[-1][0] <= 4 and rw[1] == cur[-1][1]: cur.append(rw)
            else: groups.append(cur); cur = [rw]
        groups.append(cur)
        cand = [g for g in groups if 36 * S <= g[-1][0] - g[0][0] + 2 <= 72 * S and (g[len(g) // 2][3] - g[len(g) // 2][2]) >= 200 * S
                and g[len(g) // 2][2] >= 8 * S]
        bar_top = round(cand[-1][0][0] / S, 1) if cand else None      # pinned bar (button or composer): content above it fades
        cand = [g for g in cand if contrast(g[0][1], bg) >= 1.6]     # a filled button stands out; a pale search/composer bar doesn't
        if cand:
            g = cand[-1]; mid = g[len(g) // 2]
            btn = {"y": round(g[0][0] / S, 1), "height": round((g[-1][0] - g[0][0] + 2) / S, 1),
                   "width": round((mid[3] - mid[2] + 4) / S, 1), "margin": round(mid[2] / S, 1), "colour": hexc(g[0][1]),
                   "bottom_gap": round((H - g[-1][0]) / S, 1)}
    # header pattern: is the big left title on the same row as the right-side icons, or under an icons-only row?
    header = None
    tl = [l for l in lines if 54 <= l["y"] <= 260 and l["x"] < 80 and l["pt"] >= 24]
    if tl and not crop:
        t = max(tl, key=lambda l: l["pt"])
        g = np.abs(lum(a).astype(float) - float(lum(np.array(bg))))
        def ink(y0, y1, x0, x1):
            r = g[int(max(0, y0) * S):int(y1 * S), int(x0 * S):int(x1 * S)]
            return float((r > 0.12).mean()) if r.size else 0.0
        def icon(y0, y1, x0, x1):          # any icon-sized mark: ≥ 6 pt² of ink (small dots in a pale circle count)
            r = g[int(max(0, y0) * S):int(y1 * S), int(x0 * S):int(x1 * S)]
            return float((r > 0.12).sum()) / (S * S) >= 6 if r.size else False
        ty0, ty1 = t["ink_top"], t["ink_bottom"]
        same = icon(ty0 - 4, ty1 + 4, max(t["x"] + t["w"] + 16, ptw - 92), ptw - 8)
        above_r = icon(ty0 - 56, ty0 - 6, ptw - 92, ptw - 8)
        above_l = ink(ty0 - 56, ty0 - 6, 8, ptw * 0.6) > 0.02
        header = {"title": t["text"][:20], "title_y": t["ink_top"], "icons_on_title_row": same,
                  "icons_row_above": above_r and not above_l and not same}
    return {"file": os.path.basename(path), "crop": crop, "header": header, "pt_width": ptw, "pt_height": round(H / S), "bg": hexc(bg),
            "dark": float(lum(bg)) < 0.18, "lines": lines, "margin_left": ml, "margin_right": mr, "tightest_left": tight, "full_bleed_share": full_bleed, "text_edges": text_edges,
            "centred_share": round(centred_share, 2), "type_sizes": sizes,
            "smallest_pt": min((l["pt"] for l in lines), default=None), "shades": shades, "colour_families": fams,
            "coloured_pct": round(100 * float(colour.mean()), 1), "button": btn, "glyphs": glyphs, "bar_top": bar_top}


def checks(m, photo=False, scrolled=False, accept=()):
    out = []
    def add(st, name, val, rule): out.append({"status": st, "check": name, "value": val, "rule": rule})
    ml, mr = m["margin_left"], m["margin_right"]
    if m["centred_share"] >= 0.8:
        add("PASS", "side margins", f"centred layout ({int(m['centred_share'] * 100)} % of lines centred)", "margins apply to left-aligned content")
    elif ml is not None:
        both = [v for v in (ml, mr) if v is not None]
        inside = all(14 <= v <= 34 for v in both)
        even = len(both) < 2 or abs(both[0] - both[1]) <= 2
        st = "PASS" if inside and even else "WARN" if inside or even else "FAIL"
        if m["tightest_left"] is not None and m["tightest_left"] < 12: st = "FAIL"
        add(st, "side margins", f"content edge L {ml} / R {mr} pt (most rows); tightest text {m['tightest_left']} pt; "
            f"{int(m['full_bleed_share'] * 100)} % of rows full-bleed",
            "one tier per app: 16 dense / 20 standard / 24 calm / 28–32 airy, same left and right (checklist); no text < 12 pt from an edge")
    te = m.get("text_edges") or []
    if len(te) >= 2 and te[1] - te[0] <= 8:
        add("WARN", "left edges", f"text starts at {te[0]} and {te[1]} pt", "one shared left edge per screen, difference 0 pt (checklist); a card's inset text is fine")
    FADE = 154                                                 # status bar 54 pt + ~100 pt scroll-edge fade
    bt = m.get("bar_top")
    # Floating tab bar (iOS 26 glass): ≥ 2 small labels (≤ 11.5 pt) on one row in the bottom 90 pt. Its own labels and
    # whatever content scrolls under it are not judged at rest (Waymark 2026-11-25: false FAILs on a correct screen).
    ph = m.get("pt_height") or 874
    small = [l for l in m["lines"] if l["pt"] <= 11.5 and l["y"] >= ph - 90]
    tab_top = None
    if len(small) >= 2 and max(l["y"] for l in small) - min(l["y"] for l in small) <= 8:
        tab_top = min(l["y"] for l in small) - 40
    under_tab = lambda y: tab_top is not None and y >= tab_top
    faded = lambda y: (scrolled and y < FADE) or (bt is not None and bt - 90 <= y < bt) or under_tab(y)
    if photo:   # letters inside the photos/art are content, not UI text
        art = [l["text"][:14] for l in m["lines"] if l.get("on_photo")]
        m["lines"] = [l for l in m["lines"] if not l.get("on_photo")]
        if art: add("INFO", "text in photos", f"{len(art)} line(s) inside photos/art not judged: " + ", ".join(art[:5]), "signs and lettering in photos are content")
    # spaced single glyphs that OCR merged into one "word" (chart axis letters M T W T F S S, 2026-11-30 a running app deslop):
    # no space in the text but each glyph owns more than 2.5 × the line height of width → they are separate one-character
    # labels; their box takes the background between them as "text colour" (false 1.0:1). Judge them as glyphs instead.
    _h = lambda l: l.get("h") or (l.get("ink_bottom", 0) - l.get("ink_top", 0)) or l.get("pt", 0) * 0.7
    spaced = lambda l: (" " not in l["text"].strip() and len(l["text"].strip()) >= 3 and _h(l) > 0
                        and l["w"] / len(l["text"].strip()) > 2.5 * _h(l))
    judged = [l for l in m["lines"] if not one_char(l["text"]) and not spaced(l)]   # a lone "1" is usually an icon: non-text check below
    lo_all = [l for l in judged if l["contrast"] < (3.0 if l["pt"] >= 24 else 4.5)]
    lo = [l for l in lo_all if not faded(l["y"])]
    add("PASS" if not lo else "FAIL", "text contrast", f"{len(lo)} of {len(judged)} lines below WCAG"
        + ("" if not lo else ": " + "; ".join(f"'{l['text'][:18]}' {l['contrast']}:1 at {l['pt']} pt" for l in lo[:4]))
        + ("" if len(judged) == len(m["lines"]) else f" ({len(m['lines']) - len(judged)} one-character or spaced-glyph line(s) skipped)"),
        "≥ 4.5:1; ≥ 3:1 only at ≥ 24 pt (or ≥ 19 pt bold — check by eye) (rule-tiers); disabled controls and decoration are exempt — judge each line")
    gl = m.get("glyphs") or []
    glo = [g for g in gl if 1.4 <= g["contrast"] < 3.0 and not faded(g["y"])]
    faint = [g for g in gl if g["contrast"] < 1.4 and not faded(g["y"])]
    show = glo[:4] if glo else [g for g in gl if g["contrast"] >= 1.4][:3]
    fmt = lambda g: f"{g['w']:.0f}×{g['h']:.0f} pt at ({g['x']:.0f}, {g['y']:.0f}) {g['fg']} on {g['bg']} {g['contrast']}:1"
    add("PASS" if not glo else "FAIL", "non-text contrast",
        f"{len(glo)} of {len(gl)} icons/glyphs under 3:1" + ("" if not show else (": " if glo else "; lowest: ") + "; ".join(fmt(g) for g in show)),
        "icons, chevrons and glyphs ≥ 3:1 against what is right behind them (WCAG 1.4.11, accessibility.md, first-try T1); "
        "a control identified by its own text, disabled controls and pure decoration are exempt — judge each")
    if faint:
        add("INFO", "faint shapes", f"{len(faint)} shape(s) under 1.4:1 (usually shadow, glass, shading or decoration): "
            + "; ".join(fmt(g) for g in faint[:3]),
            "if one of these is an icon or a control's only cue it fails 1.4.11 — look at each position")
    fade = [f"'{l['text'][:18]}' {l['contrast']}:1" for l in lo_all if faded(l["y"])] + \
           [f"glyph at ({g['x']:.0f}, {g['y']:.0f}) {g['contrast']}:1" for g in gl if g["contrast"] < 3.0 and faded(g["y"])]
    if tab_top is not None:
        add("INFO", "tab bar", f"floating tab bar found (top ≈ {tab_top:.0f} pt): its system labels and content scrolled under it are not judged",
            "check the screen scrolled so the last row sits above the bar; system bar labels are Apple's")
    if fade:
        add("INFO", "under fade", "under fade — check at rest: " + "; ".join(fade[:4]),
            "content inside a scroll-edge fade (under the top bar when scrolled, or the ~90 pt above a pinned bottom button/composer) is dimmed on purpose; measure it at rest")
    gaps = label_gaps(m["lines"])
    tight = [g for g in gaps if g["frame"] < 3.0]                # rule 4 pt; reads ~0.5–0.9 pt low: code 2 → 0.8–1.6, code 4 → 3.1–3.8
    add("PASS" if not tight else "WARN", "label → value gap",
        (f"{len(tight)} of {len(gaps)} stacked pairs under 4 pt (frame < 3.0 measured): " + "; ".join(
            f"'{g['upper'][:14]}' / '{g['lower'][:14]}' visible {g['visible']} → frame {g['frame']} pt" for g in tight[:3]))
        if tight else f"{len(gaps)} stacked pairs, tightest frame gap {gaps[0]['frame']} pt" if gaps else "no stacked pairs",
        "label → value frame gap ≥ 4 pt (first-try L5): visible gap − 0.24 × upper size − 0.25 × lower size; "
        "a native large title + subtitle is the system's spacing — judge")
    sp = min((l["pt"] for l in m["lines"] if not faded(l["y"]) and not one_char(l["text"])), default=m["smallest_pt"])
    if sp is not None:
        add("PASS" if sp >= 11 else "FAIL", "smallest text", f"{sp} pt", "nothing under 11 pt (typography.md)")
    vis = sorted(l["pt"] for l in m["lines"] if not faded(l["y"]) and not one_char(l["text"]))
    grp = []
    for v in vis:                                             # same grouping as measure(): within 12 % is one size
        if grp and v <= grp[-1][0] * 1.12: grp[-1].append(v)
        else: grp.append([v])
    if grp: m["type_sizes"] = [round(statistics.median(g)) for g in grp]
    n = len(m["type_sizes"])
    add("PASS" if n <= 5 else "WARN" if n <= 7 else "FAIL", "distinct type sizes", f"{n}: {m['type_sizes']}",
        "≤ 5 sizes per screen keeps hierarchy readable (foundations.md); sizes are ±10 % (read from ink height)")
    lim = 20 if photo else 8
    if photo and m["shades"] > lim:   # the photos bring the shades; the UI around them is judged by eye
        add("INFO", "shades", f"{m['shades']} cover 90 % (photo screen)", "photos and art bring the range; check the UI chrome alone stays ≤ ~8 shades by eye")
    else:
        add("PASS" if m["shades"] <= lim else "WARN" if m["shades"] <= 2 * lim else "FAIL", "shades", f"{m['shades']} cover 90 %",
            f"≤ {lim} (top apps: plain UI ≈ 5, illustrated ≈ 7, photo ≈ 15; colour-type-layout §8)")
    if photo and m["colour_families"] > 1:
        add("INFO", "colour families > 5 %", f"{m['colour_families']} (photo screen)", "families from photos don't count; the UI keeps one accent")
    else:
        add("PASS" if m["colour_families"] <= 1 else "WARN" if m["colour_families"] == 2 else "FAIL", "colour families > 5 %",
            str(m["colour_families"]), "best-rated screens have at most one big colour family (§8)")
    cp, cap = m["coloured_pct"], (11 if m["dark"] else 6)
    add("PASS" if cp <= 18 or photo else "WARN", "coloured share", f"{cp} %", f"median ≈ {cap} %, p75 18 % (§8)")
    txt = [l["text"] for l in m["lines"]]
    cut = [l["text"] for l in m["lines"] if re.search(r"(…|\.\.\.)\s*$", l["text"]) and not l.get("field")]
    ph = [l["text"] for l in m["lines"] if l.get("field")]
    add("PASS" if not cut else "WARN", "cut-off text", f"{len(cut)} line(s) end in …" + ("" if not cut else ": " + "; ".join(f"'{t[:24]}'" for t in cut[:3])),
        "no label truncates; placeholders may end in … (first-try-mistakes: labels hug, never squeeze)")
    if ph:
        add("INFO", "placeholder", "; ".join(f"'{t[:24]}'" for t in ph[:3]) + " — inside a field-like capsule",
            "a placeholder may end in …; check it is ≥ 4.5:1 and not a cut label")
    raw = [t for t in txt if re.search(r"(https?://|www\.|\.(com|io|app|in|jp)/\S)", t, re.I)]
    add("PASS" if not raw else "FAIL", "raw links", f"{len(raw)}" + ("" if not raw else ": " + "; ".join(f"'{t[:28]}'" for t in raw[:3])),
        "never show a raw URL as a title; show the resolved name (first-try-mistakes)")
    buzz = re.compile(r"\b(unlock|elevate|seamless(ly)?|supercharge|empower|revolutioni[sz]e|effortless(ly)?|unleash|harness|"
                      r"ai-powered|next-level|game-chang\w*|reimagin\w*|cutting-edge|journey|delve)\b", re.I)
    bz = sorted({w.group(0).lower() for t in txt for w in buzz.finditer(t)})
    add("PASS" if not bz else "WARN", "AI-sounding copy", ", ".join(bz) or "none",
        "plain words about the real feature (taste #4, unslop.md, first-try-mistakes)")
    if re.search(r"dark", m.get("file", ""), re.I) and not m["dark"]:
        add("WARN", "capture mode", f"file is named dark but the page is light ({m['bg']})",
            "a light-only app ignores the simulator's dark setting — use the app's own scheme flag, then re-capture")
    h = m.get("header")
    if h:
        if h["icons_row_above"]:
            add("WARN", "header row", f"'{h['title']}' sits under a toolbar row holding only right-side icons (title top y {h['title_y']})",
                "title and trailing icons share one row on root/tab/profile screens (taste 2026-11-16; library 37 vs 18); "
                "exempt: sheets, pushed screens with back, large titles with no trailing items")
        else:
            add("PASS", "header row", "icons on the title row" if h["icons_on_title_row"] else "no icons-only row above the title",
                "title and trailing icons share one row (taste 2026-11-16)")
    b = m["button"]
    if b:
        exp_y = 778 * m["pt_height"] / 874
        ok = abs(b["height"] - 52) <= 2 and abs(b["margin"] - 20) <= 2 and abs(b["y"] - exp_y) <= 6
        add("PASS" if ok else "WARN", "primary button", f"{b['width']}×{b['height']} pt at y {b['y']}, margin {b['margin']}, {b['colour']}",
            f"362×52 at y ≈ {exp_y:.0f}, 20 pt margins (taste #8) on onboarding/forms; home screens usually have none — judge")
    key = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
    acc = {key(a) for a in accept}
    for x in out:   # breaks recorded in BREAKS.md
        if x["status"] in ("WARN", "FAIL") and key(x["check"]) in acc:
            x["status"] = "ACCEPTED"; x["rule"] += " — accepted in BREAKS.md"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot"); ap.add_argument("--pt-width", type=float); ap.add_argument("--photo", action="store_true")
    ap.add_argument("--crop", action="store_true", help="a crop, not a full screen: no status bar (auto when wider than 1:1.6)")
    ap.add_argument("--scrolled", action="store_true", help="scrolled capture: top ~100 pt is under the bar's fade")
    ap.add_argument("--accept", action="append", default=[], metavar="CHECK", help="check accepted in BREAKS.md (repeatable)")
    ap.add_argument("--json"); ap.add_argument("--compare")
    A = ap.parse_args()
    m = measure(A.shot, A.pt_width, A.crop)
    scrolled = A.scrolled or "scroll" in os.path.basename(A.shot).lower()
    c = checks(m, A.photo, scrolled, A.accept)
    m["checks"] = c
    if A.json:
        json.dump(m, open(A.json, "w"), indent=1)
    print(f"{m['file']}: {m['pt_width']}×{m['pt_height']} pt, page {m['bg']} ({'dark' if m['dark'] else 'light'}), {len(m['lines'])} text lines")
    if A.compare:
        old = json.load(open(A.compare)); oc = {x["check"]: x for x in old.get("checks", [])}
        print("| Check | Before | After | Rule |\n|---|---|---|---|")
        for x in c:
            o = oc.get(x["check"], {})
            print(f"| {x['check']} | {o.get('status', '—')} {o.get('value', '')} | {x['status']} {x['value']} | {x['rule']} |")
    else:
        print("| Status | Check | Measured | Rule |\n|---|---|---|---|")
        for x in c:
            print(f"| {x['status']} | {x['check']} | {x['value']} | {x['rule']} |")
    fails = sum(x["status"] == "FAIL" for x in c)
    n = lambda st: sum(x["status"] == st for x in c)
    print(f"\n{fails} FAIL, {n('WARN')} WARN, {n('PASS')} PASS" + (f", {n('ACCEPTED')} ACCEPTED" if n("ACCEPTED") else "")
          + (f", {n('INFO')} INFO" if n("INFO") else ""))


if __name__ == "__main__":
    main()
