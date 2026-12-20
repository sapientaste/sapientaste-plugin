#!/usr/bin/env python3
"""shift_check.py — find layout shifts after a tap: elements that MOVE without changing (craft/steady-layout.md).

  shift_check.py before.png after.png [--tap X Y] [--allow X0 Y0 X1 Y1 ...] [--pt-width 402] [--json]
  shift_check.py --video tap.mp4      [--tap X Y] [--allow ...] [--fps 30]

WHEN: /check and /animate verify — tap every control in the top bar, tab bar and toolbars (tap_record.py), then run
      this on the clip. Also after any change that inserts UI on tap (search field, Cancel, badge, message).
HOW:  finds every element (icon, word, shape) in the first frame from its edges, then follows each one through the
      later frames. An element found at a new place with the same look = a SHIFT. An element that changes look, fades,
      appears or disappears = content the tap is about (ignored). The tapped element (--tap, points) and --allow
      boxes (points) are ignored; so is the status bar (--status-pt, default 56).
READ: one line per shift, e.g.
        SHIFT  element at (318, 74) pt, 24×24 pt   dx=-12.0 dy=+0.0 pt   from frame 3, stays
        SHIFT  element at (40, 120) pt, 80×18 pt   max dx=+2.0 dy=+0.0 pt   frames 2–5, returns   (a twitch)
      then  RESULT: PASS  (0 shifts ≥ --min-pt, default 1 pt)  or  RESULT: FAIL.
      Many elements with the same shift → printed once as a group (the whole region moved, e.g. a row reflowed).
NEEDS: numpy + Pillow (+ scipy for speed); ffmpeg for --video. Run with the plugin venv if your python lacks them.
Coordinates are points on a --pt-width wide screen (402 = iPhone 17 Pro; 393 / 390 for other phones).
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile

try:  # needs numpy + Pillow: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs numpy + Pillow. Run: sh setup-visuals.sh --check (beside this script), show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
import numpy as np
from PIL import Image
try:
    from scipy import ndimage
    from scipy.signal import fftconvolve
except Exception:  # noqa: BLE001
    ndimage = None
    fftconvolve = None

SCALE = 3.0  # analysis pixels per point; set from the input in main(). Work at NATIVE pixels: SwiftUI places
            # views on a 1/3 pt grid on @3x screens, so any resampling turns real shifts into "changed" looks.


def soften(g):
    """A light blur (σ 0.8 px) so video compression and anti-aliasing do not break an exact match."""
    if ndimage is not None:
        return ndimage.gaussian_filter(g, 0.8)
    k = np.array([0.25, 0.5, 0.25], dtype=np.float32)
    g = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 1, g)
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 0, g)


def load(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32)   # native pixels, never resampled


def frames_from_video(path, fps):
    if not shutil.which("ffmpeg"):
        sys.exit("--video needs ffmpeg (brew install ffmpeg)")
    d = tempfile.mkdtemp(prefix="shiftcheck-")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"fps={fps},format=gray",
                    os.path.join(d, "f%04d.png")], check=True)
    files = sorted(glob.glob(os.path.join(d, "f*.png")))
    out = [np.asarray(Image.open(f).convert("L"), dtype=np.float32) for f in files]
    shutil.rmtree(d, ignore_errors=True)
    if len(out) < 2:
        sys.exit("the video gave fewer than 2 frames")
    return out


def edges(g):
    gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1]))
    gy = np.abs(np.diff(g, axis=0, prepend=g[:1, :]))
    return np.maximum(gx, gy) > 18  # a visible edge on an 8-bit grey image


def label(mask):
    if ndimage is not None:
        grown = ndimage.binary_dilation(mask, iterations=int(SCALE * 1.5))
        lab, n = ndimage.label(grown)
        return lab, n
    # stdlib-ish fallback: 4-connected flood fill (slow but works)
    h, w = mask.shape
    grown = mask.copy()
    for _ in range(int(SCALE * 1.5)):
        g = grown.copy()
        g[1:, :] |= grown[:-1, :]; g[:-1, :] |= grown[1:, :]; g[:, 1:] |= grown[:, :-1]; g[:, :-1] |= grown[:, 1:]
        grown = g
    lab = np.zeros((h, w), dtype=np.int32); n = 0
    for y in range(h):
        for x in range(w):
            if grown[y, x] and not lab[y, x]:
                n += 1; stack = [(y, x)]; lab[y, x] = n
                while stack:
                    cy, cx = stack.pop()
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < h and 0 <= nx < w and grown[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; stack.append((ny, nx))
    return lab, n


def elements(g, status_px):
    m = edges(g); m[:status_px, :] = False
    lab, n = label(m)
    out = []
    if ndimage is not None:
        sl = ndimage.find_objects(lab)
    else:
        sl = []
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            sl.append((slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)))
    H, W = g.shape
    for s in sl:
        if s is None:
            continue
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        h, w = y1 - y0, x1 - x0
        if h < 3 * SCALE and w < 3 * SCALE:      # specks under 3 pt
            continue
        if w > 0.9 * W or h > 0.5 * H:          # page-wide shapes: backgrounds, scroll areas, dividers spanning all
            continue
        out.append((y0, y1, x0, x1))
    return out


def ssd_map(window, tmpl):
    """Sum of squared differences of tmpl over every placement inside window (valid mode)."""
    if fftconvolve is not None:
        t = tmpl[::-1, ::-1]
        cross = fftconvolve(window, t, mode="valid")
        ones = np.ones_like(tmpl)
        win_sq = fftconvolve(window * window, ones, mode="valid")
        return win_sq - 2 * cross + float((tmpl * tmpl).sum())
    th, tw = tmpl.shape; H, W = window.shape
    out = np.empty((H - th + 1, W - tw + 1), dtype=np.float32)
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            d = window[y:y + th, x:x + tw] - tmpl
            out[y, x] = float((d * d).sum())
    return out


def track(f0, fk, box, search_px):
    y0, y1, x0, x1 = box
    pad = int(SCALE * 2)
    Y0, Y1, X0, X1 = max(0, y0 - pad), min(f0.shape[0], y1 + pad), max(0, x0 - pad), min(f0.shape[1], x1 + pad)
    tmpl = f0[Y0:Y1, X0:X1]
    n = tmpl.size
    if Y1 > fk.shape[0] or X1 > fk.shape[1]:
        return "changed", (0.0, 0.0)
    same = float(((fk[Y0:Y1, X0:X1] - tmpl) ** 2).sum()) / n
    contrast = float(tmpl.var()) + 1.0
    if same / contrast < 0.02:
        return "static", (0.0, 0.0)
    wy0, wy1 = max(0, Y0 - search_px), min(fk.shape[0], Y1 + search_px)
    wx0, wx1 = max(0, X0 - search_px), min(fk.shape[1], X1 + search_px)
    window = fk[wy0:wy1, wx0:wx1]
    if window.shape[0] < tmpl.shape[0] or window.shape[1] < tmpl.shape[1]:
        return "changed", (0.0, 0.0)
    m = ssd_map(window, tmpl) / n
    good = np.argwhere(m / contrast <= 0.02)
    if good.size == 0:
        return "changed", (0.0, 0.0)   # the look changed: content, fade, or replaced — not a shift
    # Identical elements repeat (row icons, list bullets): of all good matches take the NEAREST one, not the best score.
    oy, ox = Y0 - wy0, X0 - wx0
    dist = (good[:, 0] - oy) ** 2 + (good[:, 1] - ox) ** 2
    iy, ix = good[int(np.argmin(dist))]
    dy = (wy0 + iy - Y0) / SCALE
    dx = (wx0 + ix - X0) / SCALE
    return "moved", (dx, dy)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="*", help="before.png after.png")
    ap.add_argument("--video"); ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--tap", nargs=2, type=float, metavar=("X", "Y"))
    ap.add_argument("--allow", nargs=4, type=float, action="append", default=[], metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--pt-width", type=float, default=402); ap.add_argument("--status-pt", type=float, default=56)
    ap.add_argument("--search-pt", type=float, default=200, help="largest shift looked for (points); a search field can push icons ~160 pt")
    ap.add_argument("--min-pt", type=float, default=1.0, help="smallest shift reported (points)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    global SCALE
    if a.video:
        raw = frames_from_video(a.video, a.fps)
    elif len(a.images) == 2:
        raw = [load(p) for p in a.images]
        if raw[0].shape[1] != raw[1].shape[1]:
            ap.error("the two screenshots have different widths; take both on the same device")
        h = min(f.shape[0] for f in raw); raw = [f[:h] for f in raw]
    else:
        ap.error("give before.png after.png, or --video tap.mp4")
    SCALE = raw[0].shape[1] / a.pt_width
    if SCALE < 2.5:
        print(f"note: {raw[0].shape[1]} px wide = {SCALE:.2f} px per pt; shifts under {1 / SCALE:.1f} pt can hide. "
              "Record at the device's full width (tap_record.py does).")
    frames = [soften(f) for f in raw]

    f0 = frames[0]
    boxes = elements(f0, int(a.status_pt * SCALE))
    tap = (a.tap[0] * SCALE, a.tap[1] * SCALE) if a.tap else None
    allows = [[v * SCALE for v in b] for b in a.allow]
    near = 8 * SCALE

    def ignored(b):
        y0, y1, x0, x1 = b
        if tap and x0 - near <= tap[0] <= x1 + near and y0 - near <= tap[1] <= y1 + near:
            return True
        for ax0, ay0, ax1, ay1 in allows:
            if x0 >= ax0 and x1 <= ax1 and y0 >= ay0 and y1 <= ay1:
                return True
        return False

    search_px = int(a.search_pt * SCALE)
    shifts = []
    for b in boxes:
        if ignored(b):
            continue
        hist = []
        for k in range(1, len(frames)):
            state, (dx, dy) = track(f0, frames[k], b, search_px)
            hist.append((k, state, dx, dy))
        moved = [(k, dx, dy) for k, s, dx, dy in hist if s == "moved" and max(abs(dx), abs(dy)) >= a.min_pt]
        if not moved:
            continue
        last = hist[-1]
        # Stays = it is NOT back at its first place in the final frame. Its final offset = the last frame it was found moved.
        stays = last[1] != "static"
        kmax, mdx, mdy = max(moved, key=lambda t: max(abs(t[1]), abs(t[2])))
        if stays:
            last = (moved[-1][0], "moved", moved[-1][1], moved[-1][2])
        y0, y1, x0, x1 = b
        shifts.append({
            "x": int(round(x0 / SCALE)), "y": int(round(y0 / SCALE)),
            "w": int(round((x1 - x0) / SCALE)), "h": int(round((y1 - y0) / SCALE)),
            "dx": float(round(last[2] if stays else mdx, 1)), "dy": float(round(last[3] if stays else mdy, 1)),
            "first_frame": int(moved[0][0]), "last_frame": int(moved[-1][0]), "stays": bool(stays),
        })

    groups = {}
    for s in shifts:
        groups.setdefault((s["dx"], s["dy"], s["stays"]), []).append(s)

    result = "PASS" if not shifts else "FAIL"
    if a.json:
        print(json.dumps({"frames": len(frames), "elements": len(boxes), "shifts": shifts, "result": result}, indent=1))
        return 0 if result == "PASS" else 1
    print(f"frames {len(frames)} · elements followed {len(boxes)} · ignored: tap{' + allow' if allows else ''} + status bar")
    for (dx, dy, stays), items in groups.items():
        head = items[0]
        when = (f"from frame {head['first_frame']}, stays" if stays
                else f"frames {head['first_frame']}–{head['last_frame']}, returns (a twitch)")
        label_ = "dx" if stays else "max dx"
        if len(items) == 1:
            print(f"SHIFT  element at ({head['x']}, {head['y']}) pt, {head['w']}×{head['h']} pt   "
                  f"{label_}={dx:+.1f} dy={dy:+.1f} pt   {when}")
        else:
            xs = [i["x"] for i in items]; ys = [i["y"] for i in items]
            print(f"SHIFT  {len(items)} elements in ({min(xs)}, {min(ys)})–({max(i['x'] + i['w'] for i in items)}, "
                  f"{max(i['y'] + i['h'] for i in items)}) pt   {label_}={dx:+.1f} dy={dy:+.1f} pt   {when}")
    print(f"RESULT: {result}  ({len(shifts)} element(s) moved ≥ {a.min_pt:g} pt without changing)")
    return 0 if result == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
