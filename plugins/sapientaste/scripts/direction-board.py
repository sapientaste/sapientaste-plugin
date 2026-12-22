#!/usr/bin/env python3
"""Sapientaste direction board — show 2–4 directions or ideas as ONE picture, in seconds, before anything is built.

  python3 direction-board.py board.json [out.png]

board.json:
{
  "app": "Waymark", "screen": "Home",
  "directions": [
    { "name": "A · Postcard", "feel": "photo-led, calm",
      "colors": { "page": "#FFFFFF", "ink": "#111111", "text2": "#5F5F5F", "card": "#F5F5F5",
                  "button": "#202020", "onButton": "#FFFFFF", "accent": null },
      "swatches": [ ["#202020", "button", "a travel app"], ["photos", "the photos carry the colour", ""] ],
      "blocks": [ {"title": "Lisbon", "action": "+"}, {"sub": "In 12 days · 3–8 Dec"},
                  {"photo": 220, "label": "Day 1 · Sat", "img": "/path/hero.jpg"},
                  {"heading": "Day 1 · 3 stops", "link": "See day"},
                  {"strip": 3, "captions": ["Alfama 9:30", "Tram 28 11:15", "Miradouro 16:40"], "imgs": []},
                  {"heading": "Bookings"}, {"rows": [["Flight TP 1361", "Sat 07:05"], ["Hotel", "5 nights"]]} ] }
  ]
}
Blocks (top to bottom): title (+ action), sub, photo (height, label, img), heading (+ link), strip (n, captions, imgs),
rows ([[left, right]…]), timeline ([[time, place, note]…]), map (height; draws a route in the accent), card (height),
chips ([…]), button (label; only on screens with one main action — never on Home/list/settings), gap (pt).
Free drawing: "art": "<svg elements>" (or "art": "idea-a.svg", a path next to board.json) on a direction draws your own
SVG in the 402 × 874 frame, clipped to the phone, under the blocks. Use it when the blocks cannot show the layout
(full-bleed picture, floating card, badge, object). Give ids a prefix per idea (a-, b-, c-); "clock": "#FFFFFF" sets the
status-bar colour over dark art.
The app that already exists (T1): the board reads .sapientaste/keep.json (keep_check.py). On an existing app every
direction keeps the app's own theme, page and main colour, or the board is refused with the question to ask first.
Every kept feature is TAGGED on the thing that draws it: in `art`, data-keep="price scale" on its element or group; in
`blocks`, "keep": "price scale" on the block; the tab bar = "navigation"; several in one = "a|b". `screen` names the Keep
list screen. A direction that moves or drops a feature lists it in "asks": ["spread"]: the board prints "Needs your yes"
under that frame. A missing tag refuses the board (Dec 2026: an agent forgot the tab bar in one frame and said it was there).
No keep.json yet → the board is refused until you run `keep_check.py init` (existing app) or `keep_check.py new` (new app).
Every colour you draw must have a source (what the person asked, their references, or a named reference app) — never
a model default (terracotta/rust on cream, purple, pink, a colour argued from the app's name).
Writes an SVG next to the PNG; the PNG is made with macOS Quick Look (qlmanage). Standard library only.
"""
import base64, html, json, mimetypes, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keep_check

W, H, R = 402, 874, 44            # phone frame in points
M = 24                             # side margin
FONT = "-apple-system, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif"


def esc(s): return html.escape(str(s))


def img_href(path):
    if not path or not os.path.exists(path): return None
    mt = mimetypes.guess_type(path)[0] or "image/jpeg"
    # embed a ≤ 400 px copy (sips is built into macOS): full-size shots made an 11.7 MB SVG that Quick Look hung on
    small = os.path.join(tempfile.gettempdir(), "sapientaste-board-" + str(abs(hash(os.path.abspath(path)))) + ".png")
    r = subprocess.run(["sips", "-Z", "400", "-s", "format", "png", path, "--out", small], capture_output=True)
    if r.returncode == 0 and os.path.exists(small):
        path, mt = small, "image/png"
    return f"data:{mt};base64," + base64.b64encode(open(path, "rb").read()).decode()


def text(x, y, s, size, color, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}">{esc(s)}</text>')


