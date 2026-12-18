#!/usr/bin/env python3
"""Sapientaste · which ways can THIS setup make pictures? Prints the routes in the order to use them.

  python visual_routes.py [--tools "comma list of the agent's own tool names"]

The agent passes its own tool names (it knows them; a script can't see them) so routes 1–2 can be detected:
  1 native   the AI tool generates images itself (Codex / ChatGPT image tool: a tool named like image_gen / imagegen)
  2 mcp      a connected image service (tool names containing higgsfield, recraft, fal, replicate, … generate_image)
  3 api      the person's own key in the environment (OPENAI_API_KEY, GEMINI_API_KEY / GOOGLE_API_KEY, RECRAFT_API_KEY)
             → gen_image.py
  4 browser  a browser the agent can drive (claude-in-chrome / built-in browser tools) → the person's own
             ChatGPT / Higgsfield / Magnific tab, signed in by them
  5 code     ALWAYS available: style_preview.py draws real style options in the app's palette (no network, no key)
Show the person the route that will be used and, for 2–4, that it uses THEIR account / credits — ask before the first call.
"""
import json, os, sys

tools = ""
if "--tools" in sys.argv:
    tools = sys.argv[sys.argv.index("--tools") + 1].lower()
routes = []
if any(t in tools for t in ("image_gen", "imagegen", "generate_image_native", "dall")) and "mcp__" not in tools.split("image_gen")[0][-6:]:
    routes.append({"route": "native", "how": "use your own image tool: 3–6 style options from the style prompts"})
mcp = [t for t in tools.split(",") if t.strip().startswith("mcp__") and any(s in t for s in ("higgsfield", "recraft", "fal", "replicate", "ideogram", "magnific")) and ("generate" in t or "image" in t)]
if mcp:
    routes.append({"route": "mcp", "how": f"connected image service: {mcp[0].strip()} (uses the person's credits — ask first)"})
keys = [p for p, ks in (("openai", ["OPENAI_API_KEY"]), ("gemini", ["GEMINI_API_KEY", "GOOGLE_API_KEY"]), ("recraft", ["RECRAFT_API_KEY"]))
        if any(os.environ.get(k) for k in ks)]
if keys:
    routes.append({"route": "api", "how": f"gen_image.py --provider {keys[0]} (their key; recraft returns SVG)", "providers": keys})
if any(s in tools for s in ("claude-in-chrome", "claude_browser", "browser_navigate", "computer_use", "playwright")):
    routes.append({"route": "browser", "how": "open the person's own ChatGPT (https://chatgpt.com), Higgsfield (https://higgsfield.ai) or Magnific (https://magnific.ai) tab (they sign in), type the style prompt with the browser tool (never the clipboard), save with the page's download button and look only in ~/Downloads"})
routes.append({"route": "code", "how": "style_preview.py --palette <app hexes> → 6 code-drawn styles (always works)"})
print(json.dumps({"never": "the person's clipboard (no copy, paste, read or write) and searching their home or other apps' folders for a file", "first_build": "code (always: every picture slot is drawn in code first)", "use_after_image_tool_ask": routes[0]["route"], "routes": routes}, indent=1))
