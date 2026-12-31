#!/usr/bin/env python3
"""Sapientaste · trace a generated illustration (ChatGPT, Higgsfield, Magnific …) into a clean, ANIMATABLE SVG.

  python trace_art.py in.png out.svg [--cutout] [--colors 12] [--detail normal|fine|bold] [--name mascot]
                      [--tracer auto|vtracer|potrace]

1. --cutout lifts the subject off its background on-device (Apple Vision, ~/.sapientaste/bin/vision_mask).
2. Snaps the art to flat colours: as many as it really has, small ones too (a thin line, an eye). --colors N forces a number.
3. Traces with VTracer in stacked layers, one <g id="<name>-c<k>"> per colour, so each colour region can be animated
   (parts that move separately — eyes, arms, coins — can then be pulled into their own groups).
   VTracer runs in a child process: when it fails or crashes (it segfaults on Python 3.14+), the trace falls back to
   potrace automatically, one stacked layer per colour (crisp for one-colour line art; many-colour art is coarser than
   vtracer, so fix the venv: setup-visuals.sh --commands). --tracer potrace forces potrace.
4. Cleans with SVGO but KEEPS ids (needed for animation).
5. Proves it: renders the SVG back at the original size and prints mean / edge error (0–255 levels) and the share of
   visibly-off pixels. "use" is the verdict: svg (mean < 6, edge < 18, off < 5 %), or png when the picture has more
   detail than flat shapes can hold. Then ship the PNG, never a worse copy.
Run `sh setup-visuals.sh --check` first; tools live in ~/.sapientaste (override with SAPIENTASTE_PY / _SVGO / _VISION).
"""
import json, os, re, shutil, subprocess, sys, tempfile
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
from PIL import Image, ImageFilter

H = os.path.expanduser("~/.sapientaste")
SVGO = os.environ.get("SAPIENTASTE_SVGO") or next((p for p in (f"{H}/node/node_modules/.bin/svgo", shutil.which("svgo") or "")
                                                     if p and os.path.exists(p)), "")
POTRACE = os.environ.get("SAPIENTASTE_POTRACE") or shutil.which("potrace") or next(
    (p for p in ("/opt/homebrew/bin/potrace", "/usr/local/bin/potrace") if os.path.exists(p)), "")
VISION = os.environ.get("SAPIENTASTE_VISION", f"{H}/bin/vision_mask")
args = sys.argv[1:]
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
_pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
if "-h" in args or "--help" in args or len(_pos) < 2:
    print(__doc__); sys.exit(0 if ("-h" in args or "--help" in args) else 2)
src, out = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))][:2]
name = opt("--name", "art"); ncol = int(opt("--colors", "0")); detail = opt("--detail", "normal")
tracer = opt("--tracer", "auto")

img = Image.open(src).convert("RGBA")
if "--cutout" in args:
    m = tempfile.mktemp(suffix=".png")
    subprocess.run([VISION, src, m], check=True, capture_output=True)
    alpha = Image.open(m).convert("L").resize(img.size, Image.LANCZOS)
    img.putalpha(alpha)
a = np.asarray(img)
# 2. flat colours. A colour earns its place by being different, not by covering much: a thin black line or an orange eye is a
#    few pixels and carries the drawing (2026-12-31: a cut by area turned black lines blue and orange eyes red).
rgb = Image.fromarray(a[..., :3])
if "--smooth" in args:                         # only for noisy photos / grain; it erases thin line art
    rgb = rgb.filter(ImageFilter.MedianFilter(3))


def lab(c):
    """sRGB 0-255 → OKLab, so that distance means what an eye sees."""
    c = np.asarray(c, float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = np.cbrt(c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]]))
    return m @ np.array([[.2104542553, 1.9779984951, .0259040371], [.793617785, -2.428592205, .7827717662], [-.0040720468, .4505937099, -.808675766]])


def near(px, pal):
    """The closest palette colour of every pixel, in slices so a big picture does not fill the memory."""
    out = np.empty(len(px), np.int32); d = np.empty(len(px))
    for i in range(0, len(px), 200_000):
        q = ((px[i:i + 200_000, None] - pal[None]) ** 2).sum(2); out[i:i + 200_000] = q.argmin(1); d[i:i + 200_000] = q.min(1)
    return out, np.sqrt(d)


solid = a[..., 3] > 200
src = np.asarray(rgb).astype(np.int16)
# sure pixels = inside one colour; the 1-2 px where two colours mix would only add muddy in-between colours
flatpx = np.ones(solid.shape, bool)
for ax in (0, 1):
    step = np.abs(np.diff(src, axis=ax)).max(2) > 14
    pad = [(0, 0), (0, 0)]; pad[ax] = (1, 0); flatpx &= ~np.pad(step, pad); pad[ax] = (0, 1); flatpx &= ~np.pad(step, pad)
