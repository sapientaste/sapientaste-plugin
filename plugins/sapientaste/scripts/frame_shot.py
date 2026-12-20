#!/usr/bin/env python3
"""Frame a screen capture in the iPhone screen shape for showing: rounded display corners and the
Dynamic Island, no device bezel.
  python3 frame_shot.py <in.png> <out.png> [--pt-width 393] [--bg "#E9E9E9"] [--margin 40]
Corner radius 55 pt and the island 126 × 37 pt at 11 pt from the top are scaled to the capture's width."""
import argparse
try:  # needs Pillow: use the Sapientaste venv when the system Python lacks them
    import PIL  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs Pillow. Run: sh setup-visuals.sh --check (beside this script), show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--pt-width", type=float, default=393); ap.add_argument("--bg", default="#E9E9E9"); ap.add_argument("--margin", type=int, default=40)
a = ap.parse_args()
im = Image.open(a.inp).convert("RGB"); W, H = im.size; s = W / a.pt_width
SS = 4                                                              # supersample the masks for smooth edges
mask = Image.new("L", (W * SS, H * SS), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * SS - 1, H * SS - 1), radius=int(55 * s * SS), fill=255)
mask = mask.resize((W, H), Image.LANCZOS)
screen = im.copy(); d = ImageDraw.Draw(screen)
iw, ih, top = 126 * s, 37 * s, 11 * s
isl = Image.new("L", (W * SS, H * SS), 0)
ImageDraw.Draw(isl).rounded_rectangle(((W - iw) / 2 * SS, top * SS, (W + iw) / 2 * SS, (top + ih) * SS), radius=int(ih / 2 * SS), fill=255)
isl = isl.resize((W, H), Image.LANCZOS)
screen.paste((0, 0, 0), (0, 0, W, H), isl)
m = int(a.margin * s / 3) if a.margin else 0
out = Image.new("RGB", (W + 2 * m, H + 2 * m), a.bg); out.paste(screen, (m, m), mask)
out.save(a.out); print("framed", a.out, out.size)