def photo(x, y, w, h, r, href, fill, cid):
    if href:
        return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
                f'<image href="{href}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})"/>')
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def art_svg(d, base, idx):
    s = d.get("art") or ""
    if s and "<" not in s:
        s = open(os.path.join(base, s), encoding="utf-8").read()
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", s, flags=re.S).strip()
    if not s: return ""
    return (f'<clipPath id="art{idx}"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><g clip-path="url(#art{idx})">{s}</g>'
            f'<rect width="{W}" height="{H}" rx="{R}" fill="none" stroke="#C8C8C8" stroke-width="2"/>')


def phone(d, ox, oy, idx, base="."):
    c = {"page": "#FFFFFF", "ink": "#111111", "text2": "#5F5F5F", "card": "#F5F5F5", "hair": "#DDDDDD",
         "button": "#202020", "onButton": "#FFFFFF", "accent": None}
    c.update({k: v for k, v in (d.get("colors") or {}).items() if v is not None or k == "accent"})
    acc = c.get("accent") or c["ink"]
    out = [f'<g transform="translate({ox},{oy})">', f'<rect width="{W}" height="{H}" rx="{R}" fill="{c["page"]}" stroke="#C8C8C8" stroke-width="2"/>',
           art_svg(d, base, idx), text(32, 34, "9:41", 15, d.get("clock") or c["ink"], 600)]
    y, n = 64, 0
    for b in d.get("blocks", []):
        n += 1; cid = f"c{idx}_{n}"
        if "title" in b:
            out.append(text(M, y + 30, b["title"], 32, c["ink"], 500))
            if b.get("action"):
                out.append(f'<circle cx="{W - M - 22}" cy="{y + 20}" r="22" fill="{c["card"]}"/>' + text(W - M - 22, y + 28, b["action"], 22, c["ink"], 500, "middle"))
            y += 44
        elif "sub" in b:
            out.append(text(M, y + 16, b["sub"], 15, c["text2"])); y += 32
        elif "photo" in b:
            h = int(b["photo"]); out.append(photo(M, y, W - 2 * M, h, 16, img_href(b.get("img")), c["card"], cid))
            if b.get("label"):
                lw = 14 + 7.6 * len(b["label"])
                out.append(f'<rect x="{M + 14}" y="{y + h - 44}" width="{lw}" height="30" rx="15" fill="{c["page"]}"/>' + text(M + 14 + lw / 2, y + h - 24, b["label"], 14, c["ink"], 500, "middle"))
            y += h + 24
        elif "heading" in b:
            out.append(text(M, y + 20, b["heading"], 20, c["ink"]))
            if b.get("link"): out.append(text(W - M, y + 20, b["link"], 15, c["text2"], 500, "end"))
            y += 36
        elif "strip" in b:
            k = int(b["strip"]); g = 12; s = (W - 2 * M - g * (k - 1)) / k; imgs = b.get("imgs") or []; caps = b.get("captions") or []
            for i in range(k):
                x = M + i * (s + g); out.append(photo(x, y, s, s, 12, img_href(imgs[i] if i < len(imgs) else None), c["card"], f"{cid}_{i}"))
                if i < len(caps):
                    parts = str(caps[i]).rsplit(" ", 1)
                    out.append(text(x, y + s + 20, parts[0], 14, c["ink"], 500))
                    if len(parts) > 1: out.append(text(x, y + s + 38, parts[1], 13, c["text2"]))
            y += s + 56
        elif "rows" in b:
            for i, (l, r) in enumerate(b["rows"]):
                if b.get("highlight") == i: out.append(f'<rect x="{M - 10}" y="{y + 6}" width="{W - 2 * M + 20}" height="46" rx="12" fill="{c.get("highlight") or c["card"]}"/>')
                elif i: out.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="1" fill="{c["hair"]}"/>')
                out.append(text(M, y + 34, l, 16, c["ink"]) + text(W - M, y + 34, r, 13, c["text2"], 400, "end")); y += 56
        elif "timeline" in b:
            for i, row in enumerate(b["timeline"]):
                t, p, note = (list(row) + ["", "", ""])[:3]
                out.append(text(M, y + 22, t, 16, c["ink"], 600) + text(M + 64, y + 22, p, 16, c["ink"], 500))
                if note: out.append(text(M + 64, y + 42, note, 13, acc if c.get("accent") else c["text2"]))
                y += 62
        elif "map" in b:
            h = int(b["map"]); out.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="{h}" rx="16" fill="{c["card"]}"/>')
            pts = [(M + 40, y + h - 40), (M + 120, y + h * 0.45), (M + 220, y + h * 0.65), (W - M - 40, y + 40)]
            out.append(f'<polyline points="{" ".join(f"{px},{py}" for px, py in pts)}" fill="none" stroke="{acc}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
            out += [f'<circle cx="{px}" cy="{py}" r="8" fill="{c["page"]}" stroke="{acc}" stroke-width="3"/>' for px, py in pts]
            y += h + 24
        elif "card" in b:
            h = int(b["card"]); out.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="{h}" rx="16" fill="{c["card"]}"/>'); y += h + 16
        elif "chips" in b:
            x = M
            for ch in b["chips"]:
                w = 36 + 8 * len(ch); out.append(f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="20" fill="{c["card"]}"/>' + text(x + w / 2, y + 26, ch, 15, c["ink"], 600, "middle")); x += w + 8
            y += 56
        elif "button" in b:
            out.append(f'<rect x="20" y="{H - 96}" width="{W - 40}" height="52" rx="26" fill="{c["button"]}"/>' + text(W / 2, H - 64, b["button"], 17, c["onButton"], 600, "middle"))
        elif "gap" in b:
            y += int(b["gap"])
    out.append("</g>")
    return "".join(out)


DRAWS = {"text", "rect", "circle", "ellipse", "path", "line", "polyline", "polygon", "image", "use"}


def drawn(d, base):
    """names of the kept features this direction really draws (a tag on an empty group does not count)"""
    import xml.etree.ElementTree as ET
    names = [n for b in d.get("blocks", []) for n in keep_check.split(b.get("keep"))]
    s = art_svg(d, base, 0)
    if s:
        try:
            root = ET.fromstring('<svg xmlns:xlink="http://www.w3.org/1999/xlink">' + s + "</svg>")
        except ET.ParseError as e:
            sys.exit(f"BOARD REFUSED: the art of {d['name']} is not valid SVG ({e}).")
        for el in root.iter():
            if el.get("data-keep") and any(x.tag.rsplit("}", 1)[-1] in DRAWS for x in el.iter()):
                names += keep_check.split(el.get("data-keep"))
    return {keep_check.norm(n) for n in names}


def feature_gate(k, dirs, base, screen):
    sc = keep_check.norm(screen)
    name = next((n for n in k.get("screens") or {} if sc and (keep_check.norm(n) in sc or sc in keep_check.norm(n))), None)
    if not screen:
        sys.exit(f'BOARD REFUSED: name the screen ("screen" in board.json). Keep list: {", ".join(k.get("screens") or {})}.')
    if not name:
        print(f'note: "{screen}" is not on the Keep list ({", ".join(k.get("screens") or {})}): drawn as a new screen, features not checked.')
        return
    want = [f for f in k["screens"][name] if keep_check.allowed(k, f"feature:{name}/{f}") is None]
    if [n for n in k.get("nav") or [] if not keep_check.norm(n).startswith("none")] and keep_check.allowed(k, "nav") is None:
        want.append("navigation")
    bad = []
    for d in dirs:
        have = drawn(d, base) | {keep_check.norm(a) for a in d.get("asks") or []}
        gone = [f for f in want if keep_check.norm(f) not in have]
        if gone:
            bad.append(f"{d['name']}: not drawn: " + " · ".join(gone))
    if bad:
        sys.exit("BOARD REFUSED: features of the app are missing.\n  - " + "\n  - ".join(bad) +
                 '\nDraw each one and tag it (data-keep="<name>" in art, "keep" on a block), or, when the idea is to move or drop it, '
                 'list it in that direction\'s "asks".')


def keep_gate(dirs, base):
    """T1: an existing app is never drawn in another theme, page or main colour without the person's yes."""
    path, k = keep_check.find(base, os.getcwd())
    if not k:
        sys.exit("BOARD REFUSED: say first whether this app already exists.\n"
                 "  It has screens, a theme file, a site or a screenshot of its own → keep_check.py init … (its look and features)\n"
                 "  It is a brand-new app → keep_check.py new --app \"<name>\"")
    if not keep_check.existing(k):
        return None
    bad = []
    for d in dirs:
        c = d.get("colors") or {}
        page = c.get("page") or "#FFFFFF"          # the frame's default page is white: that is a colour choice too
        pr = keep_check.page_problem(k, page)
        if pr:
            bad.append(f"{d['name']}: {pr}")
        # the accent and button carry the app's main colour; a neutral button (black / white) is not a new brand colour
        for role in ("accent", "button"):
            v = c.get(role)
            if v and keep_check.HEX.match(v) and keep_check.hue(v)[0] >= 0.04 and not keep_check.in_brand(k, v):
                bad.append(f"{d['name']}: {role} {v} is not one of the app's colours. " + (keep_check.primary_problem(k, v) or ""))
    if bad:
        sys.exit(f"BOARD REFUSED: it changes the brand on the Keep list ({path}) and the person has not said yes.\n  - "
                 + "\n  - ".join(bad) + "\nDraw it in the app's own colours, or ask, then record the answer with `keep_check.py allow`.")
    return k


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if len(sys.argv) > 1 else 2)
    spec = json.load(open(sys.argv[1])); dirs = spec["directions"][:4]; base = os.path.dirname(os.path.abspath(sys.argv[1]))
    png = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(sys.argv[1])[0] + ".png"
    keep = keep_gate(dirs, base)
    if keep:
        feature_gate(keep, dirs, base, str(spec.get("screen") or ""))
        for d in dirs:
            if d.get("asks"):
                a = ", ".join(d["asks"])
                d["swatches"] = list(d.get("swatches", [])) + [["", "Needs your yes: " + (a if len(a) < 40 else f"moves {len(d['asks'])} features"), ""]]
    G, top = 48, 96; sw_h = 34 * max(len(d.get("swatches", [])) for d in dirs) + 24
    BW, BH = len(dirs) * W + (len(dirs) + 1) * G, top + H + sw_h + 24
    SQ = max(BW, BH); dx, dy = (SQ - BW) / 2, (SQ - BH) / 2      # Quick Look renders a square: centre the board in one
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SQ}" height="{SQ}" viewBox="0 0 {SQ} {SQ}">', f'<rect width="{SQ}" height="{SQ}" fill="#EDEDED"/>',
             f'<g transform="translate({dx},{dy})">']
    for i, d in enumerate(dirs):
        x = G + i * (W + G)
        parts.append(text(x, 44, d["name"], 30, "#111111", 700) + text(x, 74, d.get("feel", ""), 17, "#555555"))
        parts.append(phone(d, x, top, i, base))
        for j, sw in enumerate(d.get("swatches", [])):
            hexv, role, src = (list(sw) + ["", "", ""])[:3]; y = top + H + 22 + j * 34
            label = f"{hexv}  {role}" + (f" ({src})" if src else "") if hexv.startswith("#") else role
            if hexv.startswith("#"): parts.append(f'<rect x="{x}" y="{y}" width="24" height="24" rx="6" fill="{hexv}" stroke="#BBBBBB"/>')
            parts.append(text(x + 34, y + 18, label, 16, "#333333"))
    parts.append("</g></svg>")
    svg = os.path.splitext(png)[0] + ".svg"; open(svg, "w").write("".join(parts))
    tmp = tempfile.mkdtemp(); scale = 2 if SQ <= 2000 else 1      # 2x: words stay readable when the person zooms in
    try:
        r = subprocess.run(["qlmanage", "-t", "-s", str(int(SQ * scale)), "-o", tmp, svg], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        r = subprocess.CompletedProcess([], 1)
    made = os.path.join(tmp, os.path.basename(svg) + ".png")
    if r.returncode == 0 and os.path.exists(made):
        # crop the square back to the board, so the frames fill the picture the person sees
        subprocess.run(["sips", "-c", str(int(BH * scale)), str(int(BW * scale)), made], capture_output=True)
        # free drawings (`art`) can paint any page: measure each finished frame before the picture may be shown
        if keep:
            for i, d in enumerate(dirs):
                x0, y0 = (G + i * (W + G)) * scale, top * scale
                pg = keep_check.measure(made, box=(x0 + 8, y0 + 8, x0 + W * scale - 8, y0 + H * scale - 8))[0][0]
                pr = None if keep_check.in_brand(keep, pg) else keep_check.page_problem(keep, pg)
                if pr:
                    sys.exit(f"BOARD REFUSED: {d['name']} is drawn on another background: {pr}")
        shutil.move(made, png); print(png)
    else:
        print(svg + "  (no PNG: qlmanage unavailable — open the SVG in any viewer)")


if __name__ == "__main__":
    main()