sure = src[solid & flatpx]
if len(sure) < 200: sure = src[solid] if solid.any() else src.reshape(-1, 3)
key = (sure >> 3) @ np.array([1024, 32, 1]); bins, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
mean = np.stack([np.bincount(inv.reshape(-1), sure[:, k]) / cnt for k in range(3)], 1)
real = cnt >= max(6, len(sure) * .00012); mean, cnt = mean[real], cnt[real]; L = lab(mean)
pick, gap = [int(cnt.argmax())], np.sqrt(((L - L[cnt.argmax()]) ** 2).sum(1))
while len(pick) < min(ncol or 24, len(L)):
    if not ncol and len(pick) >= 6 and (gap * (gap > .055)).max() == 0: break        # auto: stop when nothing clearly different is left
    k = int((gap * np.minimum(cnt / len(sure), .02) ** .18).argmax()); pick.append(k); gap = np.minimum(gap, np.sqrt(((L - L[k]) ** 2).sum(1)))
cen = L[pick]
for _ in range(12):
    who, _d = near(L, cen); cen = np.stack([np.average(L[who == k], 0, cnt[who == k]) if (who == k).any() else cen[k] for k in range(len(cen))])
who, _d = near(lab(sure), cen)
pal = np.array([np.median(sure[who == k], 0) if (who == k).any() else mean[pick[k]] for k in range(len(cen))]).round().astype(int)   # true colours, never averaged tones
# a small picture is traced on a larger copy: smooth edges, and a 2 px line keeps its width. A margin keeps the outline off the border.
W, Hh = img.size
up = max(1, min(4, round(3000 / max(W, Hh)))); PAD = 8
big = Image.new("RGBA", (W * up + 2 * PAD, Hh * up + 2 * PAD))
prem = a.astype(float); prem[..., :3] *= prem[..., 3:] / 255                         # colour hidden under clear pixels must not bleed into the edge
ch = [np.asarray(Image.fromarray(prem[..., k].astype(np.float32)).resize((W * up, Hh * up), Image.BICUBIC)) for k in range(4)]
al = np.clip(ch[3], 0, 255); full = np.clip(np.dstack(ch[:3]) * 255 / np.maximum(al, 1)[..., None], 0, 255)
on = al > 127
idx = np.zeros(on.shape, np.uint8); idx[on] = near(lab(full[on]), lab(pal))[0]
q = Image.fromarray(idx)
if up > 1: q = q.filter(ImageFilter.ModeFilter(3))                                  # the mixed rim pixels join a neighbour
flat = np.dstack([pal[np.asarray(q)].astype(np.uint8), on.astype(np.uint8) * 255])
big.paste(Image.fromarray(flat, "RGBA"), (PAD, PAD))
tmp_png = tempfile.mktemp(suffix=".png"); big.save(tmp_png)

spk, corner, length = {"fine": (2, 45, 3.0), "normal": (4, 60, 4.0), "bold": (8, 75, 6.0)}[detail]
if up > 1: spk = spk * up * up // 2
used, note = None, None


