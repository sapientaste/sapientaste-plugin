#!/usr/bin/env python3
"""Sapientaste · make a finished picture ready for its place: is it really transparent, clean it, trim the empty margin.

  python3 trim_art.py <picture.png> [more.png ...]

Image tools leave colour hidden under the clear parts (a viewer that ignores transparency shows a grey or white
background that is not there) and a wide empty margin (the art then looks too small). This clears both, in place.
It never guesses a cut-out: a picture with no transparency is left as it is and reported.
"""
import sys
try:
    from PIL import Image
except ImportError:
    import os
    venv = os.path.expanduser("~/.sapientaste/venv/bin/python")
    if os.path.exists(venv) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(venv))):
        os.execv(venv, [venv, *sys.argv])
    sys.exit("needs Pillow: run it with ~/.sapientaste/venv/bin/python, or pip install pillow")

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)
bad = 0
for f in sys.argv[1:]:
    im = Image.open(f)
    art = im.convert("RGBA")
    a = art.getchannel("A").point(lambda v: v if v > 7 else 0)      # 1 to 7 of 255 is dust nobody sees
    clear = a.histogram()[0] / (art.width * art.height)
    box = a.getbbox()
    if clear < 0.02 or not box:
        bad += 1
        print(f"NOT TRANSPARENT  {f}: left as it is. Ask the tool again for a transparent background PNG, or cut it out (assets skill, step 4).")
        continue
    clean = Image.new("RGBA", art.size, (255, 255, 255, 0))
    clean.paste(art, (0, 0), a.point(lambda v: 255 if v else 0))
    touch = [n for n, hit in zip(("left", "top", "right", "bottom"), (box[0] == 0, box[1] == 0, box[2] == art.width, box[3] == art.height)) if hit]
    clean.crop(box).save(f)
    print(f"OK  {f}: transparent ({clear:.0%} clear), {art.width}x{art.height} trimmed to {box[2]-box[0]}x{box[3]-box[1]}"
          + (f". LOOK: the art touches the {' and '.join(touch)} edge, is it cut off?" if touch else ""))
sys.exit(1 if bad else 0)
