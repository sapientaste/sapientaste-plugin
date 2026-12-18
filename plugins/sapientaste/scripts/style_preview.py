#!/usr/bin/env python3
"""Sapientaste · draw visual-style previews in code (the route that always works — no image tool, no key, no network).

  python3 style_preview.py --palette "#016DF4,#FEB502,#111111,#FFFFFF" [--styles all|flat,mascot,...]
                           --subject "what the app is about, e.g. order organic groceries" [--out previews/]
Writes one SVG per style (400 × 400) in the app's palette: palette[0] = art hue, [1] = second hue, [2] = ink, [3] = page.
--subject is REQUIRED in practice: the drawing comes from its words (groceries → a shopping bag + an apple, sleep → a moon
+ a pillow, budget → a wallet + a coin …). Every style draws the SAME subject so the person compares styles, not objects.
Words with no drawing fall back to a plain parcel and the script says so — then pass a concrete noun ("apple", "bag").
Never sparkles, stars or glints (taste: they read as AI decoration).
Styles (each a different, real direction — not 6 shades of one idea):
  flat     the subject as flat shapes on a soft ground, no outlines, one shade tone per shape
  mascot   the subject itself turned into a soft character: white eyes, a smile, 2 pt ink limbs, no shadow
  clay     the subject as a 3D-ish object with shading and a soft contact shadow (rendered look)
  line     single-colour line art, 2.5 pt strokes, no fills, one small accent in the art hue, lots of air
  sticker  the subject cut out with a white sticker outline on a tinted card
  block    a flat colour-block hero with a curved bottom edge and the subject breaking through it
Then: style_board.py previews/*.svg → one picture to pick from.
"""
import argparse, os, re, sys

ap = argparse.ArgumentParser(description="Draw 6 visual-style previews of the app's subject, in its palette.")
ap.add_argument("--palette", required=True, help="art,second,ink,page hexes")
ap.add_argument("--styles", default="all")
ap.add_argument("--subject", default="", help="what the app / the slot is about; the drawing is built from these words")
ap.add_argument("--out", default="previews")
a = ap.parse_args()
P = [c.strip() for c in a.palette.split(",")]
while len(P) < 4:
    P.append(["#016DF4", "#FEB502", "#111111", "#FFFFFF"][len(P)])
art, second, ink, page = P[:4]


def shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 0:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)


# ── objects, drawn in a 200 × 200 box. Each part: (svg tag + geometry, role)
#    role: body (main fill) · detail (second tone) · accent (the second hue / the line-art accent) · line (a stroke)
#    "face" = where a mascot's eyes go.
LEAF = "M0 0 Q14 -16 30 -14 Q28 4 10 10 Q2 10 0 0Z"


def leaf_at(x, y, s=1.0):
    return f'<path transform="translate({x} {y}) scale({s})" d="{LEAF}"/>'


