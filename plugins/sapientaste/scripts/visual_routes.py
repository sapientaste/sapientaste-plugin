#!/usr/bin/env python3
"""Sapientaste · which ways can THIS setup make pictures? Prints them in the order to offer: ChatGPT, Higgsfield, code.

  python3 visual_routes.py [--tools "comma list of the agent's own tool names"]

The agent passes its own tool names (it knows them; a script can't see them). Codex on this computer is found by itself:
its built-in image tool makes the picture with the person's ChatGPT plan. Ask the person ONCE which one to use
(sapientaste:assets part 0), with all three choices; the first use needs their yes, it is their account.
"""
import json, shutil, subprocess, sys

tools = sys.argv[sys.argv.index("--tools") + 1].lower() if "--tools" in sys.argv and sys.argv.index("--tools") + 1 < len(sys.argv) else ""
names = [t.strip() for t in tools.split(",") if t.strip()]


def codex_ready():
    if not shutil.which("codex"): return False
    try: r = subprocess.run(["codex", "login", "status"], capture_output=True, text=True, timeout=15)
    except Exception: return False
    return r.returncode == 0 and "not logged" not in (r.stdout + r.stderr).lower()


own = next((t for t in names if not t.startswith("mcp__") and any(k in t for k in ("image_gen", "imagegen", "image_generation", "generate_image", "dall"))), None)
hf = next((t for t in names if "higgsfield" in t and "generate" in t), None)
other = next((t for t in names if t.startswith("mcp__") and any(k in t for k in ("recraft", "fal", "replicate", "ideogram", "magnific")) and ("generate" in t or "image" in t)), None)
if own: gpt = dict(ready=True, how=f"your own image tool ({own}): nothing to connect" + (" (in Codex this is ChatGPT's)" if "gen" in own else ""))
elif codex_ready(): gpt = dict(ready=True, how='through Codex on this computer: codex exec --skip-git-repo-check -s workspace-write "Use your built-in image tool once, not code. Save it as <absolute path>.png. <prompt>" < /dev/null (about 1 minute a picture)')
else: gpt = dict(ready=False, how="they paste the prompt at https://chatgpt.com and save the picture as .sapientaste/drops/<slot>.png")
hig = dict(ready=True, how=f"connected: {hf} (their credits)") if hf else dict(ready=False, how="add the MCP server https://mcp.higgsfield.ai/mcp (Claude Code: claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp, then /mcp to sign in; paid plan), or they paste the prompt at https://higgsfield.ai")
out = [dict(choice=1, tool="ChatGPT", **gpt), dict(choice=2, tool="Higgsfield", **hig)]
if other: out.append(dict(choice="also", tool="their connected image tool", ready=True, how=other))
out.append(dict(choice=3, tool="code", ready=True, how="style_preview.py --palette <app hexes>: simple shapes and 3D only, plainer; also the stand-in while there is no answer"))
print(json.dumps(dict(ask="1) ChatGPT (recommended) 2) Higgsfield 3) code. Ask once, never pick code for them.", ways=out, never="the person's clipboard, or searching their home or other apps' folders for a file"), indent=1))
