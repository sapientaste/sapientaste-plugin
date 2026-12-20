#!/usr/bin/env python3
"""capture_check.py — look at a Simulator capture the way a designer does, for the slips a text check can't see.

  python3 capture_check.py <screenshot.png> [--scale 3] [--json]

Checks (T1 = must pass before showing):
  G · ghosts: faint leftover shapes (an old icon at low opacity, a half-faded control) — contrast with what is behind
      them too low to read (ΔL 3–14 on 0–255) but big enough to see. Fix: remove it, or make it a real element ≥ 3:1.
  D · dead space: a neutral, empty band taller than 140 pt between content blocks (not inside a gradient or photo).
      Fix: move the blocks into one composition or give the space a job.
  E · edge cuts: a solid element touching the left / right screen edge in a straight cut (clipped, not full-bleed).
  S · shadow cuts: a soft shadow that is still fading and then stops in a straight line (a band painted over it, a
      .clipped() parent, a ScrollView edge, a frame smaller than the element + 2 × radius + y). Fix: let the shadow
      reach the page; never paint a page-coloured band over the safe area.
Known limit: only the left and right screen edges are measured; art cut flat at its top or bottom is NOT detected — look at every
illustration's four sides yourself. a gradient with a built-in noise texture can show as tiny faint "ghosts" near its pale edges — judge those by eye.
The capture stays on this computer: nothing is uploaded. Points = pixels / scale (iPhone captures are @3x).
"""
import argparse, json, os, sys
try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:
    # 2026-12-11: Codex and Claude both ran plain `python3` and stopped on "numpy is unavailable". Switch to the
    # Sapientaste kit's Python (the setup-kit commands put numpy + Pillow there) instead of failing; say the fix if none exists.
    for _py in (os.path.expanduser("~/.sapientaste/venv/bin/python3"), os.environ.get("SAPIENTASTE_PYTHON", "")):
        if _py and os.path.isfile(_py) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.expanduser("~/.sapientaste/venv")):
            os.execv(_py, [_py] + sys.argv)
    sys.exit("capture_check needs numpy + Pillow. Fix once: sh scripts/setup-kit.sh --commands prints the commands "
             "for the person to run in Terminal, then run this again.")

