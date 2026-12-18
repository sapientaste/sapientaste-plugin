#!/usr/bin/env python3
"""Sapientaste · "Save this style": write the picked visual style into .sapientaste/profile.md so EVERY later visual
in the app follows it (empty states, success, paywall, onboarding, icons' companions).

  python save_style.py --name "Soft 3D" --kind clay --palette "#016DF4,#FEB502,#111111,#FFFFFF" \
     --outline none --shading "soft 3D, top-left light, soft contact shadow" --mood "calm, warm" \
     --route code|native|mcp|api|browser --prompt "<the style prompt that made it>" [--preview path] [--profile .sapientaste/profile.md]
Replaces the "## Visual style" section if it exists.
"""
import argparse, datetime, os, re

ap = argparse.ArgumentParser()
for f in ("name", "kind", "palette", "outline", "shading", "mood", "route", "prompt", "preview"):
    ap.add_argument(f"--{f}", default="")
ap.add_argument("--profile", default=".sapientaste/profile.md")
a = ap.parse_args()
os.makedirs(os.path.dirname(a.profile) or ".", exist_ok=True)
s = open(a.profile).read() if os.path.exists(a.profile) else "# Sapientaste design profile\n"
block = f"""## Visual style (picked {datetime.date.today().isoformat()})
- **Style:** {a.name} ({a.kind}) · mood: {a.mood}
- **Palette:** {a.palette} — art hue first; UI stays neutral, the art carries the colour
- **Outline:** {a.outline} · **Shading / shadow:** {a.shading}
- **Made by:** {a.route}{f" · preview: {a.preview}" if a.preview else ""}
- **Prompt skeleton (reuse for every visual, change only the subject):** {a.prompt}
- **Rules:** every visual slot uses this style; one style for the whole app; check each with visual_check.py; trace
  generated art to SVG (trace_art.py) so it can animate.
"""
if re.search(r"(?m)^## Visual style", s):
    s = re.sub(r"(?ms)^## Visual style.*?(?=^## |\Z)", block + "\n", s)
else:
    s = s.rstrip() + "\n\n" + block
open(a.profile, "w").write(s)
print(f"saved to {a.profile}")
