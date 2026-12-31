#!/usr/bin/env python3
"""Sapientaste · which ways can THIS setup make pictures? Prints them in the order to offer: ChatGPT, Higgsfield, code.

  python3 visual_routes.py [--tools "comma list of the agent's own tool names"]

The agent passes its own tool names (it knows them; a script can't see them). An agent with no image tool never works inside
the person's ChatGPT: picture_page.py hands them the prompt and takes the picture back. Ask the person ONCE which one to use
(sapientaste:assets part 0), with all three choices; the first use needs their yes, it is their account.
"""
import json, sys

tools = sys.argv[sys.argv.index("--tools") + 1].lower() if "--tools" in sys.argv and sys.argv.index("--tools") + 1 < len(sys.argv) else ""
names = [t.strip() for t in tools.split(",") if t.strip()]


own = next((t for t in names if not t.startswith("mcp__") and any(k in t for k in ("image_gen", "imagegen", "image_generation", "generate_image", "dall"))), None)
hf = next((t for t in names if "higgsfield" in t and "generate" in t), None)
other = next((t for t in names if t.startswith("mcp__") and any(k in t for k in ("recraft", "fal", "replicate", "ideogram", "magnific")) and ("generate" in t or "image" in t)), None)
if own: gpt = dict(ready=True, how=f"your own image tool ({own}): nothing to connect; prompts from picture_page.py prompts" + (" (in Codex this is ChatGPT's)" if "gen" in own else ""))
else: gpt = dict(ready=True, how="a browser panel beside the chat (Claude desktop app) -> picture_page.py page .sapientaste/pictures.json --beside in the background, and open https://chatgpt.com/ in the panel yourself in the same turn (only open it, never read, click or type there). No panel -> python3 picture_page.py page .sapientaste/pictures.json (in the background). One click copies the prompt and opens ChatGPT, they paste the picture back")
hig = dict(ready=True, how=f"connected: {hf} (their credits)") if hf else dict(ready=False, how="add the MCP server https://mcp.higgsfield.ai/mcp (Claude Code: claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp, then /mcp to sign in; paid plan), or the picture page: they paste the prompt at https://higgsfield.ai")
out = [dict(choice=1, tool="ChatGPT", **gpt), dict(choice=2, tool="Higgsfield", **hig)]
if other: out.append(dict(choice="also", tool="their connected image tool", ready=True, how=other))
out.append(dict(choice=3, tool="code", ready=True, how="style_preview.py --palette <app hexes>: simple shapes and 3D only, plainer; also the stand-in while there is no answer"))
print(json.dumps(dict(ask="1) ChatGPT (recommended) 2) Higgsfield 3) code. Ask once, never pick code for them.", ways=out, never="anything on chatgpt.com beyond opening it, the person's clipboard, or searching their home or other apps' folders for a file"), indent=1))