OBJ = {
    "bag": dict(face=(100, 130), parts=[
        ('<path d="M74 72 V58 Q74 34 100 34 Q126 34 126 58 V72"/>', "line"),
        ('<path d="M46 72 H154 L164 182 Q165 192 155 192 H45 Q35 192 36 182Z"/>', "body"),
        ('<rect x="70" y="112" width="60" height="44" rx="10"/>', "detail"),
        (leaf_at(88, 136, 0.8), "accent")]),
    "apple": dict(face=(100, 128), parts=[
        ('<path d="M100 58 Q96 40 104 30"/>', "line"),
        ('<path d="M100 66 Q122 50 146 64 Q172 84 162 128 Q150 178 120 184 Q108 186 100 180 Q92 186 80 184 Q50 178 38 128 Q28 84 54 64 Q78 50 100 66Z"/>', "body"),
        ('<path d="M58 96 Q60 80 74 74"/>', "line"),
        (leaf_at(104, 48, 1.1), "accent")]),
    "carrot": dict(face=(100, 104), parts=[
        ('<path d="M70 70 Q100 56 130 70 L104 188 Q100 196 96 188Z"/>', "body"),
        ('<path d="M84 100 H98 M90 130 H104 M94 160 H102"/>', "line"),
        ('<path d="M100 66 Q86 40 78 30 M100 66 Q100 38 104 26 M100 66 Q116 42 126 34"/>', "accent")]),
    "basket": dict(face=(100, 140), parts=[
        ('<path d="M56 96 Q56 40 100 40 Q144 40 144 96"/>', "line"),
        ('<path d="M30 96 H170 L156 184 Q154 192 146 192 H54 Q46 192 44 184Z"/>', "body"),
        ('<rect x="24" y="88" width="152" height="18" rx="9"/>', "detail"),
        ('<path d="M76 120 L80 172 M100 120 V172 M124 120 L120 172"/>', "line")]),
    "cart": dict(face=(108, 110), parts=[
        ('<path d="M20 44 H44 L64 146 H160"/>', "line"),
        ('<path d="M50 70 H178 L164 130 H62Z"/>', "body"),
        ('<circle cx="76" cy="170" r="14"/>', "detail"), ('<circle cx="148" cy="170" r="14"/>', "detail"),
        (leaf_at(140, 56, 1.0), "accent")]),
    "bread": dict(face=(100, 120), parts=[
        ('<path d="M30 120 Q30 64 100 64 Q170 64 170 120 Q170 176 100 176 Q30 176 30 120Z"/>', "body"),
        ('<path d="M70 92 L84 108 M96 88 L110 104 M122 92 L136 108"/>', "line"),
        ('<ellipse cx="100" cy="154" rx="50" ry="10"/>', "detail")]),
    "leaf": dict(face=(96, 112), parts=[
        ('<path d="M40 168 Q36 70 150 36 Q176 130 72 170 Q56 176 40 168Z"/>', "body"),
        ('<path d="M44 166 Q92 110 142 50"/>', "line"),
        ('<path d="M40 168 L28 188"/>', "line")]),
    "plant": dict(face=(100, 160), parts=[
        ('<path d="M100 120 Q60 110 50 64 Q92 64 100 120 Q108 64 150 64 Q140 110 100 120Z"/>', "accent"),
        ('<path d="M100 120 V136"/>', "line"),
        ('<path d="M58 136 H142 L132 192 H68Z"/>', "body"),
        ('<rect x="52" y="130" width="96" height="16" rx="8"/>', "detail")]),
    "book": dict(face=(112, 100), parts=[
        ('<rect x="50" y="34" width="112" height="140" rx="10"/>', "body"),
        ('<rect x="50" y="34" width="22" height="140" rx="10"/>', "detail"),
        ('<path d="M92 70 H144 M92 92 H134"/>', "line"),
        ('<path d="M56 174 V192 L66 184 L76 192 V174"/>', "accent")]),
    "wallet": dict(face=(92, 124), parts=[
        ('<rect x="30" y="66" width="140" height="110" rx="18"/>', "body"),
        ('<path d="M30 92 Q30 66 56 66 H144 Q170 66 170 92"/>', "detail"),
        ('<rect x="120" y="106" width="56" height="36" rx="12"/>', "detail"),
        ('<circle cx="140" cy="44" r="20"/>', "accent")]),
    "coin": dict(face=(100, 100), parts=[
        ('<circle cx="100" cy="104" r="68"/>', "body"),
        ('<circle cx="100" cy="104" r="50"/>', "detail"),
        ('<path d="M100 78 V130 M86 90 H108 Q118 90 118 100 Q118 108 108 108 H92 Q82 108 82 118 Q82 126 92 126 H114"/>', "line")]),
    "heart": dict(face=(100, 100), parts=[
        ('<path d="M100 178 Q30 130 30 84 Q30 46 66 46 Q88 46 100 68 Q112 46 134 46 Q170 46 170 84 Q170 130 100 178Z"/>', "body"),
        ('<path d="M56 106 H80 L90 86 L104 124 L114 106 H144"/>', "accent")]),
    "moon": dict(face=(84, 104), parts=[
        ('<path d="M124 36 Q60 44 56 108 Q60 170 126 176 Q84 150 84 106 Q84 62 124 36Z"/>', "body"),
        ('<path d="M112 130 Q112 112 130 112 Q136 98 152 102 Q168 104 168 120 Q182 122 182 136 Q182 150 166 150 H126 Q112 150 112 136Z"/>', "detail")]),
    "pillow": dict(face=(100, 112), parts=[
        ('<path d="M36 74 Q100 60 164 74 Q176 112 164 150 Q100 164 36 150 Q24 112 36 74Z"/>', "body"),
        ('<path d="M60 112 Q100 104 140 112"/>', "line")]),
    "cup": dict(face=(90, 128), parts=[
        ('<path d="M84 34 Q74 46 84 58 M108 34 Q98 46 108 58"/>', "line"),
        ('<path d="M146 98 Q176 98 176 124 Q176 150 146 150"/>', "line"),
        ('<path d="M38 76 H150 V150 Q150 186 114 186 H74 Q38 186 38 150Z"/>', "body"),
        ('<rect x="38" y="76" width="112" height="18" rx="6"/>', "detail")]),
    "dumbbell": dict(face=(100, 100), parts=[
        ('<rect x="62" y="92" width="76" height="16" rx="8"/>', "detail"),
        ('<rect x="30" y="58" width="34" height="84" rx="12"/>', "body"),
        ('<rect x="136" y="58" width="34" height="84" rx="12"/>', "body"),
        ('<rect x="14" y="76" width="18" height="48" rx="8"/>', "accent"),
        ('<rect x="168" y="76" width="18" height="48" rx="8"/>', "accent")]),
    "chat": dict(face=(100, 96), parts=[
        ('<path d="M36 50 H164 Q180 50 180 66 V128 Q180 144 164 144 H86 L54 172 V144 H36 Q20 144 20 128 V66 Q20 50 36 50Z"/>', "body"),
        ('<circle cx="70" cy="98" r="8"/>', "accent"), ('<circle cx="100" cy="98" r="8"/>', "accent"),
        ('<circle cx="130" cy="98" r="8"/>', "accent")]),
    "calendar": dict(face=(100, 130), parts=[
        ('<rect x="34" y="48" width="132" height="134" rx="18"/>', "body"),
        ('<path d="M34 66 Q34 48 52 48 H148 Q166 48 166 66 V88 H34Z"/>', "detail"),
        ('<path d="M66 34 V60 M134 34 V60"/>', "line"),
        ('<path d="M74 134 L94 154 L130 112"/>', "accent")]),
    "music": dict(face=(76, 150), parts=[
        ('<path d="M84 150 V50 L156 36 V132"/>', "line"),
        ('<ellipse cx="66" cy="152" rx="26" ry="20"/>', "body"), ('<ellipse cx="138" cy="136" rx="26" ry="20"/>', "body"),
        ('<path d="M84 64 L156 50 V70 L84 84Z"/>', "accent")]),
    "camera": dict(face=(100, 124), parts=[
        ('<path d="M30 70 H66 L78 50 H122 L134 70 H170 Q182 70 182 82 V168 Q182 180 170 180 H30 Q18 180 18 168 V82 Q18 70 30 70Z"/>', "body"),
        ('<circle cx="100" cy="124" r="36"/>', "detail"), ('<circle cx="100" cy="124" r="18"/>', "accent")]),
    "paw": dict(face=(100, 140), parts=[
        ('<path d="M100 104 Q140 104 150 146 Q156 176 128 176 Q114 176 100 168 Q86 176 72 176 Q44 176 50 146 Q60 104 100 104Z"/>', "body"),
        ('<ellipse cx="56" cy="92" rx="16" ry="22"/>', "detail"), ('<ellipse cx="86" cy="62" rx="16" ry="22"/>', "detail"),
        ('<ellipse cx="114" cy="62" rx="16" ry="22"/>', "detail"), ('<ellipse cx="144" cy="92" rx="16" ry="22"/>', "detail")]),
    "plane": dict(face=(104, 92), parts=[
        ('<path d="M24 110 L176 52 Q190 48 186 62 L128 172 L106 122Z"/>', "body"),
        ('<path d="M106 122 L186 56 L76 128Z"/>', "detail"),
        ('<path d="M20 150 Q60 150 76 128"/>', "accent")]),
    "house": dict(face=(100, 136), parts=[
        ('<path d="M100 30 L180 98 H160 V184 H40 V98 H20Z"/>', "body"),
        ('<rect x="84" y="128" width="32" height="56" rx="6"/>', "detail"),
        ('<rect x="126" y="40" width="18" height="34" rx="4"/>', "accent")]),
    "parcel": dict(face=(100, 120), parts=[
        ('<path d="M30 70 L100 40 L170 70 V160 L100 190 L30 160Z"/>', "body"),
        ('<path d="M30 70 L100 100 L170 70 L100 40Z"/>', "detail"),
        ('<path d="M100 100 V190 M65 55 L135 85"/>', "line")]),
}
WORDS = [  # (word stems, [main object, second object])
    (("grocer", "supermarket", "pantry", "larder"), ["bag", "apple"]),
    (("shop", "store", "market", "retail"), ["bag", "parcel"]),
    (("cart", "checkout"), ["cart", "bag"]), (("basket",), ["basket", "apple"]),
    (("fruit", "apple", "organic", "fresh", "produce"), ["apple", "leaf"]),
    (("vegetable", "veg", "carrot", "salad"), ["carrot", "leaf"]),
    (("bread", "bake", "bakery", "food", "recipe", "cook", "meal", "kitchen"), ["bread", "cup"]),
    (("plant", "garden", "flower"), ["plant", "leaf"]), (("leaf", "eco", "green", "nature"), ["leaf", "plant"]),
    (("book", "read", "library", "study", "learn", "note", "journal", "write"), ["book", "cup"]),
    (("budget", "money", "finance", "bank", "spend", "expense", "wallet", "pay", "saving", "invest"), ["wallet", "coin"]),
    (("coin", "crypto", "cash"), ["coin", "wallet"]),
    (("health", "heart", "care", "medical", "doctor", "wellness"), ["heart", "leaf"]),
    (("sleep", "bed", "night", "dream", "rest", "nap"), ["moon", "pillow"]),
    (("coffee", "tea", "cafe", "drink"), ["cup", "bread"]),
    (("fitness", "gym", "workout", "train", "exercise", "sport"), ["dumbbell", "heart"]),
    (("chat", "message", "social", "friend", "talk", "date", "dating"), ["chat", "heart"]),
    (("habit", "calendar", "plan", "schedule", "task", "todo", "routine", "goal"), ["calendar", "leaf"]),
    (("music", "song", "audio", "podcast", "listen"), ["music", "heart"]),
    (("photo", "camera", "picture", "video"), ["camera", "heart"]),
    (("pet", "dog", "cat", "vet", "puppy"), ["paw", "heart"]),
    (("travel", "flight", "trip", "plane", "holiday"), ["plane", "parcel"]),
    (("home", "house", "rent", "property", "real"), ["house", "plant"]),
    (("parcel", "box", "package", "ship"), ["parcel", "bag"]),
]


