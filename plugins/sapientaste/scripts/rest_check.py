#!/usr/bin/env python3
"""rest_check.py — nothing shifts after it has stopped (craft/motion-taste.md, "What is read never goes past its place").

  rest_check.py --video tap.mp4 [--from 1.2 --to 2.4] [--pt-width 402] [--min-pt 0.3] [--json]
  rest_check.py --frames folder/            (PNG frames in name order, one per displayed frame)

WHEN: /animate and /check verify — after EVERY recorded interaction (tap_record.py clip), before showing it.
      shift_check.py looks at what stands around the tap; this looks at the thing that ARRIVES: the word, icon,
      picture or card that travels, opens or is pushed.
HOW:  the last frame is the rest state. Every textured block of it (a word, an icon, a face, an edge) is followed
      backwards through the clip to sub-pixel accuracy. A block PASSES when it comes to its place once and stays.
      It FAILS when, after it first stands within --min-pt of its place, it is found further away again:
        past   = it went past its place and came back (a spring with a small bounce: damping 0.8–0.95)
        snap   = it jumped in the last moving frame (a spring cut short, or a size that is not whole pixels)
READ: one line per group of blocks that fail together, e.g.
        SHIFT  past  0.59 pt  at (38, 48) pt  80×20 pt  arrives 1.31 s, away again until 1.57 s
      then  RESULT: PASS  or  RESULT: FAIL (n places).
FIX:  damping 1 (bounce 0) for whatever carries words, icons or pictures; a bounce only on a thing that grows
      about its own middle; scale instead of resizing; whole-pixel rest places. Then record and run again.
NEEDS: numpy + Pillow; ffmpeg for --video. Cut the clip to ONE move, from the tap or from the moment the finger lets go
      (--from/--to, seconds): a finger that still drags, a later tap, a blinking caret or a looping picture inside the
      window is reported as a shift. Rows that look alike and roll (a wheel, a price that counts) can be mistaken for
      each other: read those from the app's own numbers. Best on a 3 px a point recording; below 2 px a point a
      shift under half a point can be missed.
Coordinates are points on a --pt-width wide screen (402 = iPhone 17 Pro; 393 / 390 for other phones).
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile

try:  # needs numpy + Pillow: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL  # noqa: F401
except ImportError:
    _v = os.path.expanduser("~/.sapientaste/venv/bin/python")
    if os.path.exists(_v) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(_v))):
        os.execv(_v, [_v] + sys.argv)
    sys.exit("Needs numpy + Pillow. Run: sh setup-visuals.sh --check (beside this script), show the person "
             "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
import numpy as np
from PIL import Image

BLOCK = 32          # pixels of one followed block (at 3 px a point: about 11 pt, one short word)
REACH = 6.0         # pixels: further away than this the block is "not there yet" and the search stops


def frames_from_video(path, start, end):
    if not shutil.which("ffmpeg"):
        sys.exit("--video needs ffmpeg (brew install ffmpeg)")
    out = tempfile.mkdtemp(prefix="rest_check_")
    cut = (["-ss", str(start)] if start else []) + (["-to", str(end)] if end else [])
    # every frame the file holds, none dropped and none doubled
    subprocess.run(["ffmpeg", "-loglevel", "error", *cut, "-i", path, "-fps_mode", "passthrough", "-vf", "format=gray",
                    os.path.join(out, "%05d.png")], check=True)
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                           "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip() or "60/1"
    a, b = (rate.split("/") + ["1"])[:2]
    return out, float(a) / float(b or 1)


def shift(ref, img, gx, gy, d):
    """Where the content of ref lies in img, starting the search at d: (dx, dy) in pixels, how well it matches there (0 = the same picture), and how well without moving it."""
    d = d.copy()
    h, w = ref.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    A = np.stack([gx[4:-4, 4:-4].ravel(), gy[4:-4, 4:-4].ravel()], 1)
    pinv = np.linalg.pinv(A)
    e = None
    for _ in range(20):
        x = np.clip(xx + d[0], 0, w - 1.001); y = np.clip(yy + d[1], 0, h - 1.001)
        i = x.astype(int); j = y.astype(int); a = x - i; b = y - j
        moved = img[j, i] * (1 - a) * (1 - b) + img[j, i + 1] * a * (1 - b) + img[j + 1, i] * (1 - a) * b + img[j + 1, i + 1] * a * b
        e = (ref - moved)[4:-4, 4:-4].ravel()
        step = pinv @ e
        d += step
        if abs(step).max() < .005 or abs(d).max() > REACH:
            break
    return d, float(np.abs(e).mean()), float(np.abs((ref - img)[4:-4, 4:-4]).mean())


def main():
    ap = argparse.ArgumentParser(description="Nothing shifts after it has stopped.")
    ap.add_argument("--video"); ap.add_argument("--frames")
    ap.add_argument("--from", dest="start", type=float, default=0); ap.add_argument("--to", dest="end", type=float, default=0)
    ap.add_argument("--pt-width", type=float, default=402); ap.add_argument("--min-pt", type=float, default=.3)
    ap.add_argument("--status-pt", type=float, default=0, help="points at the top to leave out (56 for a phone's status bar)")
    ap.add_argument("--fps", type=float, default=0); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not (a.video or a.frames):
        ap.error("give --video or --frames")
    folder, fps = frames_from_video(a.video, a.start, a.end) if a.video else (a.frames, a.fps or 60)
    files = sorted(glob.glob(os.path.join(folder, "*.png")))
    if len(files) < 3:
        sys.exit("need at least 3 frames")
    F = [np.asarray(Image.open(f).convert("L"), float) for f in files]
    rest = F[-1]; H, W = rest.shape; px = W / a.pt_width          # pixels in one point
    gy_all, gx_all = np.gradient(rest)
    found = []
    for y in range(int(a.status_pt * px), H - BLOCK, BLOCK // 2):
        for x in range(0, W - BLOCK, BLOCK // 2):
            ref = rest[y:y + BLOCK, x:x + BLOCK]
            gx = gx_all[y:y + BLOCK, x:x + BLOCK]; gy = gy_all[y:y + BLOCK, x:x + BLOCK]
            # a block can be followed only if it has edges in both directions (a word, an icon, a corner)
            if (gx[4:-4, 4:-4] ** 2).mean() < 12 or (gy[4:-4, 4:-4] ** 2).mean() < 12:
                continue
            loud = float(np.abs(ref - ref.mean()).mean())           # how much there is to see in the block
            away, d = [], np.zeros(2)                               # from the rest frame backwards, each search starts where the last one ended
            for k in range(len(F) - 2, -1, -1):
                d, miss, plain = shift(ref, F[k][y:y + BLOCK, x:x + BLOCK], gx, gy, d)
                if abs(d).max() > REACH or miss > .35 * loud:       # not there yet, or not the same picture yet
                    break
                # only a slide counts: moving the block back must explain most of the difference (a corner that changes its roundness, or a fade, does not)
                away.append(0.0 if plain < 1 else float(np.hypot(*d)) / px if miss < .5 * plain else None)
            away.reverse()                                          # oldest first, as far as it could be followed
            if len(away) < 3 or max((v for v in away if v is not None), default=0) < a.min_pt:
                continue
            first = len(F) - 1 - len(away)                          # index of the first followed frame
            # past: at some moment it stood nearer to its place than it does LATER, by min-pt or more, for two frames running
            near, kind, worst, came, until, low = None, None, 0.0, 0, 0, 0
            for i in range(1, len(away)):
                now, before = away[i], away[i - 1]
                if before is not None and (near is None or before < near):
                    near, low = before, i - 1
                if now is None or before is None or near is None:   # a frame that is not a plain slide says nothing
                    continue
                rise = min(now, before) - near
                if i - 1 > low and rise >= a.min_pt and rise > worst:
                    kind, worst, came = "past", rise, low
                if kind and now >= a.min_pt:
                    until = i
            # snap: it crept, then jumped to its place in the last moving frame
            if not kind and None not in away[-2:] and away[-1] >= a.min_pt and away[-1] > 2.5 * abs(away[-2] - away[-1]):
                kind, worst, came, until = "snap", away[-1], len(away) - 1, len(away) - 1
            if not kind:
                continue
            found.append({"kind": kind, "pt": round(worst, 2), "x": round(x / px), "y": round(y / px),
                          "arrives": round(a.start + (first + came) / fps, 2), "until": round(a.start + (first + until + 1) / fps, 2)})
    # blocks that touch and fail alike are one place (a word, a row)
    groups = []
    for f in sorted(found, key=lambda f: (f["y"], f["x"])):
        g = next((g for g in groups if g["kind"] == f["kind"] and abs(g["y1"] - f["y"]) <= BLOCK / px and f["x"] <= g["x1"] + BLOCK / px and f["x"] >= g["x0"] - BLOCK / px), None)
        if g:
            g.update(n=g["n"] + 1, x0=min(g["x0"], f["x"]), x1=max(g["x1"], f["x"]), y1=max(g["y1"], f["y"]), pt=max(g["pt"], f["pt"]), arrives=min(g["arrives"], f["arrives"]), until=max(g["until"], f["until"]))
        else:
            groups.append({"n": 1, "kind": f["kind"], "pt": f["pt"], "x0": f["x"], "x1": f["x"], "y0": f["y"], "y1": f["y"], "arrives": f["arrives"], "until": f["until"]})
    # one lone block just over the limit is the noise of a film (a corner that changes its roundness), not a word or an icon
    groups = [g for g in groups if g["n"] > 1 or g["pt"] >= 2 * a.min_pt]
    if a.json:
        print(json.dumps({"result": "FAIL" if groups else "PASS", "shifts": groups, "frames": len(F), "fps": fps}))
    else:
        for g in groups:
            print(f"SHIFT  {g['kind']:4s} {g['pt']:.2f} pt  at ({g['x0']}, {g['y0']}) pt  {g['x1'] - g['x0'] + round(BLOCK / px)}×{g['y1'] - g['y0'] + round(BLOCK / px)} pt  "
                  f"arrives {g['arrives']:.2f} s, away again until {g['until']:.2f} s")
        print(f"{len(F)} frames at {fps:.0f} a second, {px:.2f} px a point")
        print("RESULT: PASS  (nothing leaves its place after arriving)" if not groups else f"RESULT: FAIL ({len(groups)} places shift after stopping; fix: damping 1 for what carries words, icons or pictures)")
    if a.video:
        shutil.rmtree(folder, ignore_errors=True)
    sys.exit(1 if groups else 0)


if __name__ == "__main__":
    main()
