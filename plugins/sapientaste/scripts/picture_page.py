#!/usr/bin/env python3
"""Sapientaste · get the app's pictures made: strong prompts, one page for the person, every picture cleaned and put in place.

  python3 picture_page.py check   .sapientaste/pictures.json                 is the list complete? (says what is missing)
  python3 picture_page.py prompts .sapientaste/pictures.json                 the finished prompts, for YOUR OWN image tool (Codex, Grok …)
  python3 picture_page.py page    .sapientaste/pictures.json [--minutes 45]  no image tool of your own: opens a page on the person's computer.
      One click copies a prompt and opens ChatGPT; they paste the picture back on the page. Run it in the BACKGROUND and go on building.
      It ends by itself when every picture is in. It never touches ChatGPT, and never the clipboard: the person clicks and pastes.
      --beside: you have a browser panel beside the chat (Claude desktop app). Opens nothing itself: YOU open https://chatgpt.com/ there and
      this page in a second tab. It prints the prompts for your reply, and finds each picture the person saves, in the order of the prompts.
  python3 picture_page.py take    .sapientaste/pictures.json <slot> <file>   a picture you already have: cleaned and put in place
  python3 picture_page.py status  .sapientaste/pictures.json                 what is in, what is missing

The list (you write it; the prompts are written for you):
{ "app": "Plant care for busy people",
  "style": { "look": "flat friendly illustration", "line": "one even dark line, 3 % of the picture wide, round ends",
             "shading": "flat colour with one darker tone, no gradients", "shapes": "big, simple, round" },
  "colours": { "#2F7D4F": "main", "#1F5A38": "main, darker", "#F2B84B": "second", "#1C1C1E": "line", "#FFFFFF": "white" },
  "pictures": [
    { "slot": "welcome", "title": "Welcome picture", "where": "Welcome screen, top half", "shape": "square",
      "subject": "a happy potted plant waving with one leaf", "shows": "it is greeting someone it likes",
      "moves": ["waving leaf", "eyes"] },
    { "slot": "empty", "title": "Empty list", "where": "My plants, before the first one", "shape": "square",
      "subject": "an empty pot with a small trowel beside it", "shows": "ready for the first plant" } ] }
shape: square | tall | wide.  background: clear (default) | white (product photo) | scene (the picture fills its frame).
moves: only when it will be animated. The moving parts are then asked for as a second picture and cut apart into one file each.
Pictures land in .sapientaste/drops/<slot>.png, parts in .sapientaste/drops/<slot>-<part>.png.
"""
import json, os, re, subprocess, sys, threading, time
try:
    from PIL import Image
except ImportError:
    venv = os.path.expanduser("~/.sapientaste/venv/bin/python")
    if os.path.exists(venv) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(venv))):
        os.execv(venv, [venv, *sys.argv])
    Image = None                                                  # prompts and check work without Pillow; page and take say so

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPES = {"square": "square, 1:1", "tall": "tall, 9:16", "wide": "wide, 16:9"}
MIN_SIDE = 900                                                    # px on the long side: under this a hero is soft on a phone
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def load(path):
    try: d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e: sys.exit(f"cannot read {path}: {e}")
    miss, seen = [], set()
    if not d.get("app"): miss.append("app: what the app is, in a few words")
    for k, why in (("look", "the kind of drawing"), ("line", "the outline rule"), ("shading", "the shading rule"), ("shapes", "round, blocky, thin …")):
        if not (d.get("style") or {}).get(k): miss.append(f"style.{k}: {why}")
    cols = d.get("colours") or {}
    if len(cols) < 3 or any(not re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in cols): miss.append('colours: at least 3, as "#RRGGBB": "its role" (the art swatches in the profile)')
    if not d.get("pictures"): miss.append("pictures: at least one")
    for i, p in enumerate(d.get("pictures") or []):
        n = p.get("slot") or f"picture {i + 1}"
        for k, least in (("slot", 1), ("title", 2), ("where", 4), ("subject", 12), ("shows", 6)):
            if len(str(p.get(k) or "")) < least: miss.append(f"{n}: {k}" + (" (one full phrase: what is drawn, exactly)" if k == "subject" else " (what the person should feel or understand)" if k == "shows" else ""))
        if p.get("shape", "square") not in SHAPES: miss.append(f"{n}: shape is square, tall or wide")
        if p.get("background", "clear") not in ("clear", "white", "scene"): miss.append(f"{n}: background is clear, white or scene")
        if not isinstance(p.get("moves", []), list): miss.append(f"{n}: moves is a list of parts")
        elif p.get("moves") and p.get("background", "clear") == "scene": miss.append(f"{n}: a moving part needs background clear, not scene")
        s = slug(p.get("slot") or "")
        if s in seen: miss.append(f"{n}: two pictures use this slot, each needs its own")
        seen.add(s); p["slot"] = s
    if miss: sys.exit("the list is not finished:\n- " + "\n- ".join(miss))
    return d