def pick(subject):
    words = re.findall(r"[a-z]+", subject.lower()); found = []
    for stems, objs in WORDS:          # list order = priority: the most specific subject wins
        if any(w.startswith(st) for w in words for st in stems):
            for o in objs:
                if o not in found:
                    found.append(o)
    return found[:2], bool(found)


objs, matched = pick(a.subject)
if not matched:
    objs = ["parcel"]
main, extra = objs[0], (objs[1] if len(objs) > 1 else None)


def draw(name, x, y, size, mode, rot=0):
    """mode: flat | clay | line | sticker | mascot. Returns an svg <g> with the object in a size × size box at (x, y)."""
    sc = size / 200; o = OBJ[name]; out = []
    t = f'translate({x} {y}) scale({sc:.3f})' + (f' rotate({rot} 100 100)' if rot else "")
    ns = 'vector-effect="non-scaling-stroke"'
    def fill_for(role):
        return {"body": "url(#clay)" if mode == "clay" else art, "detail": shade(art, .5) if mode != "clay" else "url(#clay2)",
                "accent": second}[role]
    if mode == "sticker":   # white outline first, then the object
        for el, role in o["parts"]:
            out.append(el.replace("<path", f'<path fill="#FFFFFF" stroke="#FFFFFF" stroke-width="18" stroke-linejoin="round" {ns}', 1)
                       .replace("<rect", f'<rect fill="#FFFFFF" stroke="#FFFFFF" stroke-width="18" {ns}', 1)
                       .replace("<circle", f'<circle fill="#FFFFFF" stroke="#FFFFFF" stroke-width="18" {ns}', 1)
                       .replace("<ellipse", f'<ellipse fill="#FFFFFF" stroke="#FFFFFF" stroke-width="18" {ns}', 1))
    for el, role in o["parts"]:
        if mode == "mascot" and role in ("detail", "accent"):   # a clean face: the character is the plain shape
            continue
        tag = re.match(r"<(\w+)", el).group(1)
        if mode == "line":
            col = art if role == "accent" else ink
            attrs = f'fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" {ns}'
        elif role == "line":
            attrs = f'fill="none" stroke="{shade(art, -.35) if mode != "mascot" else ink}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" {ns}'
        elif role == "accent" and "Q" in el and "Z" not in el and tag == "path":   # an open accent path = a stroke
            attrs = f'fill="none" stroke="{second}" stroke-width="7" stroke-linecap="round" {ns}'
        else:
            attrs = f'fill="{fill_for(role)}"'
        out.append(el.replace(f"<{tag}", f"<{tag} {attrs}", 1))
    if mode == "mascot":    # the subject becomes the character
        fx, fy = o["face"]
        out.append(f'<circle cx="{fx - 18}" cy="{fy}" r="12" fill="#FFFFFF"/><circle cx="{fx - 16}" cy="{fy + 1}" r="6" fill="{ink}"/>'
                   f'<circle cx="{fx + 18}" cy="{fy}" r="12" fill="#FFFFFF"/><circle cx="{fx + 20}" cy="{fy + 1}" r="6" fill="{ink}"/>'
                   f'<path d="M{fx - 12} {fy + 22} Q{fx} {fy + 34} {fx + 12} {fy + 22}" fill="none" stroke="{ink}" '
                   f'stroke-width="5" stroke-linecap="round" {ns}/>')
    return f'<g transform="{t}">' + "".join(out) + "</g>"


