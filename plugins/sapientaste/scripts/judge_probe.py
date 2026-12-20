#!/usr/bin/env python3
"""Sapientaste · judge_probe.py — measure the things a designer judges on a phone screen capture. PASS / FAIL with numbers.

  python3 judge_probe.py <capture.png> [--before <earlier capture.png>] [--json] [--features]

Input: an UNFRAMED full-screen render or simulator shot (1179 × 2556 = 393 × 852 pt @3x; any @2x/@3x width works).
The status bar zone is the top 59 pt, the home indicator the bottom 34 pt; the tab bar is found from its labels.
Text comes from measure_screen.py (Apple Vision OCR: x, y, width, pt size, ink and fill colour of every line).

Checks (one line each: PASS / FAIL, the measured value, the rule):
  1 clutter       text items in the hero area (+ how dominant the lead is), the densest row, text lines, numbers
                  outside the hero, containers
  2 hierarchy     lead ratio (largest text ÷ next distinct size) when there is no picture hero, elements competing
                  with the lead, squint test (heavy blur: does exactly one area carry clearly the most ink?)
  3 balance       centred AND left-aligned text both above the hero
  4 template      big left-aligned lead near the top on the bare page + only a grey meta line + rows/cards, no picture
                  hero; with --before: the composition changed (block order, hero axis, hero size ± 15 %)
  5 glow / tint   a large soft tinted blob or band behind the hero text
  6 art behind    faint non-text shapes with edges under the hero text
  7 black + blue  near-black ink and the screen's saturated primary (blue) meeting in one text element
  8 small things  stray coloured dot beside a label, list rows too tight, full-width card corner radius, first title
                  jammed under the status bar
  9 me-row        "this is you" row marked with a coloured outline or a tinted row fill

Then RESULT: PASS | FAIL (any FAIL → FAIL). Exit code 1 on FAIL.
Calibrated on the 24-screen verdict set (Sapientaste/notes/judgement/verdicts.json → probe-calibration.md).
Every threshold below carries one comment line with the reason / the calibration margin.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile

try:
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
except ImportError:                                            # system python3 without numpy: re-run in a venv that has it
    for py in ("~/.sapientaste/venv/bin/python",):
        py = os.path.expanduser(py)
        if os.path.exists(py) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.expanduser("~/.sapientaste/venv")):
            os.execv(py, [py] + sys.argv)
    sys.exit("judge_probe.py needs numpy, Pillow and scipy (setup-visuals.sh --commands prints how to add them)")

HERE = os.path.dirname(os.path.abspath(__file__))
STATUS_PT, HOME_PT = 59, 34

# ---------------------------------------------------------------- thresholds (each: reason / calibration margin)
T = {
    # 1 clutter — a hero holds the lead plus ≤ 2 stat pairs (Pocket c: 6 items, good; every 8-item hero was judged cluttered)
    "hero_items_max": 7,
    # … unless the lead towers over them: ≥ 3 × the next size lets 8 items stay calm (a running app 77 pt over 21 pt stats)
    "hero_items_max_dominant": 9,
    "hero_dominant_ratio": 3.0,
    # 5+ text items side by side in one row (not one-letter day labels, not filter chips) is a dense grid (goods ≤ 3)
    "row_items_max": 4,
    # 2 hierarchy — lead ≥ 1.75 × next distinct size when no picture carries the hero (good screens ≥ 1.9, OCR size ± 10 %)
    "lead_ratio_min": 1.75,
    # squint (blur σ 16 pt, peak ÷ runner-up > 90 pt away) is REPORTED, not gating: on the 24-screen set goods span
    # 1.03–1.70 and bads 1.06–1.77, so no threshold separates them yet (revisit when the set grows)
    # 3 balance — any centred + any left-aligned line above the hero (outside the nav bar row) → mixed axes
    # 5 glow / tint — a smooth tinted region covering ≥ 25 % of the hero area (glow builds 40–70 %, clean screens 0 %)
    "tint_share_max": 0.25,
    # 6 art behind text — ≥ 3 % of the hero text boxes covered by faint edged shapes (art builds 4–9 %, every good 0 %)
    "art_share_max": 0.03,
    # 7 black + blue — both inks ≥ 12 % of one line's ink (anti-aliasing and icons stay under 5 %)
    "mix_share_min": 0.12,
    # 8 small things — list row pitch: goods go down to 52 pt (leaderboards, task rows); 48 pt read as cramped
    "row_pitch_min": 50,
    # full-width card (≥ 300 pt wide, ≥ 80 pt tall) corner radius: goods ≤ 26 pt, the "too much" card ≈ 36 pt
    "card_radius_max": 30,
    # first large title (≥ 22 pt) ink top ≥ 16 pt under the 59 pt status zone (the brief's rule; good Tally 18.7)
    "top_gap_min": 16,
    # --before: hero size may move ± 15 % before the composition counts as changed
    "before_size_tol": 0.15,
}


# ---------------------------------------------------------------- colour helpers
def to_lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def hex2rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def chroma(lab):
    return np.hypot(lab[..., 1], lab[..., 2])


def hue(lab):
    return np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360


# ---------------------------------------------------------------- OCR (measure_screen.py)
def run_measure(png):
    ms = os.path.join(HERE, "measure_screen.py")
    fd, out = tempfile.mkstemp(suffix=".json"); os.close(fd)
    try:
        subprocess.run([sys.executable, ms, png, "--json", out], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        return json.load(open(out))
    finally:
        os.unlink(out)


def real_text(t):
    """OCR also 'reads' tally marks, check circles and day-letter strips (HК HК, vv:, MTWTFS). Real text has a digit,
    or Latin letters with a vowel; Cyrillic/Greek look-alikes mixed into Latin are glyph soup."""
    if re.search(r"[Ͱ-ϿЀ-ӿ]", t) and re.search(r"[A-Za-z]", t):
        return False
    # a drawn face / glyph read as a short letter+digit token ("Y1" from a cat face, 2026-12-07): ≤ 3 characters with
    # letters that are not a unit or an ordinal is glyph soup, not text
    s = re.sub(r"\s", "", t)
    if len(s) <= 3 and re.search(r"\d", s) and re.search(r"[A-Za-z]", s):
        if re.sub(r"[\d.,:%+\-]", "", s).lower() not in {"k", "m", "h", "s", "d", "w", "x", "km", "mi", "kg", "lb", "am", "pm", "st", "nd", "rd", "th", "g", "l"}:
            return False
    return bool(re.search(r"\d", t) or re.search(r"[aeiouyAEIOUYáéíóúàèìòùâêîôûäëïöüãõÁÉÍÓÚ]", t))


def one_char(t):
    return len(re.sub(r"[\s•·.,:;!?¿¡\-–—]", "", t)) <= 1


NUM = re.compile(r"\d")


def merge_stacked(L):
    """A wrapped headline or paragraph is ONE element: OCR returns each line apart ("Charge where" / "you stop" read as
    a 1.11× hierarchy). Merge a line into the one above it when both have the same ink colour, sizes within 15 % (OCR
    ink heights jitter with ascenders/descenders), the ink gap is < 0.6 × the line's ink height, and they share a left,
    centre or right edge (± 4 pt)."""
    out = []
    for l in L:
        for p in reversed(out):
            gap = l["ink_top"] - p["ink_bottom"]
            if (p["fg"] == l["fg"] and min(p["pt"], l["pt"]) >= 0.85 * max(p["pt"], l["pt"])
                    and 0 <= gap < 0.6 * max(p["h"], l["h"], 1)
                    and (abs(p["x"] - l["x"]) <= 4 or abs(p["cx"] - l["cx"]) <= 4
                         or abs(p["x"] + p["w"] - l["x"] - l["w"]) <= 4)):
                x1 = max(p["x"] + p["w"], l["x"] + l["w"])
                p["x"] = min(p["x"], l["x"]); p["w"] = x1 - p["x"]; p["cx"] = p["x"] + p["w"] / 2
                p["ink_bottom"] = l["ink_bottom"]; p["h"] = p["ink_bottom"] - p["ink_top"]
                p["pt"] = max(p["pt"], l["pt"]); p["text"] = p["text"] + " " + l["text"]
                p["real"] = p["real"] or l["real"]; p["one"] = p["one"] and l["one"]
                break
        else:
            out.append(l)
    return out


# ---------------------------------------------------------------- measuring
class Screen:
    def __init__(self, png, m=None):
        self.png = png
        im = Image.open(png).convert("RGB")
        self.a = np.asarray(im)
        self.m = m or run_measure(png)
        self.ptw = self.m["pt_width"]
        self.S = self.a.shape[1] / self.ptw
        self.pth = int(round(self.a.shape[0] / self.S))
        self.a1 = np.asarray(im.resize((self.ptw, self.pth), Image.BOX)).astype(float)   # 1 px = 1 pt
        self.lab1 = to_lab(self.a1)
        self.bg = hex2rgb(self.m["bg"])
        self.bglab = to_lab(self.bg)
        self.dE = np.linalg.norm(self.lab1 - self.bglab, axis=-1)
        self.f = {}                                            # measured features
        self._zones(); self._text(); self._containers(); self._graphics()

    # zones: status bar, tab bar
    def _zones(self):
        L = self.m["lines"]
        low = [l for l in L if l["y"] > self.pth - 120 and l["pt"] <= 14.6 and l["y"] < self.pth - HOME_PT]
        rows = [l for l in low if sum(abs(o["y"] - l["y"]) < 8 for o in low) >= 2]
        self.tab_top = (min(l["y"] for l in rows) - 34) if rows else self.pth - 83
        # a floating tab bar's selected pill label can be larger: anything in the bottom band is tab bar
        self.top = STATUS_PT

    def _text(self):
        L = []
        for l in self.m["lines"]:
            if l["y"] < self.top - 4 or l["ink_bottom"] > self.tab_top + 6:
                continue
            l = dict(l); l["h"] = l["ink_bottom"] - l["ink_top"]; l["cx"] = l["x"] + l["w"] / 2
            l["real"] = real_text(l["text"]); l["one"] = one_char(l["text"])
            l["fgL"] = float(to_lab(hex2rgb(l["fg"]))[0])
            l["on_page"] = float(np.linalg.norm(to_lab(hex2rgb(l["bg"])) - self.bglab)) < 3
            L.append(l)
        L.sort(key=lambda l: (l["ink_top"], l["x"]))
        self.lines = L = merge_stacked(L)
        txt = [l for l in L if l["real"] and not l["one"]]
        self.txt = txt
        # nav bar row: small items in the first 50 pt under the status zone (inline title, account pill, initials)
        self.nav = [l for l in L if l["ink_top"] < self.top + 50 and l["pt"] < 22]
        cand = [l for l in txt if l not in self.nav]
        self.lead = max(cand, key=lambda l: l["pt"]) if cand else None

    # containers: filled rounded rectangles of one even colour
    def _containers(self):
        a1 = self.a1
        flat = np.ones(a1.shape[:2], bool)
        d = np.abs(np.diff(a1, axis=1)).max(-1); flat[:, 1:] &= d <= 3; flat[:, :-1] &= d <= 3
        d = np.abs(np.diff(a1, axis=0)).max(-1); flat[1:] &= d <= 3; flat[:-1] &= d <= 3
        q = (a1[flat] // 4).astype(int)
        keys, cnt = np.unique(q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2], return_counts=True)
        cols = []
        for k in keys[cnt >= 300]:
            c = np.array([(k // 4096) * 4 + 2, (k // 64 % 64) * 4 + 2, (k % 64) * 4 + 2], float)
            if np.abs(c - self.bg).max() <= 4 or any(np.abs(c - o).max() <= 6 for o in cols):
                continue
            cols.append(c)
        out = []
        S = self.S
        for c in cols:
            mask = np.abs(a1 - c).max(-1) <= 6
            lab, n = ndi.label(mask, structure=np.ones((3, 3)))
            for i, sl in enumerate(ndi.find_objects(lab), 1):
                h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
                if w < 40 or h < 28:
                    continue
                raw = lab[sl] == i
                comp = ndi.binary_fill_holes(raw)
                fill = comp.sum() / float(w * h)
                # ≥ 80 % of its box (rounded corners) and ≥ 50 % its own colour inside (a ring around a glow is not a card)
                if fill < 0.80 or raw.sum() < 0.5 * comp.sum():
                    continue
                # corner radius at full resolution: diagonal inset d → r = d / (1 − 1/√2), median of 4 corners
                y0, x0, y1, x1 = int(sl[0].start * S), int(sl[1].start * S), int(sl[0].stop * S), int(sl[1].stop * S)
                big = ndi.binary_fill_holes(np.abs(self.a[y0:y1, x0:x1].astype(float) - c).max(-1) <= 8)
                ins = []
                hh, ww = big.shape
                for sy, sx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    t = 0
                    while t < min(hh, ww) // 2:
                        yy = t if sy > 0 else hh - 1 - t; xx = t if sx > 0 else ww - 1 - t
                        if big[yy, xx]: break
                        t += 1
                    ins.append(t)
                r = float(np.median(ins)) / (1 - 1 / math.sqrt(2)) / S
                cl = to_lab(c)
                out.append({"x": sl[1].start, "y": sl[0].start, "w": w, "h": h, "fill": round(fill, 2), "r": round(r, 1),
                            "colour": "#%02X%02X%02X" % tuple(int(v) for v in c), "L": float(cl[0]),
                            "chroma": float(chroma(cl)), "mask": (sl, comp)})
        self.containers = out
        self.cmask = np.zeros(a1.shape[:2], bool)
        for k in out:
            sl, comp = k["mask"]; self.cmask[sl] |= comp

    # graphics: strong non-text ink that is not a container fill (photos, illustrations, charts, tally marks)
    def _graphics(self):
        tm = np.zeros(self.dE.shape, bool)
        for l in self.m["lines"]:
            if not real_text(l["text"]):
                continue                                            # tally marks / check circles read as text are art
            x0, y0, x1, y1 = [int(v / self.S) for v in l["box"]]
            tm[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2] = True
        self.tmask = tm
        flatfill = np.zeros(self.dE.shape, bool)
        for k in self.containers:
            sl, comp = k["mask"]
            c = hex2rgb(k["colour"])
            flatfill[sl] |= comp & (np.abs(self.a1[sl] - c).max(-1) <= 10)
        ink = (self.dE >= 20) & ~tm & ~flatfill & ~self.tint_mask()     # a soft glow is not a picture
        ink[:self.top] = False; ink[int(self.tab_top):] = False
        # group marks that belong together (tally strokes, chart bars): ≤ 24 pt apart sideways, ≤ 16 pt vertically
        g = ndi.binary_dilation(ink, structure=np.ones((17, 25), bool))
        lab, n = ndi.label(g)
        gL = np.hypot(*np.gradient(self.lab1[..., 0]))
        edge = (gL > 6) & ink                                       # crisp edges: photos, strokes, drawn art (not a glow)
        gs = []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            own = lab[sl] == i
            area = float((ink[sl] & own).sum())
            if w >= 48 and h >= 32 and area >= 400:
                gs.append({"x": sl[1].start, "y": sl[0].start, "w": w, "h": h, "ink": area,
                           "density": round(area / (w * h), 3), "edges": round(float((edge[sl] & own).sum()) / area, 3)})
        self.graphics = gs
        # picture-led screen: a big graphic (≥ 8000 pt², e.g. 130 × 62 pt; Tally marks 12000, nothing else near) in the top half is the hero
        span = self.tab_top - self.top
        # … at least 60 pt tall (not a row of bars), ≥ 10 % inked, and with crisp edges on ≥ 10 % of its ink (not a glow)
        big = [g for g in gs if g["w"] * g["h"] >= 8000 and g["h"] >= 60 and g["density"] >= 0.10
               and g["edges"] >= 0.10 and g["y"] < self.top + 0.5 * span]
        pic = max(big, key=lambda g: g["w"] * g["h"]) if big else None
        # … and only when it outweighs the lead text ≥ 4 : 1 in area (Tally marks 5.5×; Lingo's card art under a 101 pt
        # streak number 2.3× stays second)
        if pic and self.lead and pic["w"] * pic["h"] < 4 * self.lead["w"] * max(self.lead["h"], 1):
            pic = None
        self.pic = pic

    # ------------------------------------------------------------ hero
    def hero(self):
        l = self.lead
        if not l:
            return None
        if self.pic:                                                # picture-led: the hero is the picture's band
            g = self.pic
            top, bot, anchor = max(self.top, g["y"] - 40), min(self.tab_top, g["y"] + g["h"] + 40), g["y"] + g["h"]
        else:
            top, bot, anchor = max(self.top, l["ink_top"] - 80), min(self.tab_top, l["ink_bottom"] + 120), l["ink_bottom"]
        # the hero ends at the first section heading (a line with a trailing action on its row) or card below the lead
        for o in self.lines:
            if o["ink_top"] > anchor + 8 and o["x"] < 60 and o["fgL"] < 30 and o["pt"] >= 16:
                row = [p for p in self.lines if p is not o and abs(p["y"] - o["y"]) < 8]
                if len(row) == 1 and row[0]["x"] > 250:                 # heading + one trailing action (not a stat row)
                    bot = min(bot, o["ink_top"] - 4); break
        for k in self.containers:
            if k["y"] > anchor + 8 and k["h"] >= 60 and k["w"] >= 200:
                bot = min(bot, k["y"] - 2)
        return top, bot

    def picture_hero(self, top, bot):
        """a sizeable graphic (photo, illustration, chart, tally marks) overlapping the hero band"""
        return [g for g in self.graphics if g["y"] < bot and g["y"] + g["h"] > top and g["w"] * g["h"] >= 6000]

    # ------------------------------------------------------------ checks
    def check_clutter(self):
        l = self.lead
        top, bot = self.hero()
        hero_items = [o for o in self.txt if o not in self.nav and top <= (o["ink_top"] + o["ink_bottom"]) / 2 <= bot]
        sizes = sorted({round(o["pt"]) for o in hero_items if o is not l and o["pt"] < 0.9 * l["pt"]}, reverse=True)
        dom = l["pt"] / sizes[0] if sizes else 99
        lim = T["hero_items_max_dominant"] if dom >= T["hero_dominant_ratio"] else T["hero_items_max"]
        n_hero = len(hero_items)
        # densest row: text items sharing one row (centre y within 6 pt); filter chips (text in a pill) are controls
        pills = [k for k in self.containers if k["h"] <= 44 and k["r"] >= 0.35 * k["h"]]
        def in_pill(o):
            cx, cy = o["cx"], (o["ink_top"] + o["ink_bottom"]) / 2
            return any(k["x"] <= cx <= k["x"] + k["w"] and k["y"] <= cy <= k["y"] + k["h"] for k in pills)
        rowt = [o for o in self.txt if not in_pill(o)]
        dens = 0
        for o in rowt:
            dens = max(dens, sum(abs((p["ink_top"] + p["ink_bottom"]) / 2 - (o["ink_top"] + o["ink_bottom"]) / 2) < 6
                                 for p in rowt))
        nums_out = [o for o in self.txt if NUM.search(o["text"]) and not (top <= o["ink_top"] <= bot)]
        conts = [k for k in self.containers if k["y"] >= self.top and k["y"] < self.tab_top and k["w"] * k["h"] >= 1200]
        self.f.update(hero_items=n_hero, hero_dominance=round(dom, 2), densest_row=dens, text_lines=len(self.txt),
                      numbers_outside_hero=len(nums_out), containers=len(conts))
        fail = n_hero > lim or dens > T["row_items_max"]
        val = (f"hero {n_hero} text items (lead {dom:.1f}× the next size → limit {lim}); densest row {dens}; "
               f"{len(self.txt)} text lines, {len(nums_out)} numbers outside the hero, {len(conts)} containers")
        return fail, val, (f"hero ≤ {T['hero_items_max']} items (≤ {T['hero_items_max_dominant']} when the lead is "
                           f"≥ {T['hero_dominant_ratio']:.0f}× the next size); ≤ {T['row_items_max']} items side by side")

    def check_hierarchy(self):
        l = self.lead
        top, bot = self.hero()
        others = [o for o in self.txt if o is not l and o not in self.nav]
        nxt = max((o["pt"] for o in others if o["pt"] < 0.92 * l["pt"]), default=None)
        nxt_all = max((o["pt"] for o in self.txt if o is not l), default=1)
        ratio = l["pt"] / nxt if nxt else 99
        competing = [o for o in self.txt if o is not l and o["pt"] >= 0.75 * l["pt"]]
        pics = [self.pic] if self.pic else self.picture_hero(top, bot)
        # squint: heavy blur of ink (distance from the page colour) over the content zone
        ink = np.clip(self.dE / 100.0, 0, 1)
        ink[:self.top] = 0; ink[int(self.tab_top):] = 0
        bl = ndi.gaussian_filter(ink, 16)
        p1 = np.unravel_index(np.argmax(bl), bl.shape)
        yy, xx = np.mgrid[:bl.shape[0], :bl.shape[1]]
        far = np.hypot(yy - p1[0], xx - p1[1]) > 90
        p2 = float(bl[far].max()) if far.any() else 0
        sq = float(bl[p1]) / max(p2, 1e-6)
        self.f.update(lead=l["text"][:24], lead_pt=l["pt"], lead_ratio=round(ratio, 2), competing=len(competing),
                      picture_hero=len(pics), squint=round(sq, 2), squint_peak_y=int(p1[0]))
        weak = ratio < T["lead_ratio_min"] and not pics
        fail = weak or (len(competing) >= 2 and not pics)
        val = (f"lead '{l['text'][:18]}' {l['pt']:.0f} pt = {ratio:.2f}× the next size; {len(competing)} competing "
               f"(≥ 75 % of the lead); picture hero: {'yes' if pics else 'no'}; squint peak {sq:.2f}× the runner-up "
               f"at y {p1[0]} pt (info only)")
        return fail, val, (f"lead ≥ {T['lead_ratio_min']}× the next size unless a picture is the hero; < 2 elements "
                           f"competing with the lead")

    def axis(self, o):
        if abs(o["cx"] - self.ptw / 2) <= 8 and o["x"] > 40:
            return "centre"
        if o["x"] <= 48 and abs(o["cx"] - self.ptw / 2) > 8:
            return "left"
        return None

    def check_balance(self):
        l = self.lead
        above = [o for o in self.txt if o["ink_bottom"] <= l["ink_top"] + 2 and o not in self.nav and o is not l]
        ax = {self.axis(o) for o in above} - {None}
        self.f.update(above_axes=sorted(ax))
        fail = {"left", "centre"} <= ax
        return fail, f"axes above the hero: {', '.join(sorted(ax)) or 'none'} ({len(above)} lines)", \
            "one alignment axis above the hero (all centred or all left)"

    def check_template(self, before=None):
        l = self.lead
        top, bot = self.hero()
        is_left = l["x"] <= 40 and self.axis(l) == "left"
        nxt = None
        for o in self.lines:
            if o["ink_top"] > l["ink_top"] + 2 and o is not l and not o["one"]:
                if abs(o["pt"] - l["pt"]) <= 0.15 * l["pt"] and o["fg"] == l["fg"]:
                    continue                                        # the lead's own second line
                nxt = o; break
        grey_meta = bool(nxt and nxt["fgL"] > 30 and nxt["pt"] < 0.6 * l["pt"] and nxt["ink_top"] - l["ink_bottom"] < 70)
        lead_bot = l["ink_bottom"]
        if nxt and grey_meta:
            lead_bot = nxt["ink_bottom"]
        # a picture hero here: ≥ 6000 pt² and ≥ 50 pt tall (a row of progress bars is ~40 pt and not a picture)
        pics = [g for g in self.graphics if g["y"] < lead_bot + 160 and g["y"] + g["h"] > l["ink_top"] - 40
                and g["w"] * g["h"] >= 6000 and g["h"] >= 50]
        tmpl = is_left and l["pt"] >= 30 and l["ink_top"] <= 300 and l["on_page"] and grey_meta and not pics
        self.f.update(template=bool(tmpl), fingerprint=self.fingerprint())
        val = (f"lead {'left' if is_left else self.axis(l) or 'off-axis'} at y {l['ink_top']:.0f}, {l['pt']:.0f} pt, "
               f"{'on the page' if l['on_page'] else 'inside a fill'}; grey meta under it: {'yes' if grey_meta else 'no'};"
               f" picture hero: {'yes' if pics else 'no'}")
        fail = tmpl
        if before is not None:
            fa, fb = self.fingerprint(), before.fingerprint()
            changed = []
            if fa["axis"] != fb["axis"]: changed.append(f"hero axis {fb['axis']} → {fa['axis']}")
            if abs(fa["size"] - fb["size"]) > T["before_size_tol"] * fb["size"]:
                changed.append(f"hero size {fb['size']:.0f} → {fa['size']:.0f} pt")
            if fa["blocks"][:4] != fb["blocks"][:4]: changed.append(f"blocks {fb['blocks'][:4]} → {fa['blocks'][:4]}")
            self.f.update(composition_changed=changed)
            if changed:
                fail = True
            val += "; vs before: " + ("; ".join(changed) if changed else "same composition")
        return fail, val, ("not the default template (left lead + grey meta + rows, no picture hero); with --before the "
                           "composition stays (block order, hero axis, hero size ± 15 %)")

    def fingerprint(self):
        l = self.lead
        # block order top → bottom in 24 pt bands: T text, C container, G graphic (run-length compressed)
        seq = []
        for y in range(self.top, int(self.tab_top), 24):
            band = slice(y, y + 24)
            if any(g["y"] < y + 24 and g["y"] + g["h"] > y and g["w"] * g["h"] >= 6000 for g in self.graphics):
                k = "G"
            elif self.cmask[band].mean() > 0.4:
                k = "C"
            elif any(o["ink_top"] < y + 24 and o["ink_bottom"] > y for o in self.txt):
                k = "T"
            else:
                continue
            seq.append(k)
        # runs of one band (24 pt) are jitter from a small shift, not a block; then compress repeats
        runs = []
        for k in seq:
            if runs and runs[-1][0] == k: runs[-1][1] += 1
            else: runs.append([k, 1])
        out = []
        for k, n in runs:
            if n >= 2 and (not out or out[-1] != k):
                out.append(k)
        seq = out
        return {"axis": self.axis(l) or "other", "size": l["pt"], "lead_y": l["ink_top"], "blocks": "".join(seq)}

    def tint_mask(self):
        """smooth, light, tinted pixels (pastel blue glow, tint band): L* ≥ 70, chroma 4–60, no hard edges"""
        lab = self.lab1
        c = chroma(lab)
        m = (lab[..., 0] >= 70) & (c >= 4) & (c <= 60)
        sm = ndi.uniform_filter(lab[..., 0], 5)
        smooth = np.abs(lab[..., 0] - sm) < 2.5
        return m & smooth

    def check_glow(self):
        l = self.lead
        top, bot = self.hero()
        m = self.tint_mask()
        for g in self.graphics:                                     # a photo's sky is not a glow
            if g["w"] * g["h"] >= 6000:
                m[g["y"]:g["y"] + g["h"], g["x"]:g["x"] + g["w"]] = False
        lab, n = ndi.label(ndi.binary_opening(m, iterations=2))
        band = (slice(int(top), int(bot)), slice(0, self.ptw))
        best = 0.0
        if n:
            area = np.bincount(lab.ravel(), minlength=n + 1)
            for i in range(1, n + 1):
                if area[i] < 3000:                                  # small tinted chips/pills/icons are not a glow
                    continue
                best = max(best, float((lab[band] == i).mean()))
        self.f.update(tint_share=round(best, 3))
        fail = best >= T["tint_share_max"]
        return fail, f"largest smooth tinted region covers {best * 100:.0f} % of the hero area (y {top:.0f}–{bot:.0f})", \
            f"no tinted blob or band under the hero (< {T['tint_share_max'] * 100:.0f} % of the hero area)"

    def check_art(self):
        """faint shapes (ΔE 3–30 from the page, away from glyph ink) with edges, under the hero's text boxes"""
        top, bot = self.hero()
        S = self.S
        a = self.a.astype(float)
        y0, y1 = int(top * S), int(bot * S)
        sub = a[y0:y1]
        lab = to_lab(sub)
        dE = np.linalg.norm(lab - self.bglab, axis=-1)
        strong = dE > 35
        near = ndi.binary_dilation(strong, iterations=int(2 * S))
        faint = (dE >= 3) & (dE <= 30) & ~near
        # exclude flat container fills (cards are faint vs white but are not art) and smooth glows (no edges)
        cm = np.kron(self.cmask[int(top):int(top) + (y1 - y0 + int(S) - 1) // int(S)], np.ones((int(S), int(S)), bool))
        cm = cm[:faint.shape[0], :faint.shape[1]]
        if cm.shape == faint.shape:
            faint &= ~cm
        gL = np.hypot(*np.gradient(ndi.gaussian_filter(lab[..., 0], 1.5)))
        edgy = ndi.binary_dilation(faint & (gL > 0.6), iterations=int(3 * S))
        faint &= edgy
        tb = np.zeros(faint.shape, bool)
        for o in self.txt:
            if o in self.nav: continue
            X0, Y0, X1, Y1 = o["box"]
            Y0, Y1 = Y0 - y0, Y1 - y0
            if Y1 <= 0 or Y0 >= faint.shape[0]: continue
            p = int(6 * S)
            tb[max(0, Y0 - p):max(0, Y1 + p), max(0, X0 - p):X1 + p] = True
        share = float(faint[tb].mean()) if tb.any() else 0.0
        self.f.update(art_share=round(share, 3))
        fail = share >= T["art_share_max"]
        return fail, f"faint edged shapes cover {share * 100:.1f} % of the hero text boxes (+6 pt)", \
            f"nothing faint behind hero text (< {T['art_share_max'] * 100:.0f} %)"

    def primary_hue(self):
        lab = self.lab1[self.top:int(self.tab_top)]
        c = chroma(lab)
        sel = c >= 35
        if sel.sum() < 30:
            return None
        h = hue(lab[sel])
        hist = np.bincount((h // 15).astype(int) % 24, minlength=24)
        return float(np.argmax(hist) * 15 + 7.5)

    def check_black_blue(self):
        S = self.S
        ph = self.primary_hue()
        blue = lambda hh: (hh >= 250) & (hh <= 320)                 # Lab hue of system / brand blues (#066EFD ≈ 290°)
        def prim(lab):
            c = chroma(lab); hh = hue(lab)
            m = (c >= 35) & blue(hh)
            if ph is not None and 180 <= ph <= 330:                    # a warm primary (amber pill) with black is fine
                d = np.abs((hh - ph + 180) % 360 - 180)
                m |= (c >= 35) & (d <= 25)
            return m
        hits = []
        for o in self.txt:
            X0, Y0, X1, Y1 = o["box"]
            px = self.a[Y0:Y1, X0:X1].reshape(-1, 3).astype(float)
            if not len(px): continue
            lab = to_lab(px)
            lbg = to_lab(hex2rgb(o["bg"]))
            ink = np.linalg.norm(lab - lbg, axis=-1) >= 25
            if ink.sum() < 20: continue
            dark = (lab[:, 0] < 30) & (chroma(lab) < 15) & ink
            pr = prim(lab) & ink
            sd, sp = dark.sum() / ink.sum(), pr.sum() / ink.sum()
            bgprim = bool(prim(lbg[None])[0])
            if (sd >= T["mix_share_min"] and sp >= T["mix_share_min"]) or (bgprim and sd >= 0.5):
                hits.append(f"'{o['text'][:18]}' dark {sd * 100:.0f} % + primary {sp * 100:.0f} %"
                            + (" on a primary fill" if bgprim else ""))
        self.f.update(black_blue=len(hits))
        return bool(hits), (("; ".join(hits[:3])) if hits else "no element mixes near-black with the primary"), \
            "near-black and the saturated primary never meet inside one element"

    def check_small(self):
        S = self.S
        notes, fails = [], []
        # stray dot: a solid saturated disk 4–10 pt beside text, with no sibling dot on the same column or row
        lab = self.lab1
        sat = (chroma(lab) >= 30)
        sat[:self.top] = False; sat[int(self.tab_top):] = False
        lb, n = ndi.label(sat)
        dots = []
        for i, sl in enumerate(ndi.find_objects(lb), 1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if not (4 <= w <= 10 and 4 <= h <= 10 and abs(w - h) <= 2): continue
            comp = lb[sl] == i
            if comp.mean() < 0.6 or (ndi.binary_fill_holes(comp).sum() - comp.sum()) > 1: continue
            y0, x0 = max(0, sl[0].start - 3), max(0, sl[1].start - 3)
            win = (slice(y0, sl[0].stop + 3), slice(x0, sl[1].stop + 3))
            ring = ndi.binary_dilation(lb[win] == i, iterations=3) & ~(lb[win] == i)
            rl = lab[win][ring]
            # a dot sits alone on a calm fill: ≥ 85 % of a 3 pt ring is light and unsaturated (not a letter, pill, photo)
            if ((chroma(rl) < 15) & (rl[:, 0] > 60)).mean() < 0.85:
                continue
            cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
            beside = any(abs((o["ink_top"] + o["ink_bottom"]) / 2 - cy) <= 8 and
                         (abs(o["x"] - cx) <= 16 or abs(o["x"] + o["w"] - cx) <= 16 or o["x"] <= cx <= o["x"] + o["w"])
                         for o in self.lines)
            if beside:
                dots.append((cx, cy, w))
        stray = [d for d in dots if not any(e is not d and (abs(e[0] - d[0]) <= 3 or abs(e[1] - d[1]) <= 3) for e in dots)]
        if stray:
            fails.append(f"stray dot at ({stray[0][0]:.0f}, {stray[0][1]:.0f})")
        notes.append(f"{len(stray)} stray dot(s) of {len(dots)}")
        # list row pitch: ≥ 3 row titles on one left edge, same size and ink, regular spacing
        pitches = []
        tl = [o for o in self.txt if o["fgL"] < 30]
        used = set()
        for o in tl:
            if id(o) in used: continue
            col = sorted([p for p in tl if abs(p["x"] - o["x"]) <= 4 and abs(p["pt"] - o["pt"]) <= 0.2 * o["pt"]
                          and p["fg"] == o["fg"]], key=lambda p: p["ink_top"])
            run = [col[0]] if col else []
            for p in col[1:]:
                if 36 <= p["ink_top"] - run[-1]["ink_top"] <= 90: run.append(p)
                elif len(run) >= 3: break
                else: run = [p]
            if len(run) >= 3:
                for p in run: used.add(id(p))
                ds = sorted(run[i + 1]["ink_top"] - run[i]["ink_top"] for i in range(len(run) - 1))
                pitches.append(ds[len(ds) // 2])
        pitch = min(pitches) if pitches else None
        if pitch is not None and pitch < T["row_pitch_min"]:
            fails.append(f"list rows {pitch:.0f} pt apart")
        notes.append(f"tightest list pitch {pitch:.0f} pt" if pitch else "no list")
        # full-width cards: corner radius
        cards = [k for k in self.containers if k["w"] >= 300 and k["h"] >= 80 and k["y"] >= self.top
                 and k["y"] + k["h"] <= self.tab_top + 40 and k["r"] < k["h"] / 2 - 4]
        rmax = max((k["r"] for k in cards), default=None)
        if rmax is not None and rmax > T["card_radius_max"]:
            fails.append(f"card radius {rmax:.0f} pt")
        notes.append(f"largest full-width card radius {rmax:.0f} pt" if rmax is not None else "no full-width card")
        # first large title under the status zone
        big = [o for o in self.txt if o["pt"] >= 22 and o["ink_top"] < 200]
        gap = (big[0]["ink_top"] - self.top) if big else None
        if gap is not None and gap < T["top_gap_min"]:
            fails.append(f"first title {gap:.0f} pt under the status zone")
        notes.append(f"first large title {gap:.0f} pt under the status zone" if gap is not None else "no large title on top")
        self.f.update(stray_dots=len(stray), row_pitch=pitch, card_radius=rmax, top_gap=gap)
        return bool(fails), ("; ".join(fails) + " (measured: " + "; ".join(notes) + ")") if fails else "; ".join(notes), \
            (f"no stray dot; list rows ≥ {T['row_pitch_min']} pt; full-width cards ≤ {T['card_radius_max']} pt radius; "
             f"first title ≥ {T['top_gap_min']} pt under the 59 pt status zone")

    def check_me_row(self):
        hits = []
        # coloured outline around a row: a thin saturated ring ≥ 200 pt wide, 36–100 pt tall
        sat = chroma(self.lab1) >= 30
        sat[:self.top] = False; sat[int(self.tab_top):] = False
        lb, n = ndi.label(sat, structure=np.ones((3, 3)))
        for i, sl in enumerate(ndi.find_objects(lb), 1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if w >= 200 and 36 <= h <= 100:
                comp = lb[sl] == i
                if comp.mean() <= 0.25 and comp[:, :3].any(1).mean() > 0.5 and comp[:, -3:].any(1).mean() > 0.5:
                    hits.append(f"outlined row {w}×{h} pt at y {sl[0].start}")
        # tinted row fill: a pale tinted container ≥ 250 pt wide, 36–100 pt tall, holding text
        for k in self.containers:
            # a "me" tint is PALE (chroma < 25) and a ROW (not a capsule): a strong filled button (a lime primary) or a
            # capsule leader pill prescribed by a move is not a me-row (false positives, new-user tests 2026-12-07)
            if k["w"] >= 250 and 36 <= k["h"] <= 100 and 4 <= k["chroma"] < 25 and k["L"] >= 85 and k["y"] >= self.top \
                    and k["r"] < k["h"] / 2 - 2:
                inside = [o for o in self.txt if k["y"] <= o["ink_top"] and o["ink_bottom"] <= k["y"] + k["h"]]
                if inside:
                    hits.append(f"tinted row {k['colour']} {k['w']}×{k['h']} pt at y {k['y']}")
        self.f.update(me_row=len(hits))
        return bool(hits), "; ".join(hits) if hits else "no outlined or tinted row", \
            "mark 'you' with type or a badge, not a coloured outline or tinted row"


CHECKS = [("clutter", "clutter"), ("hierarchy", "hierarchy"), ("balance", "balance"), ("template", "template"),
          ("glow / tint", "glow"), ("art behind text", "art"), ("black + blue", "black_blue"),
          ("small things", "small"), ("me-row", "me_row")]
# which verdict tags each check speaks to (for calibration)
TAGS = {"clutter": {"clutter"}, "hierarchy": {"hierarchy"}, "balance": {"balance"}, "template": {"template"},
        "glow / tint": {"glow", "tint-band"}, "art behind text": {"art-behind-text"},
        "black + blue": {"black-with-blue"}, "small things": {"stray-dot", "radius", "top-crowded", "clutter"},
        "me-row": {"me-row-outline", "me-row-tint"}}


def probe(png, before=None, m=None):
    s = Screen(png, m)
    if s.lead is None:
        return s, [{"check": "text", "status": "FAIL", "value": "no text found", "rule": "a screen with text"}]
    b = Screen(before) if before else None
    out = []
    for name, fn in CHECKS:
        f = getattr(s, "check_" + fn)
        fail, val, rule = f(b) if fn == "template" else f()
        out.append({"check": name, "status": "FAIL" if fail else "PASS", "value": val, "rule": rule})
    return s, out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("png")
    ap.add_argument("--before")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--features", action="store_true", help="also print every measured feature")
    a = ap.parse_args()
    s, out = probe(a.png, a.before)
    res = "FAIL" if any(o["status"] == "FAIL" for o in out) else "PASS"
    if a.json:
        print(json.dumps({"file": a.png, "checks": out, "result": res, "features": s.f}, indent=1, default=str, ensure_ascii=False))
    else:
        for o in out:
            print(f"{o['status']}  {o['check']}: {o['value']}  [rule: {o['rule']}]")
        if a.features:
            print("features:", json.dumps(s.f, default=str))
        print(f"RESULT: {res}")
    sys.exit(1 if res == "FAIL" else 0)


if __name__ == "__main__":
    main()