def jobs(d):
    """One job per thing to paste: every picture, and right after a moving one its parts."""
    out = []
    for p in d["pictures"]:
        out.append(dict(p, id=p["slot"], kind="picture", prompt=write(d, p, first=not out)))
        if p.get("moves"):
            parts = [slug(m) for m in p["moves"]]
            out.append(dict(p, id=p["slot"] + "-parts", kind="parts", parts=parts, title=p["title"] + ": the parts that move", prompt=write_parts(p)))
    return out


def write(d, p, first):
    st, bg = d["style"], p.get("background", "clear")
    lines = [] if first else ["Same artist as the picture you just made in this chat: the same line, colours, shading and proportions.", ""]
    lines += [f"Draw one picture: {p['subject'].rstrip('.')}.", f"The feeling, shown by the drawing alone: {p['shows'].rstrip('.')}.",
              f"It is used in a phone app ({d['app'].rstrip('.')}), so it must read clearly at a small size.", "",
              f"Look: {st['look']}.", f"Line: {st['line']}.", f"Shading: {st['shading']}.", f"Shapes: {st['shapes']}.",
              "Colours: " + ", ".join(f"{c.upper()} ({r})" for c, r in d["colours"].items()) + ". Use only these for made-up things. A real thing (food, wood, an animal) keeps its true colour.",
              "Light: soft and even, from the top left."]
    if p.get("moves"):
        lines += ["", f"It will be animated, so draw {', '.join(p['moves'])} as whole shapes with a clean closed edge, easy to see and not hidden behind anything. Solid flat fills: no texture, no blur, no glow."]
    if bg == "scene": lines += ["", "Framing: the scene fills the whole picture, edge to edge, with a calm area at the top for words."]
    else: lines += ["", "Framing: the whole thing is visible, in the centre, filling about 80 % of the picture, with empty space all round. Nothing is cut off."]
    lines += [{"clear": "Background: a real transparent PNG. Not white, not grey squares. No ground, no shadow on the floor, no frame.",
               "white": "Background: plain pure white #FFFFFF. No shadow, no ground, no reflection.",
               "scene": "Background: the scene itself."}[bg],
              "Draw only what the first line names. Nothing floats around it: no hearts, stars, sparkles, sweat drops, motion lines or little marks.",
              "Leave out: words, letters, numbers, logos, watermarks, a phone around it.",
              f"Shape: {SHAPES[p.get('shape', 'square')]}, the largest size you can."]
    return "\n".join(lines)


def write_parts(p):
    names = [str(m) for m in p["moves"]]
    n = len(names) + 1
    return "\n".join([
        "Now take the picture you just made apart, so I can animate it. Same line, same colours, same size of everything.",
        f"Draw exactly {n} separate pieces in one row, from left to right, with a wide empty gap between them:",
        f"1. everything except the parts below, complete and closed where they were attached",
        *[f"{i + 2}. only this: {m}, whole, also the bit that was hidden" for i, m in enumerate(names)],
        "No piece touches another one. No labels, no numbers, no lines between them.",
        "Background: a real transparent PNG. Not white, not grey squares. No shadows.",
        "Shape: wide, 16:9, the largest size you can."])


# ------------------------------------------------------------------ a picture comes in
class Refused(Exception):
    """why = what the person reads; fix = the sentence they can send to ChatGPT."""
    def __init__(self, why, fix=""): super().__init__(why); self.fix = fix