def svg(body, bg=page, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">'
            f'{defs}<rect width="400" height="400" fill="{bg}"/>{body}</svg>')


def second_obj(mode, x=262, y=236, size=96):
    return draw(extra, x, y, size, mode) if extra else ""


S = {}
S["flat"] = svg(f'''
<path d="M0 300 Q110 236 220 284 T400 266 V400 H0Z" fill="{shade(second, .55)}"/>
<path d="M0 334 Q140 284 260 324 T400 314 V400 H0Z" fill="{shade(second, .3)}"/>
{draw(main, 70, 96, 210, "flat")}{second_obj("flat")}''')
S["mascot"] = svg(f'''
<path d="M120 300 L106 350 M200 300 L214 350" stroke="{ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M90 214 Q60 196 52 160 M290 214 Q326 200 338 168" stroke="{ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
{draw(main, 70, 86, 240, "mascot")}''')
S["clay"] = svg(f'''
<ellipse cx="190" cy="326" rx="112" ry="16" fill="#000" opacity=".12" filter="url(#b)"/>
{draw(main, 84, 92, 220, "clay")}''', defs=f'''<defs>
<radialGradient id="clay" cx="38%" cy="30%" r="75%"><stop offset="0" stop-color="{shade(art, .45)}"/>
<stop offset=".55" stop-color="{art}"/><stop offset="1" stop-color="{shade(art, -.35)}"/></radialGradient>
<radialGradient id="clay2" cx="38%" cy="30%" r="70%"><stop offset="0" stop-color="{shade(art, .8)}"/>
<stop offset="1" stop-color="{shade(art, .35)}"/></radialGradient>
<filter id="b"><feGaussianBlur stdDeviation="10"/></filter></defs>''')
S["line"] = svg(f'''
{draw(main, 92, 92, 200, "line")}{second_obj("line", 270, 220, 84)}
<path d="M70 322 Q200 346 330 322" fill="none" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>''')
S["sticker"] = svg(f'''
<rect x="40" y="40" width="320" height="320" rx="36" fill="{shade(second, .82)}"/>
{draw(main, 96, 92, 210, "sticker", rot=-8)}''')
S["block"] = svg(f'''
<path d="M0 0 H400 V210 Q200 280 0 210Z" fill="{art}"/>
{draw(main, 110, 110, 180, "sticker")}
<rect x="120" y="328" width="160" height="14" rx="7" fill="{shade(ink, .7)}"/>
<rect x="148" y="352" width="104" height="10" rx="5" fill="{shade(ink, .8)}"/>''')

want = list(S) if a.styles == "all" else [s.strip() for s in a.styles.split(",")]
bad = [k for k in want if k not in S]
if bad:
    sys.exit(f"unknown style(s): {', '.join(bad)} — choose from {', '.join(S)}")
os.makedirs(a.out, exist_ok=True)
for k in want:
    open(os.path.join(a.out, f"{k}.svg"), "w").write(S[k])
if not matched:
    print(f"note: no drawing for subject {a.subject!r} — drew a plain parcel. Pass a concrete noun (apple, bag, wallet, "
          f"moon, cup, book, plant …) with --subject.", file=sys.stderr)
print(f"subject: {main}" + (f" + {extra}" if extra else ""), file=sys.stderr)
print(" ".join(os.path.join(a.out, f"{k}.svg") for k in want))