def run_vtracer():
    """VTracer in a child process: a crash (segfault) can't take this script down with it."""
    raw = tempfile.mktemp(suffix=".svg")
    code = ("import sys, vtracer; vtracer.convert_image_to_svg_py(sys.argv[1], sys.argv[2], colormode='color', "
            "hierarchical='stacked', mode='spline', filter_speckle=%d, color_precision=8, layer_difference=16, "
            "corner_threshold=%d, length_threshold=%s, splice_threshold=45, path_precision=0)" % (spk, corner, length))
    try:
        r = subprocess.run([sys.executable, "-c", code, tmp_png, raw], capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None, "vtracer timed out"
    if r.returncode != 0 or not os.path.exists(raw) or "<path" not in open(raw).read():
        why = "crashed (segfault)" if r.returncode in (-11, 139) else f"failed (exit {r.returncode}: {r.stderr.strip()[-160:]})"
        return None, f"vtracer {why}"
    svg = open(raw).read(); groups = []   # (colour, [paths], transform) — a new group each time the colour changes
    for p in re.findall(r'<path[^>]*/>', svg):
        f = re.search(r'fill="([^"]+)"', p); c = f.group(1) if f else "none"
        if not groups or groups[-1][0] != c:
            groups.append((c, [], None))
        groups[-1][1].append(p)
    return groups, None


def run_potrace():
    """potrace, one layer per flat colour (largest first, so small details sit on top)."""
    if not POTRACE:
        return None, "potrace not installed (brew install potrace)"
    fl = np.asarray(Image.open(tmp_png).convert("RGBA")); op = fl[..., 3] > 127
    cols, inv = np.unique(fl[..., :3][op].reshape(-1, 3), axis=0, return_inverse=True)
    counts = np.bincount(inv.reshape(-1), minlength=len(cols))
    groups, tdir = [], tempfile.mkdtemp()
    keep = [k for k in np.argsort(-counts) if counts[k] >= max(20, spk * 4)]
    lab = np.full(fl.shape[:2], -1); lab[op] = inv.reshape(-1)
    rank = np.full(len(cols) + 1, -1); rank[keep] = np.arange(len(keep))
    rk = np.where(lab >= 0, rank[lab], -1)
    for n_, k in enumerate(keep):
        # stacked like vtracer: each layer also covers every layer drawn above it, so no seams show between colours
        mask = rk >= n_
        pbm = os.path.join(tdir, f"m{k}.pbm"); out_svg = os.path.join(tdir, f"m{k}.svg")
        Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).convert("1").save(pbm)
        r = subprocess.run([POTRACE, "-s", "-t", str(spk), "-a", str(round(corner / 60, 2)), "-O", "0.4", pbm, "-o", out_svg],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, f"potrace failed: {r.stderr.strip()[-160:]}"
        body = open(out_svg).read()
        tr = re.search(r'<g transform="([^"]+)"', body); paths = re.findall(r'<path[^>]*/>', body, re.S)
        if paths:
            groups.append(("#%02x%02x%02x" % tuple(int(v) for v in cols[k]), [" ".join(p.split()) for p in paths],
                           tr.group(1) if tr else None))
    shutil.rmtree(tdir, ignore_errors=True)
    if not groups:
        return None, "potrace found nothing to trace"
    real = [c for c in counts if c >= 0.005 * counts.sum()]
    return groups, None if len(real) <= 2 else f"{len(real)} colours traced with potrace (stacked layers); for many-colour art vtracer is finer: fix it with setup-visuals.sh --commands"


groups = None
if tracer in ("auto", "vtracer"):
    groups, why = run_vtracer(); used = "vtracer"
    if groups is None:
        note = why
        if tracer == "vtracer":
            sys.exit(f"{why}. Run: sh setup-visuals.sh --check (the venv must be on Python 3.12/3.13).")
if groups is None:
    groups, why = run_potrace(); used = "potrace"
    if groups is None:
        sys.exit((note + "; " if note else "") + why)
    if why:
        note = (note + "; " if note else "") + why
paths = [p for _, ps, _ in groups for p in ps]

# 3. one group per colour, ids for animation
body = "\n".join(f'  <g id="{name}-c{k + 1}" data-color="{c}"' + (f' transform="{t}" fill="{c}"' if t else "") + '>\n    '
                 + "\n    ".join(ps) + "\n  </g>" for k, (c, ps, t) in enumerate(groups))
order = groups
clean = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{PAD} {PAD} {W * up} {Hh * up}" width="{W}" height="{Hh}">\n'
         f'<g id="{name}">\n{body}\n</g>\n</svg>\n')
open(out, "w").write(clean)

# 4. SVGO, keeping ids
if SVGO and os.path.exists(SVGO):
    cfg = tempfile.mktemp(suffix=".mjs")
    open(cfg, "w").write("export default { multipass: true, plugins: [{ name: 'preset-default', params: { overrides: "
                         "{ cleanupIds: false, collapseGroups: false, mergePaths: false } } }] };")
    subprocess.run([SVGO, out, "-o", out, "--config", cfg], capture_output=True)

# 5. prove it
import io
try:
    import resvg_py
    png = bytes(resvg_py.svg_to_bytes(svg_string=open(out).read(), width=W, height=Hh))
except Exception:  # noqa: BLE001 — no resvg-py: use the resvg command line
    rp = tempfile.mktemp(suffix=".png")
    subprocess.run([shutil.which("resvg") or "resvg", "-w", str(W), "-h", str(Hh), out, rp], check=True, capture_output=True)
    png = open(rp, "rb").read()
r = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")).astype(float)
o = a.astype(float)
def on_white(x): return x[..., :3] * (x[..., 3:] / 255) + 255 * (1 - x[..., 3:] / 255)
d = np.abs(on_white(r) - on_white(o)).mean(2)
opaque = a[..., 3] > 127
edges = np.asarray(Image.fromarray(opaque.astype(np.uint8) * 255).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))) > 0
err = [round(float(v), 2) for v in (d[opaque].mean(), d[edges & opaque].mean(), (d[opaque] > 24).mean() * 100)] if opaque.any() else [0, 0, 0]
use = "svg" if err[0] < 6 and (err[1] < 18 or "--cutout" in args) and err[2] < 5 else "png: it has texture, soft shading or hair-thin strands that flat shapes lose. Keep the PNG; moving parts move as their own PNG pieces"
print(json.dumps({"use": use, "svg": out, "tracer": used, **({"note": note} if note else {}), "groups": len(order), "paths": len(paths), "kb": round(os.path.getsize(out) / 1024, 1),
                  "mean_error": round(float(d[opaque].mean()), 2) if opaque.any() else None,
                  "edge_error": round(float(d[edges & opaque].mean()), 2) if (edges & opaque).any() else None,
                  "off_pct": round(float((d[opaque] > 24).mean() * 100), 2) if opaque.any() else None,
                  "ids": [f"{name}-c{k + 1}" for k in range(len(order))][:12]}))
