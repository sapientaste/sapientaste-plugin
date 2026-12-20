#!/usr/bin/env python3
"""Sapientaste · put 3–6 visual-style options on ONE picture to pick from (numbered, labelled, real colours).

  python style_board.py out.png opt1.svg opt2.png ... [--labels "Flat scene,Mascot,..."] [--title "Pageturn · pick a visual style"]
SVGs are rendered (resvg); PNG / JPG / WebP are used as they are. Tiles 360 × 360 with the number and label under each.
Show the board, ask "Which style? (1–N) — Save this style", then run save_style.py with the pick.
"""
import io, os, sys
try:  # needs numpy + Pillow: use the Sapientaste venv when the system Python lacks them
    import numpy, PIL  # noqa: F401
except ImportError:
    import os as _o, sys as _s
    _v = _o.path.expanduser("~/.sapientaste/venv/bin/python")
    if _o.path.exists(_v) and _o.path.realpath(_s.prefix) != _o.path.realpath(_o.path.dirname(_o.path.dirname(_v))):
        _o.execv(_v, [_v] + _s.argv)
    _s.exit("Needs numpy + Pillow. Run: sh \"$CLAUDE_PLUGIN_ROOT/scripts/setup-visuals.sh\" --check, show the person "
            "what is missing, and on their yes give them the commands --commands prints (one Python venv in ~/.sapientaste). Then run this again.")
from PIL import Image, ImageDraw, ImageFont

if any(a in ("-h", "--help") for a in sys.argv[1:]) or len(sys.argv) < 3:
    print(__doc__); sys.exit(0 if len(sys.argv) > 1 else 2)
args = sys.argv[1:]
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
files = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
out, srcs = files[0], files[1:]
labels = (opt("--labels") or "").split(",") if opt("--labels") else [os.path.splitext(os.path.basename(s))[0] for s in srcs]
title = opt("--title", "Pick a visual style")


def load(p):
    if p.lower().endswith(".svg"):
        import resvg_py
        png = bytes(resvg_py.svg_to_bytes(svg_string=open(p).read(), width=720, height=720))
        return Image.open(io.BytesIO(png)).convert("RGB")
    return Image.open(p).convert("RGB")


def font(sz):
    for f in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


T, PAD, LAB = 360, 28, 64
cols = 3 if len(srcs) > 4 else len(srcs)
rows = (len(srcs) + cols - 1) // cols
W = PAD + cols * (T + PAD); H = 90 + rows * (T + LAB + PAD) + PAD
board = Image.new("RGB", (W, H), "#FFFFFF"); d = ImageDraw.Draw(board)
d.text((PAD, 30), title, fill="#111111", font=font(34))
for i, s in enumerate(srcs):
    im = load(s); im.thumbnail((T, T))
    x = PAD + (i % cols) * (T + PAD); y = 90 + (i // cols) * (T + LAB + PAD)
    tile = Image.new("RGB", (T, T), "#F4F4F4"); tile.paste(im, ((T - im.width) // 2, (T - im.height) // 2))
    mask = Image.new("L", (T, T), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, T - 1, T - 1), 28, fill=255)
    board.paste(tile, (x, y), mask)
    d.ellipse((x + 14, y + 14, x + 58, y + 58), fill="#111111")
    d.text((x + 36, y + 36), str(i + 1), fill="#FFFFFF", font=font(24), anchor="mm")
    d.text((x + 4, y + T + 16), labels[i] if i < len(labels) else "", fill="#111111", font=font(24))
board.save(out)
print(out)