def label(mask):
    try:
        from scipy import ndimage
        lab, n = ndimage.label(mask)
        return lab, n
    except Exception:
        h, w = mask.shape; lab = np.zeros((h, w), int); n = 0
        for y in range(h):
            for x in range(w):
                if mask[y, x] and not lab[y, x]:
                    n += 1; st = [(y, x)]; lab[y, x] = n
                    while st:
                        cy, cx = st.pop()
                        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                                lab[ny, nx] = n; st.append((ny, nx))
        return lab, n

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("img"); ap.add_argument("--scale", type=float, default=3); ap.add_argument("--json", action="store_true")
    ap.add_argument("--type", default="screen", help="success / empty / onboarding allow up to 240 pt of air (success anchor); others 140")
    a = ap.parse_args()
    im = Image.open(a.img).convert("RGB")
    W, H = int(im.width / a.scale), int(im.height / a.scale)
    im = im.resize((W, H), Image.LANCZOS)                       # 1 px = 1 pt
    rgb = np.asarray(im).astype(float)
    L = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    chroma = rgb.max(-1) - rgb.min(-1)
    bg = np.asarray(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.MedianFilter(21))).astype(float)
    diff = np.abs(L - bg)
    strong = diff >= 40
    # grow strong marks by 3 pt so anti-aliased edges of real text / icons never count as faint
    s_img = Image.fromarray((strong * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    near_strong = np.asarray(s_img) > 0
    smooth = np.asarray(Image.fromarray(chroma.astype(np.uint8)).filter(ImageFilter.MedianFilter(9))).astype(float)
    faint = (diff > 3) & (diff < 14) & ~near_strong & (smooth < 40)  # skip vivid gradient / photo areas
    faint[:59, :] = False                                         # status bar zone
    s_far = np.asarray(Image.fromarray((strong * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(49))) > 0  # within 24 pt of a solid element
    lab, n = label(faint)
    fails, notes = [], []
    if n:
        sizes = np.bincount(lab.ravel())
        for k in range(1, n + 1):
            if sizes[k] < 40: continue
            ys, xs = np.where(lab == k)
            bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
            if bw < 8 or bh < 8 or bw > W * 0.9: continue          # full-width bands are surfaces, not ghosts
            fill = sizes[k] / (bw * bh)
            if fill < 0.08: continue
            if xs.min() <= 2 or xs.max() >= W - 3: continue          # blur / gradient meeting the screen edge
            reg = lab == k
            if (L[reg] - bg[reg]).mean() < 0 and s_far[reg].mean() > 0.8: continue   # soft drop shadow hugging a solid control (darker), not a faded leftover
            region = lab == k
            box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            if min(bw, bh) >= 28 and 225 < np.median(L[box]) < 253 and np.median(chroma[box]) < 10: continue  # light surface (grey circle, card), not a ghost glyph  # light surface (grey circle, card), not a ghost glyph
            fails.append(f"G ghost: faint shape at x {xs.min()}–{xs.max()} pt, y {ys.min()}–{ys.max()} pt ({bw}×{bh} pt, contrast ΔL ≈ {diff[lab == k].mean():.0f}/255). Remove it, or make it a real element at ≥ 3:1.")
    # D · dead space: rows with no marks, neutral colour, inside the content span
    rowmarks = (diff >= 14).sum(1); rowchroma = smooth.mean(1)
    content = np.where(rowmarks > 2)[0]
    if len(content):
        top, bot = max(59, content.min()), content.max()
        run = start = 0; best = (0, 0, 0)
        for y in range(top, bot):
            empty = rowmarks[y] <= 1 and rowchroma[y] < 12
            if empty:
                if run == 0: start = y
                run += 1
                if run > best[0]: best = (run, start, y)
            else: run = 0
        limit = 240 if a.type in ('success', 'empty', 'onboarding') else 140
        if best[0] > limit:
            fails.append(f"D dead space: {best[0]} pt empty band (limit {limit} for {a.type}) at y {best[1]}–{best[2]} pt between content blocks. Pull the blocks into one composition or give the space a job (hero, art, list).")
        else:
            notes.append(f"largest empty band {best[0]} pt (limit {limit})")
    # E · edge cuts: a non-background run hugging the side edges that is not full-bleed
    for side, col in (("left", 0), ("right", W - 1)):
        edge = diff[:, col] >= 40; inner = diff[:, min(W - 1, max(0, col + (6 if col == 0 else -6)))] >= 40
        hits = int((edge & inner).sum())
        if 20 < hits < H * 0.5:
            fails.append(f"E edge cut: {hits} pt of a solid element runs into the {side} screen edge — clipped? Inset it to the margin, or make it truly full-bleed.")
    # S · shadow cuts (2026-12-18): a graded tail (getting lighter row by row) that jumps to the page in one row, along a
    # straight run of >= 16 pt. A flat grey fill is constant row to row, so it does not count.
    Lp = L.astype(float); pg = float(np.median(Lp)); cuts = []
    for axis in (0, 1):
        A = Lp if axis == 0 else Lp.T
        n_, m_ = A.shape
        for y in range(4, n_ - 1):
            for d in (1, -1):                      # tail ends going down (d=1) or going up (d=-1)
                if not (0 <= y - 6 * d < n_): continue
                prev, cur = A[y - d], A[y]
                seg = np.stack([A[y - k * d] for k in range(1, 7)])          # 6 pt before the cut, nearest first
                fading = np.all(seg[:-1] >= seg[1:] - 0.3, axis=0) & (seg[0] - seg[-1] >= 2)   # lighter toward the cut
                steps = ((seg[:-1] - seg[1:]) >= 0.7).sum(axis=0)              # a real tail lightens step by step
                tail = fading & (steps >= 3) & (pg - prev >= 1.5) & (pg - prev <= 12) & np.all(pg - seg >= 1, axis=0) & (pg - seg[-1] <= 30) & (np.abs(cur - pg) <= 0.6)
                run = 0
                for v in tail:
                    run = run + 1 if v else 0
                    if run >= 16: cuts.append((("row" if axis == 0 else "column"), y)); break
    if cuts:
        k, y = cuts[0]
        fails.append(f"S shadow cut: a soft shadow stops in a straight line at {k} {y} pt (still fading, then page in one step). Something is painted over it or clips it: a page-coloured band, .clipped(), a ScrollView edge or a too-small frame. Let it fade out (room = 2 × radius + y).")
    res = {"result": "FAIL" if fails else "PASS", "fails": fails, "notes": notes, "size_pt": [W, H]}
    if a.json: print(json.dumps(res, indent=1)); sys.exit(1 if fails else 0)
    for f in fails: print("FAIL", f)
    for x in notes: print("note", x)
    print("RESULT:", res["result"])
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
