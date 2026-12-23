#!/usr/bin/env python3
"""Sapientaste · calm check: is the text too big or too heavy, and is the picture too full? Measured on a screenshot.

  calm_check.py <capture.png> [--picture TOP,BOTTOM]      (points from the top of the screen)

WHEN: every home or key screen, at both look passes. Capture with Bold Text OFF (`sim-bold.sh off`): it is the iPhone's
default and how the real screens were captured. With it on, all text looks about a third heavier.
Limits come from 53 real light home screens (middle value / 9 of 10 stay under):
  biggest text 26 / 40 pt · average thickness 12.0 / 14.0 % of the letter height · bold share 11 / 38 % · strong lines 2 / 6
and from 7 real picture homes: 60-89 % of the picture is plain, the middle one 75 %.
Air, same 53 homes: biggest empty band 60 pt, empty rows 43 %, separate things 19. Two misses of three = cluttered (7 of 53 real homes).
Sizes are read from the drawn letters, so they are right to about 2 pt. Prints one line per check and RESULT.
"""
import json, os, re, subprocess, sys, tempfile
try:
    import numpy, PIL, scipy  # noqa: F401
except ImportError:
    v = os.path.expanduser("~/.sapientaste/venv/bin/python")
    if os.path.exists(v) and "SAPIENTASTE_VENV" not in os.environ:
        os.environ["SAPIENTASTE_VENV"] = "1"; os.execv(v, [v] + sys.argv)
    sys.exit("not measured (needs setup: numpy, Pillow, scipy)")
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__)); S = 3


def ocr(path):
    b = os.path.join(HERE, "ocr")
    if not os.path.exists(b):
        subprocess.run(["xcrun", "swiftc", "-O", os.path.join(HERE, "ocr.swift"), "-o", b], check=True)
    return json.loads(subprocess.run([b, path], capture_output=True, text=True).stdout or "[]")


def air(im):
    """Biggest empty band, share of empty rows, number of separate things: light capture, status bar and floating tab bar left out."""
    a = np.asarray(im.resize((393, round(im.height * 393 / im.width)), Image.BOX)).astype(int); a = a[59:-96] if len(a) > 780 else a[59:]
    e = np.abs(np.diff(a, axis=0, prepend=a[:1])).max(2) + np.abs(np.diff(a, axis=1, prepend=a[:, :1])).max(2) > 28
    o = nd.find_objects(nd.label(nd.binary_dilation(e, np.ones((9, 13))))[0]); blank = ~e.any(1); gap = run = 0
    for r in blank:
        if r:
            run += 1
        else:
            gap = max(gap, run); run = 0
    return gap, round(100 * float(blank.mean())), sum(z[0].stop - z[0].start > 14 and z[1].stop - z[1].start > 16 for z in o)


def main():
    a = sys.argv[1:]; pic = None
    if "--picture" in a:
        i = a.index("--picture"); pic = [int(float(v)) for v in a[i + 1].split(",")]; del a[i:i + 2]
    if len(a) != 1:
        sys.exit(__doc__)
    im = Image.open(a[0]).convert("RGB"); im = im.resize((1179, round(im.height * 1179 / im.width)), Image.LANCZOS)
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name; im.save(f)
    g = np.asarray(im).astype(float) @ [.299, .587, .114]; L = []
    for s, *box in ocr(f):
        x0, y0, x1, y1 = [int(v) for v in box[:4]]
        if y0 < 59 * S or y0 > g.shape[0] - 75 * S or len(re.findall(r"[A-Za-z0-9]", s)) < 2 or not re.fullmatch(r"[\x20-\x7e’‘“”·–—£€₹°•…]+", s):
            continue                                           # status bar, tab bar labels, marks read in the drawing
        c = g[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2]
        d = abs(c - np.median(np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]))); m = np.percentile(d, 99); k = d > m * .5
        r = np.where(k.any(1))[0]
        if m < 30 or len(r) < 8:
            continue
        h = r[-1] - r[0] + 1; dt = nd.distance_transform_edt(k); sk = (dt == nd.maximum_filter(dt, 3)) & k
        em = .92 if re.search(r"[gjpqyQ,]", s) else .705 if re.search(r"[A-Z0-9bdfhklt]", s) else .53
        L.append((h / S / em, (2 * np.median(dt[sk]) - .5) / h * 100, (x1 - x0) / S, s))
    os.unlink(f); bad = 0
    if not L:
        sys.exit("RESULT: not measured (no text found)")

    def say(level, what, fix):
        nonlocal bad
        bad += level == "FAIL"; print(f"{level:4s}  {what}" + (f"  -> {fix}" if level != "PASS" else ""))
    W = sum(z[2] for z in L); big = max(L); th = sum(z[1] * z[2] for z in L) / W
    share = 100 * sum(z[2] for z in L if z[1] > 15.5) / W; strong = [z for z in L if z[0] >= 15.5 and z[1] > 15]
    light = big[1] <= 12.5
    say("FAIL" if big[0] > 42 and not light or big[0] > 62 else "WARN" if big[0] > 31 and not light else "PASS",
        f"biggest text {big[0]:.0f} pt, thickness {big[1]:.0f} ('{big[3][:24]}'); real: 26 pt, 9 of 10 under 40",
        "a sentence 20-24 pt semibold; one number up to 40 pt semibold, larger only in regular or light weight")
    say("FAIL" if th > 15 else "WARN" if th > 14 else "PASS", f"average thickness {th:.1f}; real 12.0, 9 of 10 under 14.0",
        "body, notes and row values in regular weight (and check that Bold Text is off)")
    say("FAIL" if share > 45 else "WARN" if share > 38 else "PASS", f"bold share {share:.0f} %; real 11 %, 9 of 10 under 38 %",
        "keep semibold for the answer, the button and one block title")
    say("FAIL" if len(strong) > 7 else "WARN" if len(strong) > 4 else "PASS", f"strong lines {len(strong)}; real 2, 3 of 4 have 4 or fewer",
        "row names in regular or medium: " + ", ".join(z[3][:16] for z in strong[:6]))
    gap, blank, things = air(im); miss = (gap < 40) + (blank < 34) + (things > 24)
    say("FAIL" if miss > 1 else "WARN" if miss else "PASS", f"air: biggest gap {gap} pt, empty rows {blank} %, separate things {things}; real 60 pt, 43 %, 19",
        "keep every action; merge words into titles, one box for each group, 36 pt between groups (get_craft use-plan, 3b)")
    if pic:
        p = g[pic[0] * S:pic[1] * S]; e = np.hypot(nd.sobel(p, 0), nd.sobel(p, 1)) > 90; h = e.shape[0] // 24 * 24
        plain = 100 * (e[:h, :1176].reshape(-1, 24, 49, 24).mean((1, 3)) <= .03).mean()
        say("FAIL" if plain < 60 else "WARN" if plain < 68 else "PASS", f"plain part of the picture {plain:.0f} %; real 60-89 %, middle 75 %",
            "fewer things (one leader and 2-3 big shapes), no texture, a smaller leader with room around it")
    print("RESULT: " + ("FAIL" if bad else "PASS")); sys.exit(1 if bad else 0)


main()
