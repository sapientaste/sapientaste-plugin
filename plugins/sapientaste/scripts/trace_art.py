#!/usr/bin/env python3
"""Sapientaste · trace a generated illustration (ChatGPT, Higgsfield, Magnific …) into a clean, ANIMATABLE SVG.

  python trace_art.py in.png out.svg [--cutout] [--colors 8] [--detail normal|fine|bold] [--name mascot]
                      [--tracer auto|vtracer|potrace]

1. --cutout lifts the subject off its background on-device (Apple Vision, ~/.sapientaste/bin/vision_mask).
2. Snaps the art to N flat colours (generated art has noise and gradients that make messy paths).
3. Traces with VTracer in stacked layers, one <g id="<name>-c<k>"> per colour, so each colour region can be animated
   (parts that move separately — eyes, arms, coins — can then be pulled into their own groups).
   VTracer runs in a child process: when it fails or crashes (it segfaults on Python 3.14+), the trace falls back to
   potrace automatically, one stacked layer per colour (crisp for one-colour line art; many-colour art is coarser than
   vtracer, so fix the venv: setup-visuals.sh --commands). --tracer potrace forces potrace.
4. Cleans with SVGO but KEEPS ids (needed for animation).
5. Proves it: renders the SVG back at the original size and prints mean / edge error (0–255 levels) and the share of
   visibly-off pixels. Good: mean < 6, edge < 14, off < 3 %. Worse → raise --colors or --detail fine.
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
name = opt("--name", "art"); ncol = int(opt("--colors", "8")); detail = opt("--detail", "normal")
tracer = opt("--tracer", "auto")

img = Image.open(src).convert("RGBA")
if "--cutout" in args:
    m = tempfile.mktemp(suffix=".png")
    subprocess.run([VISION, src, m], check=True, capture_output=True)
    alpha = Image.open(m).convert("L").resize(img.size, Image.LANCZOS)
    img.putalpha(alpha)
a = np.asarray(img)
# 2. flat colours: median-cut quantise the opaque pixels, keep alpha crisp (no grey halos)
rgb = Image.fromarray(a[..., :3])
if "--smooth" in args:                         # only for noisy photos / grain; it erases thin line art
    rgb = rgb.filter(ImageFilter.MedianFilter(3))
# palette: median cut, plus the darkest ink kept as its own colour (outlines are few pixels but carry the drawing)
q = rgb.quantize(colors=ncol, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
pal = np.array(q.getpalette()[:ncol * 3]).reshape(-1, 3)
lum = np.asarray(rgb.convert("L")).astype(float)
ink = lum < 70
if ink.sum() > 30 and pal.astype(float).dot([.299, .587, .114]).min() > 70:
    dark = np.asarray(rgb)[ink].mean(0).astype(int)
    pal = np.vstack([pal[:-1], dark])
    pimg = Image.new("P", (1, 1)); pimg.putpalette(pal.flatten().tolist() + [0] * (768 - pal.size))
    q = rgb.quantize(palette=pimg, dither=Image.Dither.NONE)
# true colours: each palette entry becomes the MEDIAN of the original pixels it stands for (no averaged, faded tones)
idx = np.asarray(q); src_rgb = np.asarray(rgb)
pal2 = np.array(q.getpalette()[:768]).reshape(-1, 3)
for k in np.unique(idx):
    sel = src_rgb[idx == k]
    if len(sel):
        pal2[k] = np.median(sel, axis=0)
q.putpalette(pal2.astype(int).flatten().tolist())
q = q.convert("RGB")
alpha = (a[..., 3] > 127).astype(np.uint8) * 255
flat = np.dstack([np.asarray(q), alpha])
tmp_png = tempfile.mktemp(suffix=".png"); Image.fromarray(flat, "RGBA").save(tmp_png)

spk, corner, length = {"fine": (2, 45, 3.0), "normal": (4, 60, 4.0), "bold": (8, 75, 6.0)}[detail]
W, Hh = img.size
used, note = None, None


def run_vtracer():
    """VTracer in a child process: a crash (segfault) can't take this script down with it."""
    raw = tempfile.mktemp(suffix=".svg")
    code = ("import sys, vtracer; vtracer.convert_image_to_svg_py(sys.argv[1], sys.argv[2], colormode='color', "
            "hierarchical='stacked', mode='spline', filter_speckle=%d, color_precision=8, layer_difference=16, "
            "corner_threshold=%d, length_threshold=%s, splice_threshold=45, path_precision=2)" % (spk, corner, length))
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
clean = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}">\n'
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
print(json.dumps({"svg": out, "tracer": used, **({"note": note} if note else {}), "groups": len(order), "paths": len(paths), "kb": round(os.path.getsize(out) / 1024, 1),
                  "mean_error": round(float(d[opaque].mean()), 2) if opaque.any() else None,
                  "edge_error": round(float(d[edges & opaque].mean()), 2) if (edges & opaque).any() else None,
                  "off_pct": round(float((d[opaque] > 24).mean() * 100), 2) if opaque.any() else None,
                  "ids": [f"{name}-c{k + 1}" for k in range(len(order))][:12]}))
