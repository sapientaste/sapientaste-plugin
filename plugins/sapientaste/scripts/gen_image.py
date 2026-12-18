#!/usr/bin/env python3
"""Sapientaste · generate a visual with the person's OWN image-API key (when their AI tool has no image generator).

  python gen_image.py --provider openai|gemini|recraft --prompt "..." --out hero.png [--n 1] [--size 1024x1024]
                      [--model …] [--transparent] [--dry-run]
Keys are read from the environment only (never printed, never written to files):
  openai  → OPENAI_API_KEY   (default model gpt-image-1; transparent background supported)
  gemini  → GEMINI_API_KEY or GOOGLE_API_KEY   (default model gemini-2.5-flash-image)
  recraft → RECRAFT_API_KEY  (default model recraftv3, style vector_illustration → returns SVG: no tracing needed)
`--provider auto` picks the first key it finds in that order. --dry-run shows the request without sending it.
Ask the person before the first paid call: say which provider, how many images, and that it uses their key.
"""
import argparse, base64, json, os, sys, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--provider", default="auto"); ap.add_argument("--prompt", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--n", type=int, default=1); ap.add_argument("--size", default="1024x1024"); ap.add_argument("--model")
ap.add_argument("--transparent", action="store_true"); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

KEYS = {"openai": ["OPENAI_API_KEY"], "gemini": ["GEMINI_API_KEY", "GOOGLE_API_KEY"], "recraft": ["RECRAFT_API_KEY"]}
def key(p): return next((os.environ[k] for k in KEYS[p] if os.environ.get(k)), None)
prov = a.provider
if prov == "auto":
    prov = next((p for p in ("openai", "gemini", "recraft") if key(p)), None)
    if not prov:
        print(json.dumps({"error": "no image API key found (OPENAI_API_KEY, GEMINI_API_KEY / GOOGLE_API_KEY, RECRAFT_API_KEY) — "
                                   "use code-built previews (style_preview.py) or the person's browser instead"})); sys.exit(2)
k = key(prov)
if not k and not a.dry_run:
    print(json.dumps({"error": f"{prov}: no key in {' / '.join(KEYS[prov])}"})); sys.exit(2)


def post(url, body, headers):
    if a.dry_run:
        h = {x: ("***" if x.lower() in ("authorization", "x-goog-api-key") else v) for x, v in headers.items()}
        print(json.dumps({"dry_run": True, "provider": prov, "url": url, "headers": h, "body": body}, indent=1)); sys.exit(0)
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={**headers, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


outs = []
base, ext = os.path.splitext(a.out)
def name(i, e=None): return a.out if a.n == 1 and not e else f"{base}{'' if a.n == 1 else f'-{i + 1}'}{e or ext}"

if prov == "openai":
    body = {"model": a.model or "gpt-image-1", "prompt": a.prompt, "size": a.size, "n": a.n}
    if a.transparent:
        body["background"] = "transparent"
    r = post("https://api.openai.com/v1/images/generations", body, {"Authorization": f"Bearer {k}"})
    for i, d in enumerate(r.get("data", [])):
        open(name(i), "wb").write(base64.b64decode(d["b64_json"])); outs.append(name(i))
elif prov == "gemini":
    model = a.model or "gemini-2.5-flash-image"
    for i in range(a.n):
        body = {"contents": [{"parts": [{"text": a.prompt}]}], "generationConfig": {"responseModalities": ["IMAGE"]}}
        r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body, {"x-goog-api-key": k})
        for part in r["candidates"][0]["content"]["parts"]:
            if "inlineData" in part:
                open(name(i), "wb").write(base64.b64decode(part["inlineData"]["data"])); outs.append(name(i)); break
elif prov == "recraft":
    body = {"prompt": a.prompt, "model": a.model or "recraftv3", "style": "vector_illustration", "size": a.size, "n": a.n,
            "response_format": "url"}
    r = post("https://external.api.recraft.ai/v1/images/generations", body, {"Authorization": f"Bearer {k}"})
    for i, d in enumerate(r.get("data", [])):
        p = name(i, ".svg"); urllib.request.urlretrieve(d["url"], p); outs.append(p)
print(json.dumps({"provider": prov, "files": outs}))