def clean_side(im):
    """What stands behind the art, read off the border: 'clear', 'white', 'squares' (a painted checkerboard) or 'other'."""
    im = im.convert("RGBA"); w, h = im.size; step = max(1, min(w, h) // 160)
    px = im.load(); edge = [px[x, y] for x in range(0, w, step) for y in (0, h - 1)] + [px[x, y] for y in range(0, h, step) for x in (0, w - 1)]
    if sum(p[3] < 8 for p in edge) > 0.6 * len(edge): return "clear"
    grey = [p for p in edge if max(p[:3]) - min(p[:3]) < 8 and p[0] > 180]
    if len(grey) > 0.85 * len(edge):
        lo = [p[0] for p in grey if p[0] < 246]; hi = [p[0] for p in grey if p[0] >= 246]
        if len(lo) > 0.2 * len(grey) and len(hi) > 0.2 * len(grey): return "squares"
        if len(hi) > 0.9 * len(grey): return "white"
    return "other"


CLEAR_FIX = "Same picture again, but as a real transparent PNG: nothing behind it, no white, no grey squares, no shadow."


def take(folder, job, src):
    """Check, clean and place one picture. Returns the list of files written. Raises Refused with plain words."""
    if Image is None: raise Refused("this computer still needs the picture kit: sh setup-visuals.sh --check")
    try:
        im = Image.open(src); im.load()
    except Exception: raise Refused("That is not a picture I can open. Copy the picture itself, or save it and drop the file here.")
    if max(im.size) < MIN_SIDE: raise Refused(f"This one is too small ({im.width} × {im.height}). Open the picture in ChatGPT first, then copy or save it from there.", "Same picture again, in the largest size you can.")
    drops = os.path.join(folder, "drops"); os.makedirs(os.path.join(drops, "originals"), exist_ok=True)
    dst = os.path.join(drops, job["id"] + ".png"); keep = os.path.join(drops, "originals", job["id"] + ".png")
    tmp = dst + ".part.png"; im.convert("RGBA").save(tmp)
    try:
        if job.get("background", "clear") != "scene":
            behind = clean_side(im)
            if behind == "squares": raise Refused("The grey squares are painted on, so the background is not really clear.", CLEAR_FIX)
            if behind == "other": raise Refused("There is a colour behind it, so it would sit in a box in your app.", CLEAR_FIX)
            r = subprocess.run([sys.executable, os.path.join(HERE, "trim_art.py"), *(["--cut-white"] if behind == "white" else []), tmp], capture_output=True, text=True)
            if r.returncode: raise Refused("I could not cut the background away cleanly.", CLEAR_FIX)
        made = split(tmp, drops, job) if job["kind"] == "parts" else []
        im.convert("RGBA").save(keep); os.replace(tmp, dst)
    finally:
        for f in (tmp, tmp.rsplit(".", 1)[0] + "-original.png"):
            if os.path.exists(f): os.remove(f)
    return [dst, *made]


def split(path, drops, job):
    """The sheet of moving parts → one file per part, left to right. The first piece is the body."""
    im = Image.open(path).convert("RGBA"); k = max(1, max(im.size) // 700)
    small = im.getchannel("A").resize((max(1, im.width // k), max(1, im.height // k))).point(lambda v: 1 if v > 40 else 0)
    w, h = small.size; data = bytearray(small.tobytes()); boxes = []
    for start in range(w * h):
        if data[start] != 1: continue
        data[start] = 2; stack = [start]; x0 = x1 = start % w; y0 = y1 = start // w; size = 0
        while stack:
            q = stack.pop(); x, y = q % w, q // w; size += 1
            x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    a, b = x + dx, y + dy
                    if 0 <= a < w and 0 <= b < h and data[b * w + a] == 1: data[b * w + a] = 2; stack.append(b * w + a)
        if size > w * h * 0.0004: boxes.append([x0, y0, x1 + 1, y1 + 1, size])
    boxes.sort(); groups = []                                     # pieces that stand above one another (two eyes, a dot) are one part
    for b in boxes:
        g = groups[-1] if groups else None
        if g and b[0] < g[2]: g[:] = [min(g[0], b[0]), min(g[1], b[1]), max(g[2], b[2]), max(g[3], b[3]), g[4] + b[4]]
        else: groups.append(b)
    want = ["body", *job["parts"]]
    while len(groups) > len(want):                                # a pair (two eyes side by side): join the two pieces that stand closest
        i = min(range(len(groups) - 1), key=lambda j: groups[j + 1][0] - groups[j][2]); a, b = groups[i], groups.pop(i + 1)
        if b[0] - a[2] > w * 0.05: raise Refused(f"I count {len(groups) + 1} separate pieces, and there should be {len(want)}.", f"Again, with exactly {len(want)} pieces in one row and a wide empty gap between them.")
        groups[i] = [a[0], min(a[1], b[1]), b[2], max(a[3], b[3]), a[4] + b[4]]
    if len(groups) < len(want): raise Refused(f"I count {len(groups)} separate piece{'s' if len(groups) != 1 else ''}, and there should be {len(want)}. Some touch each other.", f"Again, with exactly {len(want)} pieces in one row, a wide empty gap between them, none touching.")
    out = []
    for name, (x0, y0, x1, y1, _) in zip(want, groups):
        piece = im.crop((max(0, x0 * k - k), max(0, y0 * k - k), min(im.width, x1 * k + k), min(im.height, y1 * k + k)))
        f = os.path.join(drops, f"{job['slot']}-{name}.png"); piece.crop(piece.getbbox()).save(f); out.append(f)
    return out


def done(folder, job): return os.path.exists(os.path.join(folder, "drops", job["id"] + ".png"))


# ------------------------------------------------------------------ the page
PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pictures for your app</title>
<style>
:root{--ink:#111;--soft:#6b6b70;--line:#e7e7ea;--page:#f6f6f7;--card:#fff;--fill:#f1f1f3;--ok:#1d7a46;--bad:#b3261e}
@media(prefers-color-scheme:dark){:root{--ink:#f4f4f5;--soft:#a0a0a8;--line:#2e2e32;--page:#111113;--card:#1b1b1e;--fill:#27272b;--ok:#5fcf92;--bad:#ff8a80}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:640px;margin:0 auto;padding:56px 20px 96px}h1{font-size:30px;line-height:1.15;letter-spacing:-.02em;margin:0 0 10px;font-weight:650;text-wrap:balance}
.lead{color:var(--soft);margin:0 0 32px;text-wrap:pretty}
.job{background:var(--card);border-radius:24px;padding:20px;margin:0 0 12px;transition:opacity .25s}
.head{display:flex;gap:12px;align-items:center}.num{flex:none;width:28px;height:28px;border-radius:50%;background:var(--fill);display:grid;place-items:center;font-size:14px;font-weight:600;font-variant-numeric:tabular-nums}
.job.in .num{background:var(--ok);color:var(--card)}h2{font-size:17px;line-height:1.3;margin:0;font-weight:620}.where{color:var(--soft);font-size:14px;margin:0}
.body{margin-top:16px}.job.later .body,.job.in .body{display:none}.job.later{opacity:.55}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
button{font:inherit;font-weight:600;font-size:15px;border:0;border-radius:999px;min-height:44px;padding:0 20px;background:var(--fill);color:var(--ink);cursor:pointer;transition:transform .12s ease-out}
button:active{transform:scale(.97)}button.main{background:var(--ink);color:var(--card)}button:focus-visible,summary:focus-visible,.spot:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.tip{color:var(--soft);font-size:14px;margin:10px 0 0}
.spot{margin-top:16px;border-radius:14px;background:var(--fill);min-height:112px;display:grid;place-items:center;text-align:center;padding:20px;font-size:15px;cursor:pointer}
.spot b{font-weight:620}.spot span{color:var(--soft);font-size:14px;display:block}.spot.over{box-shadow:inset 0 0 0 2px var(--ink)}
.say{margin:12px 0 0;font-size:15px}.say.bad{color:var(--bad)}.say:empty{display:none}
details{margin-top:14px;font-size:14px;color:var(--soft)}summary{cursor:pointer;padding:6px 0;border-radius:6px}pre{white-space:pre-wrap;font:13px/1.55 ui-monospace,Menlo,monospace;margin:6px 0 0;color:var(--ink)}
.got{display:none;margin-left:auto;align-items:center;gap:10px}.job.in .got{display:flex}.got img{height:52px;width:64px;object-fit:contain}.got button{min-height:44px;padding:0 14px;font-size:14px}
.end{display:none;text-align:center;padding:28px 0}.all .end{display:block}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style><main><h1 id="h"></h1><p class="lead" id="lead"></p><div id="list"></div><div class="end"><h2>All pictures are in</h2><p class="tip">Go back to your AI tool. It puts them in your app now. You can close this page.</p></div></main>
<script>
const D=/*DATA*/null,K=location.hash.slice(1)||D.key,$=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const n=D.jobs.length,cards={};let now=null;
h.textContent=n===1?'One picture for your app':n+' pictures for your app';
lead.textContent='Copy a prompt, let ChatGPT draw it, and '+(D.live?'paste the picture back here. I clean it and put it in the right place.':'save the picture with the name shown. I clean it and put it in the right place.');
async function copy(t,b){let ok=true;try{await navigator.clipboard.writeText(t)}catch(e){const a=$('textarea');a.value=t;document.body.append(a);a.select();ok=document.execCommand('copy');a.remove()}const o=b.dataset.t||(b.dataset.t=b.textContent);b.textContent=ok?'Copied':'Open the prompt below and copy it';setTimeout(()=>b.textContent=o,2200)}
const api=(p,o={})=>fetch(p,{...o,headers:{'X-Key':K,...(o.headers||{})}}).then(r=>r.json());
D.jobs.forEach((j,i)=>{const c=$('section','job'),hd=$('div','head'),tx=$('div'),b=$('div','body'),r=$('div','row');
 tx.append($('h2','',j.title),$('p','where',j.where));const got=$('div','got'),im=$('img');im.alt='';const re=$('button','','Change');re.onclick=()=>{c.classList.remove('in');c.dataset.redo=1;pick(j.id);say(j.id,'')};got.append(im,...(D.live?[re]:[]));hd.append($('div','num',i+1),tx,got);
 const first=i===0,go=$('button','main',first&&!D.beside?'Copy prompt and open ChatGPT':'Copy prompt');
 go.onclick=()=>{copy(j.prompt,go);pick(j.id);if(D.live)api('/started/'+j.id,{method:'POST'});if(first&&!D.beside)window.open('https://chatgpt.com/','_blank','noopener')};r.append(go);
 if(first){const g=$('button','','Use Gemini');g.onclick=()=>{copy(j.prompt,g);pick(j.id);if(D.live)api('/started/'+j.id,{method:'POST'});window.open('https://gemini.google.com/app','_blank','noopener')};r.append(g)}
 b.append(r,$('p','tip',first?(D.beside?'Paste it into the ChatGPT tab and send it.':'Paste the prompt there and send it.'):'Paste it into the same chat, so all pictures match.'));
 if(D.live){const s=$('div','spot');s.tabIndex=0;s.setAttribute('role','button');const w=$('div');w.append($('b','','Paste the picture here'),$('span','','Or drop the file. If you save it, I find it in Downloads.'));s.append(w);const f=$('input');f.type='file';f.accept='image/*';f.hidden=true;f.onchange=()=>f.files[0]&&send(j.id,f.files[0]);
  s.onclick=()=>{pick(j.id);f.click()};s.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();f.click()}};
  s.ondragover=e=>{e.preventDefault();s.classList.add('over')};s.ondragleave=()=>s.classList.remove('over');s.ondrop=e=>{e.preventDefault();s.classList.remove('over');const x=e.dataTransfer.files[0];x?send(j.id,x):say(j.id,'Drop the picture file, not a link. Save it first, then drop it.',1)};b.append(s,f)}
 else b.append($('p','tip','Save it as '+D.drops+'/'+j.id+'.png'));
 const m=$('p','say'),fx=$('button','','Copy the fix for ChatGPT');m.setAttribute('role','status');fx.hidden=true;b.append(m,fx);
 const d=$('details');d.append($('summary','','See the prompt'),$('pre','',j.prompt));b.append(d);c.append(hd,b);list.append(c);cards[j.id]={c,m,fx,im,j}});
function pick(id){now=id;for(const k in cards){const c=cards[k].c;c.classList.toggle('later',D.live&&k!==id&&!c.classList.contains('in'))}}
function say(id,t,bad,fix){const x=cards[id];x.m.textContent=t;x.m.className='say'+(bad?' bad':'');x.fx.hidden=!fix;x.fx.onclick=()=>copy(fix,x.fx)}
function inn(id,v){const x=cards[id];x.c.classList.add('in');x.c.classList.remove('later');delete x.c.dataset.redo;x.im.src='/see/'+id+'?k='+K+'&v='+v;const nx=D.jobs.find(j=>!cards[j.id].c.classList.contains('in'));document.body.classList.toggle('all',!nx);nx?pick(nx.id):now=null}
async function send(id,file){say(id,'Cleaning it …');try{const r=await api('/take/'+id,{method:'POST',body:file});r.ok?(say(id,''),inn(id,r.v)):say(id,r.why,1,r.fix)}catch(e){say(id,'I lost the connection. Ask your AI tool to open this page again.',1)}}
addEventListener('paste',e=>{if(!D.live||!now)return;const f=[...e.clipboardData.files].find(f=>f.type.startsWith('image/'));if(f){e.preventDefault();send(now,f)}else say(now,'That was not a picture. In ChatGPT, open the picture, then copy it.',1)});
for(const t of ['dragover','drop'])addEventListener(t,e=>e.preventDefault());
const start=D.jobs.find(j=>!D.done[j.id]);for(const k in D.done)if(D.done[k])inn(k,D.done[k]);start?pick(start.id):document.body.classList.add('all');
if(D.live)setInterval(async()=>{try{const s=await api('/state');for(const k in s.done)if(s.done[k]&&!cards[k].c.classList.contains('in')&&!cards[k].c.dataset.redo)inn(k,s.done[k]);else if(s.done[k]&&cards[k].c.dataset.redo&&s.done[k]!==D.done[k]&&D.done[k])inn(k,s.done[k]);D.done=s.done;if(s.note&&s.note.id===now)say(now,s.note.why,1,s.note.fix)}catch(e){}},1500);
</script></html>"""


def html(folder, js, live, key="", beside=False):
    data = dict(live=live, beside=beside, key=key, drops=os.path.relpath(os.path.join(folder, "drops")), done={j["id"]: stamp(folder, j) for j in js},
                jobs=[{k: j[k] for k in ("id", "title", "where", "prompt")} for j in js])
    return PAGE.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def stamp(folder, job):
    f = os.path.join(folder, "drops", job["id"] + ".png")
    return int(os.path.getmtime(f) * 1000) if os.path.exists(f) else 0


def serve(folder, js, minutes, show, beside=False):
    import secrets, tempfile, webbrowser
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    key, by, lock = secrets.token_urlsafe(18), {j["id"]: j for j in js}, threading.Lock()
    st = dict(slot=None, since=0.0, last=time.time(), note=None, tried=set())
    down = os.environ.get("SAPIENTASTE_DOWNLOADS") or os.path.expanduser("~/Downloads")

    def arm():                                                    # beside the chat: wait for the next picture that is still missing
        nxt = next((j["id"] for j in js if not done(folder, j)), None); st.update(slot=nxt, since=time.time() if nxt else 0.0)

    def put(job, src):
        with lock:
            files = take(folder, job, src); st.update(note=None, last=time.time())
            if st["slot"] == job["id"]: st["slot"] = None
            if beside: arm()
        print("IN  " + job["id"] + "  " + "  ".join(os.path.relpath(f) for f in files), flush=True)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def out(self, body, kind="application/json", code=200):
            body = body if isinstance(body, bytes) else (json.dumps(body) if kind == "application/json" else body).encode()
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer")): self.send_header(k, v)
            self.end_headers(); self.wfile.write(body)
        def ours(self, k):                                        # only this page, on this computer: the right address and the right key
            return self.headers.get("Host") == f"127.0.0.1:{srv.server_port}" and secrets.compare_digest((k or "").encode(), key.encode())
        def do_GET(self):
            path, _, q = self.path.partition("?"); k = dict(x.split("=", 1) for x in q.split("&") if "=" in x).get("k") or self.headers.get("X-Key")
            if not self.ours(k): return self.out({"ok": False}, code=403)
            if path == "/": return self.out(html(folder, js, True, key, beside), "text/html; charset=utf-8")
            if path == "/state": return self.out(dict(done={j["id"]: stamp(folder, j) for j in js}, note=st["note"]))
            j = by.get(path[5:]) if path.startswith("/see/") else None
            if j and done(folder, j): return self.out(open(os.path.join(folder, "drops", j["id"] + ".png"), "rb").read(), "image/png")
            self.out({"ok": False}, code=404)
        def do_POST(self):
            if not self.ours(self.headers.get("X-Key")): return self.out({"ok": False}, code=403)
            size = int(self.headers.get("Content-Length") or 0); what, _, jid = self.path[1:].partition("/"); j = by.get(jid)
            if not j or size > 60_000_000: return self.out({"ok": False, "why": "That file is too big."}, code=400)
            body = self.rfile.read(size); st["last"] = time.time()
            if what == "started": st.update(slot=jid, since=time.time(), note=None); return self.out({"ok": True})
            with tempfile.NamedTemporaryFile(suffix=".img", delete=False) as t: t.write(body)
            try: put(j, t.name); self.out(dict(ok=True, v=stamp(folder, j)))
            except Refused as e: self.out(dict(ok=False, why=str(e), fix=e.fix))
            finally: os.unlink(t.name)

    def look():
        """The person saved the picture: only a new ChatGPT or Gemini picture in Downloads, only after their click (or, beside the chat, after the page started), nothing else is opened."""
        slot = st["slot"]
        if not slot: return
        try: names = [e for e in os.scandir(down) if re.match(r"(ChatGPT Image|Gemini_Generated_Image).*\.(png|webp|jpe?g)$", e.name, re.I) and e.stat().st_mtime > st["since"] and e.path not in st["tried"]]
        except OSError: return
        for e in sorted(names, key=lambda e: e.stat().st_mtime):
            if time.time() - e.stat().st_mtime < 0.7: continue    # still being written
            st["tried"].add(e.path)
            try: put(by[slot], e.path)
            except Refused as r:
                st["note"] = dict(id=slot, why=str(r), fix=r.fix)
                print(f"NOT USED  {slot}  {r}" + (f"\nTell the person to paste this in the same chat: {r.fix}" if r.fix else ""), flush=True)
            return

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/?k={key}"
    if beside:
        arm(); left = [j for j in js if not done(folder, j)]
        print(f"PAGE  {url}\n1. Open https://chatgpt.com/ in the browser panel beside the chat (a tab already on it: bring it forward, never reload it). 2. Open PAGE in a second tab, ChatGPT stays in front."
              f"\n3. Reply with these prompts, each in its own code block, in this order, and never read, click or type in the ChatGPT tab.\n", flush=True)
        for j in left: print(f"=== {j['title']}\n{j['prompt']}\n", flush=True)
    else: print(f"PAGE  {url}\nTell the person: \"A page is open with {len(js)} prompt{'s' if len(js) != 1 else ''}. Click, let ChatGPT draw, paste the picture back.\" Go on building meanwhile.", flush=True)
    if show: webbrowser.open(url)
    try:
        while not all(done(folder, j) for j in js) and time.time() - st["last"] < minutes * 60: look(); time.sleep(1)
        time.sleep(3)                                             # the page shows its last state first
    except KeyboardInterrupt: pass
    srv.shutdown()


def status(folder, js):
    miss = [j["id"] for j in js if not done(folder, j)]
    print(f"{len(js) - len(miss)} of {len(js)} in" + (f". Missing: {', '.join(miss)}" if miss else ". All in: place them, trace what moves (trace_art.py), then check the screen"))
    return 1 if miss else 0


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("check", "prompts", "page", "take", "status"): print(__doc__); return 2
    d = load(a[1]); folder = os.path.dirname(os.path.abspath(a[1])); js = jobs(d)
    if a[0] == "check": print(f"OK  {len(js)} prompts ready: {', '.join(j['id'] for j in js)}"); return 0
    if a[0] == "status": return status(folder, js)
    with open(os.path.join(folder, "art-prompts.md"), "w", encoding="utf-8") as f:   # kept for later: the same words, readable
        f.write("# Picture prompts\n\n" + "\n\n".join(f"## {j['title']} → drops/{j['id']}.png\n\n```\n{j['prompt']}\n```" for j in js) + "\n")
    if a[0] == "prompts":
        for j in js:
            if not done(folder, j): print(f"=== {j['id']} · {j['title']} · {j['where']}\n{j['prompt']}\n")
        print(f"Make the first one, look at it, then the rest with the first one attached as the style to match. Each finished file: python3 {os.path.basename(__file__)} take {a[1]} <slot> <file>"); return 0
    if a[0] == "take":
        j = next((j for j in js if len(a) > 3 and j["id"] == a[2]), None)
        if not j: sys.exit("usage: take <list> <slot> <file>; slots: " + ", ".join(j["id"] for j in js))
        try: print("IN  " + "  ".join(os.path.relpath(f) for f in take(folder, j, a[3])))
        except Refused as e: print(f"NOT USED  {e}" + (f"\nAsk again: {e.fix}" if e.fix else "")); return 1
        return 0
    if "--static" in a:                                           # no local page possible (a cloud machine, a locked sandbox)
        f = os.path.join(folder, "pictures.html"); open(f, "w", encoding="utf-8").write(html(folder, js, False)); print(f"PAGE  {f}"); return 0
    serve(folder, js, float(a[a.index("--minutes") + 1]) if "--minutes" in a else 45, not {"--no-open", "--beside"} & set(a), "--beside" in a)
    return status(folder, js)


if __name__ == "__main__":
    sys.exit(main())
