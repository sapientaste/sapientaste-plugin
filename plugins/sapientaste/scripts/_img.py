"""Sapientaste · tiny image loader shared by colour_check.py and visual_check.py.

load_rgb(path, width=None, box=None) -> (w, h, rows)   rows = list of h lists of w (r, g, b) int tuples
  box   = (x0, y0, x1, y1) crop in the image's own pixels (applied first)
  width = resize the (cropped) image to this width, keeping the aspect (Pillow LANCZOS; the stdlib path averages)
Uses Pillow when it is importable. Without it, a stdlib-only PNG reader (zlib + struct) runs instead, so the checks
still work on a fresh Mac with no venv: 8- and 16-bit PNGs, grey / RGB / palette / alpha, not interlaced.
It is slower (≈ 2–6 s for a full iPhone screenshot) but gives the same kind of numbers.
"""
import struct, zlib

try:
    from PIL import Image as _PIL
except Exception:  # noqa: BLE001 — any import problem means: use the stdlib reader
    _PIL = None
HAVE_PIL = _PIL is not None


def _paeth(a, b, c):
    p = a + b - c; pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)


def _png(path):
    d = open(path, "rb").read()
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"{path}: not a PNG (without Pillow only PNG screenshots can be read — export as PNG, or run "
                         "setup-visuals.sh --commands for the venv)")
    i, idat, plte, trns = 8, [], None, None
    while i < len(d):
        n, = struct.unpack(">I", d[i:i + 4]); t = d[i + 4:i + 8]; body = d[i + 8:i + 8 + n]
        if t == b"IHDR":
            w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", body)
        elif t == b"PLTE":
            plte = body
        elif t == b"tRNS":
            trns = body
        elif t == b"IDAT":
            idat.append(body)
        elif t == b"IEND":
            break
        i += 12 + n
    if inter:
        raise SystemExit(f"{path}: interlaced PNG — re-save it without interlacing or install Pillow")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    if depth < 8 and ctype != 3 and ctype != 0:
        raise SystemExit(f"{path}: {depth}-bit PNG not supported without Pillow")
    raw = zlib.decompress(b"".join(idat))
    bpp_bits = ch * depth; stride = (w * bpp_bits + 7) // 8; bpp = max(1, bpp_bits // 8)
    prev = bytearray(stride); rows = []; pos = 0
    for _ in range(h):
        f = raw[pos]; cur = bytearray(raw[pos + 1:pos + 1 + stride]); pos += 1 + stride
        if f == 1:
            for x in range(bpp, stride):
                cur[x] = (cur[x] + cur[x - bpp]) & 255
        elif f == 2:
            cur = bytearray((a + b) & 255 for a, b in zip(cur, prev))
        elif f == 3:
            for x in range(stride):
                cur[x] = (cur[x] + ((cur[x - bpp] if x >= bpp else 0) + prev[x]) // 2) & 255
        elif f == 4:
            for x in range(stride):
                a = cur[x - bpp] if x >= bpp else 0; c = prev[x - bpp] if x >= bpp else 0
                cur[x] = (cur[x] + _paeth(a, prev[x], c)) & 255
        rows.append(cur); prev = cur
    out = []
    for r in rows:
        if depth == 16:
            r = r[0::2]
        if depth < 8:  # low-bit grey or palette: unpack the bits
            per = 8 // depth; mask = (1 << depth) - 1
            r = [(r[x // per] >> (8 - depth * (x % per + 1))) & mask for x in range(w)]
            if ctype == 0:
                r = [v * 255 // mask for v in r]
        if ctype == 0:
            px = [(v, v, v) for v in r[:w]]
        elif ctype == 4:
            px = [(r[k], r[k], r[k], r[k + 1]) for k in range(0, 2 * w, 2)]
        elif ctype == 2:
            px = list(zip(r[0:3 * w:3], r[1:3 * w:3], r[2:3 * w:3]))
        elif ctype == 6:
            px = list(zip(r[0:4 * w:4], r[1:4 * w:4], r[2:4 * w:4], r[3:4 * w:4]))
        else:
            pal = [tuple(plte[k:k + 3]) for k in range(0, len(plte), 3)]
            al = list(trns or b"") + [255] * 256
            px = [pal[v] + (al[v],) for v in r[:w]]
        if px and len(px[0]) == 4:  # flatten alpha onto white, like a screenshot viewer would
            px = [p[:3] if p[3] == 255 else tuple((v * p[3] + 255 * (255 - p[3])) // 255 for v in p[:3]) for p in px]
        out.append(px)
    return w, h, out


def _resize(w, h, rows, nw):
    """area-average down-scale (the stdlib stand-in for LANCZOS); up-scaling uses nearest."""
    nh = max(1, round(h * nw / w)); sx, sy = w / nw, h / nh; res = []
    for j in range(nh):
        y0, y1 = int(j * sy), max(int(j * sy) + 1, int((j + 1) * sy))
        band = rows[y0:min(y1, h)]; line = []
        for i in range(nw):
            x0, x1 = int(i * sx), max(int(i * sx) + 1, int((i + 1) * sx))
            r = g = b = n = 0
            for row in band:
                for p in row[x0:min(x1, w)]:
                    r += p[0]; g += p[1]; b += p[2]; n += 1
            line.append((round(r / n), round(g / n), round(b / n)))
        res.append(line)
    return nw, nh, res


def load_rgb(path, width=None, box=None):
    if HAVE_PIL:
        im = _PIL.open(path).convert("RGB")
        if box:
            im = im.crop(tuple(int(v) for v in box))
        if width and im.width != width:
            im = im.resize((width, max(1, round(im.height * width / im.width))), _PIL.LANCZOS)
        w, h = im.size; flat = list(im.getdata())
        return w, h, [flat[y * w:(y + 1) * w] for y in range(h)]
    w, h, rows = _png(path)
    if box:
        x0, y0, x1, y1 = (int(v) for v in box)
        rows = [r[x0:x1] for r in rows[y0:y1]]; w, h = x1 - x0, y1 - y0
    if width and w != width:
        w, h, rows = _resize(w, h, rows, width)
    return w, h, rows


BLANK = ("nothing is drawn yet: only the page colour and the clock. Wait until the first screen is there, LOOK at the picture, "
         "take it again. If it lasts longer than a blink it is the launch screen: give that the app's own page colour.")


def blank(path):
    """True when a screenshot was taken before the app drew anything (the clock and the home bar do not count)."""
    w, h, rows = load_rgb(path, width=200)
    cells = [rows[y][x] for y in range(int(h * 0.085), int(h * 0.955)) for x in range(int(w * 0.12), int(w * 0.82))]
    n = {}
    for c in cells:
        k = tuple(v // 6 for v in c); n[k] = n.get(k, 0) + 1
    top = max(n, key=n.get); page = tuple(v * 6 + 3 for v in top)
    return sum(1 for c in cells if sum(abs(p - q) for p, q in zip(c, page)) > 40) < 10


def find_profile(*starts):
    """walk up from each start (a file or folder) to the nearest .sapientaste/profile.md; return its text or ''."""
    import os
    seen = set()
    for s in starts:
        if not s:
            continue
        d = os.path.abspath(s)
        if not os.path.isdir(d):
            d = os.path.dirname(d)
        while d not in seen:
            seen.add(d)
            p = os.path.join(d, ".sapientaste", "profile.md")
            if os.path.isfile(p):
                try:
                    return p, open(p, encoding="utf-8").read()
                except OSError:
                    return p, ""
            nd = os.path.dirname(d)
            if nd == d:
                break
            d = nd
    return None, ""
