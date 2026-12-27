#!/usr/bin/env python3
"""Sapientaste · make a finished picture ready for its place: is it really transparent, clean it, trim the empty margin.

  python3 trim_art.py <picture.png> [more.png ...]
  python3 trim_art.py --cut-white [--holes] <picture.png> [more.png ...]   your tool cannot make transparent pictures: ask it for a
      plain pure white background, then this takes the white away from the outside in. White left between leaves or in a
      handle? It says so: add --holes (not when the thing itself has pure white parts or white highlights).

Image tools leave colour hidden under the clear parts (a viewer that ignores transparency shows a grey or white
background that is not there) and a wide empty margin (the art then looks too small). This clears both, in place.
Without --cut-white it never guesses a cut-out: a picture with no transparency is left as it is and reported.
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


def cut_white(im, holes):
    """The white around the thing becomes clear, with soft edges and no white rim. Returns the picture and the white areas left inside."""
    from PIL import ImageChops, ImageDraw, ImageFilter
    rgb = im.convert("RGB"); w, h = rgb.size
    white = min(255, max(min(rgb.getpixel(c)) for c in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))))
    if white < 235:
        return None, 0
    r, g, b = rgb.split(); low = ImageChops.darker(ImageChops.darker(r, g), b)          # near white = every channel high
    flat = Image.new("L", (w + 2, h + 2), 255); flat.paste(low.point(lambda v: 255 if v >= white - 5 else 0), (1, 1))
    ImageDraw.floodfill(flat, (0, 0), 128); left = 0; px = flat.load()
    for y in range(1, h + 1, 3):                                                        # white the outside could not reach
        for x in range(1, w + 1, 3):
            if px[x, y] == 255:
                before = flat.histogram()[64]; ImageDraw.floodfill(flat, (x, y), 64); px = flat.load()
                size = flat.histogram()[64] - before
                if size > w * h * 0.0004: left += 1
                if holes and size > w * h * 0.00002: ImageDraw.floodfill(flat, (x, y), 128); px = flat.load()   # small leaf holes too
    out = flat.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 128 else 0)
    # almost white, not background: a speck of picture noise goes, a petal or a pot's rim (one big patch) stays
    o = out.load(); data = low.tobytes(); todo = {k for k, v in enumerate(data) if white - 25 <= v < white and not o[k % w, k // w]}; keep = set()
    while todo:
        patch, stack, touches = [], [todo.pop()], False
        while stack:
            k = stack.pop(); patch.append(k); x, y = k % w, k // w
            for q, inside in ((k - 1, x > 0), (k + 1, x < w - 1), (k - w, y > 0), (k + w, y < h - 1)):
                if not inside: continue
                if q in todo: todo.discard(q); stack.append(q)
                elif o[q % w, q // w]: touches = True
        bright = sum(data[k] >= white - 9 for k in patch) / len(patch)
        if len(patch) > w * h * 0.0004 and bright < 0.25: keep.update(patch)            # measured: noise is under 200 px and brighter, a petal 7,000
        elif touches or (holes and len(patch) > 11 and bright >= 0.25):
            for k in patch:
                if data[k] >= white - 14: o[k % w, k // w] = 255
    near = ImageChops.subtract(out.filter(ImageFilter.MaxFilter(5)), out)               # the 2 px where thing and white mix
    core = ImageChops.invert(ImageChops.lighter(out, near)).load()                      # surely the thing
    alpha = ImageChops.invert(out); a, n, c, was = alpha.load(), near.load(), rgb.load(), im.convert("RGB").load(); dark = low.load()
    ring = sorted(((x, y) for x in range(-4, 5) for y in range(-4, 5) if x or y), key=lambda p: p[0] ** 2 + p[1] ** 2)
    for y in range(h):
        for x in range(w):
            if n[x, y] and y * w + x not in keep:
                spots = [(x + dx, y + dy) for dx, dy in ring if 0 <= x + dx < w and 0 <= y + dy < h]
                own = next((p for p in spots if core[p] and dark[p] < white - 14 or p[1] * w + p[0] in keep), None)   # its own colour = the nearest sure pixel
                if own is None: own = min(spots, key=lambda p: dark[p])                  # a thin tip has none: the darkest one
                best = min(dark[own], dark[x, y]); k = 0.0 if best >= white - 5 else min(1.0, (white - dark[x, y]) / (white - best))
                a[x, y] = round(255 * k)
                if k < 0.95: c[x, y] = was[own]
    rgb = rgb.convert("RGBA"); rgb.putalpha(alpha)
    return rgb, 0 if holes else left


cut, holes = "--cut-white" in sys.argv, "--holes" in sys.argv
sys.argv = [x for x in sys.argv if x not in ("--cut-white", "--holes")]
bad = 0
for f in sys.argv[1:]:
    im = Image.open(f)
    art = im.convert("RGBA")
    inside = 0
    if cut and art.getchannel("A").getextrema()[0] > 250:
        done, inside = cut_white(art, holes)
        if done is None:
            bad += 1; print(f"NOT WHITE  {f}: its corners are not plain white. Ask the tool again: plain pure white background, no shadow, no ground."); continue
        art = done
    a = art.getchannel("A").point(lambda v: v if v > 7 else 0)      # 1 to 7 of 255 is dust nobody sees
    clear = a.histogram()[0] / (art.width * art.height)
    box = a.getbbox()
    if clear < 0.02 or not box:
        bad += 1
        print(f"NOT TRANSPARENT  {f}: left as it is. Ask the tool again for a transparent background PNG. It cannot? Ask for a plain pure white background and run this with --cut-white.")
        continue
    clean = Image.new("RGBA", art.size, (255, 255, 255, 0))
    clean.paste(art, (0, 0), a.point(lambda v: 255 if v else 0))
    touch = [n for n, hit in zip(("left", "top", "right", "bottom"), (box[0] == 0, box[1] == 0, box[2] == art.width, box[3] == art.height)) if hit]
    if inside: im.save(f.rsplit('.', 1)[0] + '-original.png')
    clean.crop(box).save(f)
    print(f"OK  {f}: transparent ({clear:.0%} clear), {art.width}x{art.height} trimmed to {box[2]-box[0]}x{box[3]-box[1]}"
          + (f". LOOK: the art touches the {' and '.join(touch)} edge, is it cut off?" if touch else "")
          + (f". {inside} white area(s) left inside the art: background showing through (between leaves, in a handle)? Run it again on the original with --holes" if inside else ""))
sys.exit(1 if bad else 0)
