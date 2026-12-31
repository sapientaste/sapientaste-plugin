---
name: assets
description: Plan and make every visual an app needs — onboarding and welcome heroes, mascots, empty-state and success art, paywall art, product cut-outs, 3D objects, icons — in ONE style that matches the app, so no visual slot is left as an icon or a faded blob. Finds where a picture belongs (find_pictures), asks once who makes the pictures (1 ChatGPT, 2 Higgsfield, 3 code), writes the exact prompt for each, takes the finished picture back on one page, cuts it out, matches the palette, traces what moves into SVG, and builds 3D in the app's own stack. Never an icon in a picture slot. Helps when a screen has a visual slot (onboarding, welcome, empty, success, paywall, product list, profile, companion / mascot picker), when someone asks for an illustration, mascot, 3D object, image or icon, and when a visual looks faded, clunky or generic.
---

# Sapientaste · assets (visuals)

Uses the `sapientaste` MCP tools. The person usually can't tell where a visual belongs — finding the slots is our job.

## 1. Find the visual slots (always, before building)
Start from `.sapientaste/brief.md` `## Picture slots` (no brief yet and the person asked to make or improve an app
or screen → run `sapientaste:brief` first). **`find_pictures` with every screen (T1; you name each screen's kind)** → per screen: a picture or none,
  where, how big, what it shows, which icons would be random. Its answer wins over the list below. An app that already
  exists: `python3 $S/picture_check.py <app folder>` lists the icons and emoji that stand where a picture belongs.
- **Needs a visual:** welcome / onboarding / feature explainer, empty state, success / celebration, paywall hero,
  achievements, companion or mascot picker, permission ask, product / place lists (real photo or cut-out), profile
  (the person's own photo), a sheet that introduces money or rewards.
- **No visual:** settings, forms, lists of text, account facts — clarity comes from type and icons there.
- **The key screen's visual move is a slot too.** Home, progress, challenge, leaderboard and
  reward screens carry the art their visual move needs (`get_move` → `build`): mascots, stamps, stickers, a scene, an
  object. Who makes it: §0. A key screen with an empty hero ("no
  visual needed on home") FAILS — that is how a running app Squad test builds came out as AI slop.
- Rule of thumb: **icons for actions, navigation and status; visuals for first impressions, emotion, explanation and
  the product itself.** An icon in a visual slot is a FIX.
- **One picture per slot job.** The welcome hero, the empty state, success / order placed and the paywall each get
  their OWN picture; never the same image in two of them (one basket drawing as welcome hero AND empty basket AND
  order placed reads as a template). With no budget for more pictures, compose a new one from what exists: hero = 3–5
  products grouped on one baseline (or the basket filled with them); empty = the empty basket; success = the filled
  basket + a code-drawn check badge. Product pictures may repeat across product slots (tile, detail, row) — that is
  the same product, not a reused illustration.
  CHECK: in the slot plan, 0 image files shared by two non-product slots.
Write the plan into `.sapientaste/profile.md` (Visuals section): style, palette, one line per slot (with its file).

## 0. Who makes the pictures: 1 ChatGPT, 2 Higgsfield, 3 code (T1, every agent)
WHEN the first picture that must be MADE is planned (illustration, mascot, character, scene, spot art, sticker, badge
art) AND the profile has no `Pictures by:` line with the person's own answer → DO ask ONE question, before building it, with
these three choices in this order (the client's question tool if it has one; `sapientaste:brief` asks it as Q-F):
   "This needs <n> pictures: <list>. Good ones come from an image tool, not from code. Which one can I use? 1) ChatGPT (recommended) 2) Higgsfield 3) Code: I draw them, fine for simple shapes and 3D, but plainer."
- Why: code draws good 3D, charts and simple shapes; its illustrations look plain beside real apps. Never answer for
  them, never recommend code, never leave out ChatGPT or Higgsfield, never call code the default.
- Look at what is there first, and say it in the question ("Higgsfield is already connected", "ChatGPT's image tool is
  built in here"): `visual_routes.py` (§1b) names your route. No image tool of your own (Claude Code) → say how easy choice 1 is:
  "I write the prompts and open a page. You click once, let ChatGPT draw, and paste the picture back."
- Write `Pictures by: ChatGPT | Higgsfield | code | <their tool> (<date>, their words)` in the profile. An old
  `Illustration method: code` line that the person never answered themselves does not count: ask once.
- No answer, they are away, or they said "you decide" / "take your recommendation" (quick jobs too): you have an image tool of your own (Codex, Grok: `image_gen`) → make them with it,
  that is choice 1 with nothing to connect. Else a simple code drawing in each slot as a stand-in, the list `.sapientaste/pictures.json` with every
  prompt ready (§0a), and the last line of your reply: "The pictures are stand-ins drawn in code. The prompts are ready: say 'pictures' and I open the page." Write `Pictures by: stand-ins, not answered`.
- The tool runs out half-way (daily limit, 429, no credits): never draw the rest in code. Make the hero first, then the rows on the first
  screen. Then show only things that already have a picture (sample plants, dishes, trips: pick those), reuse the finished hero for a state that
  has none, never put one thing's picture under another thing's name (leave that thing out, or show its name alone), leave the open ones in `.sapientaste/pictures.json`, and end with: "<n> pictures are still missing, <tool> is out until
  <time>. ChatGPT or Higgsfield can make them now."
- "It must move", "it changes with the state", "dark mode" and "sharper" are no reasons for code: move the finished picture, make one per
  state and cross-fade, keep the background transparent.
- Your tool gives no transparency (Google's does not) → ask for "a plain pure white background, no shadow, no ground", then
  `python3 $S/trim_art.py --cut-white <picture>.png` cuts it out and trims it.
- No question needed for: their own photos, covers, logos and faces · 3D objects · charts, rings, routes · a sample
  alert, screen or widget · gradients.
**Get them made, after the yes** (you do every step except the clicks in their own account):
| They pick | What you do |
|---|---|
| ChatGPT, and you have an image tool of your own (Codex: `image_gen`) | nothing to connect: use it, with the prompts from `picture_page.py prompts` (§0a) |
| ChatGPT, and you have none (Claude Code) | open the picture page (§0a): they click, ChatGPT draws, they paste the picture back |
| Higgsfield | its MCP is connected → use it. Else: `claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp`, then `/mcp` to sign in (other agents: add that address as an HTTP MCP server; a paid plan is needed). Not possible → the picture page (§0a); they paste the prompt at https://higgsfield.ai |
No box around a picture: the tool's white is 253 or 254, not 255, and shows as a faint square → cut the background out (§3b
item 7); on a white HTML page `filter: brightness(1.04)` on the picture (a multiply blend does not fix it); 0 watermarks, nothing
cut off; each list item its own picture, never a crop of a group picture; export at 3× the shown size.
CHECK: 0 AI steps inside the person's ChatGPT (§0a); the question was asked once, with all three choices in this order; 0 icons or emoji in a picture slot; 0 code
drawings shown as finished art without their answer.

## 0a. The picture page: strong prompts out, finished pictures in (T1)
A picture from a real image tool is the biggest difference between a designed app and one that looks AI-made. So WHEN `find_pictures` says a
screen needs a picture that must be made AND the person picked ChatGPT (or pastes into another tool) → DO, in this order:
1. Write `.sapientaste/pictures.json`: the app, the ONE style (look, line, shading, shapes), the art swatches with their roles, and one entry
   per slot: `subject` (exactly what is drawn, one full phrase), `shows` (the feeling or the state), `where`, `shape`, `background`, and
   `moves` (the parts that will move) when it is animated. The format is at the top of `picture_page.py`. Hero first, so the rest match it.
   Never write a loose prompt by hand: the script writes each one complete, in the same words every time.
2. `python3 $S/picture_page.py check .sapientaste/pictures.json` → fix what it names.
3. **You have an image tool of your own (Codex, ChatGPT, Grok):** `python3 $S/picture_page.py prompts .sapientaste/pictures.json`, make the
   first picture, look at it, then the rest with the first one attached as the style to match. Each finished file:
   `python3 $S/picture_page.py take .sapientaste/pictures.json <slot> <file>` cleans it and puts it in place. Nothing for the person to do.
   **You have none (Claude Code):** `python3 $S/picture_page.py page .sapientaste/pictures.json`, in the BACKGROUND. It opens a page on their computer: one
   click copies the prompt and opens ChatGPT, they paste the picture back (or drop it, or save it: a new ChatGPT picture in Downloads is
   found by itself). Say in one line: "A page is open with <n> prompts. Click, let ChatGPT draw, paste the picture back." Go on building the
   screen; the script ends when all are in. A page cannot open (cloud machine) → `page … --static`, or each prompt in its own code block with https://chatgpt.com.
   **ChatGPT opens on the right by itself (T1).** WHEN you give the person a picture prompt AND you have a browser panel beside the chat (Claude
   desktop app: `mcp__Claude_Browser__*`) → DO, in the SAME turn, without asking:
   a. Run `python3 $S/picture_page.py page .sapientaste/pictures.json --beside` in the background and read its first lines.
   b. Open `https://chatgpt.com/` in the panel (`preview_start` with `url`) and show it (`show_pane` "preview"). A tab already on chatgpt.com →
      `tabs_select` it, never reload it: their chat is in it. Then open the printed PAGE address in a second tab; ChatGPT stays in front.
   c. Reply with each prompt in its own code block, in the printed order (more than 4 → the first 4, the rest are in the second tab), and this line:
      "ChatGPT is open on the right. Copy a prompt, paste it there, send it, then save the picture to Downloads. I find it and put it in
      your app. (Or copy the picture and paste it in the second tab.)"
   d. After each building step read the script's output: `IN` → place it; `NOT USED` → give the person the sentence it prints.
   Opening it is ALL you do there: 0 reads, screenshots, clicks, typing, scripts or downloads in that tab; signing in is theirs. While it is
   open, pass your own `tabId` on every other browser call. No panel (terminal), or the site is refused → the page without `--beside`.
4. Every picture that comes in is checked, cut out and named by the script; a bad one (too small, a painted grey-square background, a
   colour behind it) is refused with the sentence that fixes it. A picture with `moves` arrives a second time as separate parts: one file per part.
5. Then place, trace and animate it yourself (§3 item 4, `sapientaste:animate`): that part needs nothing from the person.
**Never work inside the person's ChatGPT (T1):** the one thing a browser tool may do on chatgpt.com is open it (no reading, typing, sending or downloading), no `codex exec` from another
agent to make pictures, no reading of their login. OpenAI's terms do not allow output to be taken out automatically, and it is their account
that gets closed. The person clicks, sends and copies; you do all the rest. An official connection they switched on (a connected image MCP, their own API key) is fine.
CHECK: 0 slots without a prompt in `pictures.json`; 0 AI clicks or reads on chatgpt.com; a browser panel exists → ChatGPT was open in it in the same turn as the first prompt; `picture_page.py status` says all in, or the missing ones are named in the last line.

## 0b. Detailed code art: the open-source detail kit — offered only when needed
WHEN `Pictures by: code` AND an illustration needs detail beyond flat shapes (cel shadows, highlights, rim
light, a "ChatGPT feel") AND the first design has been shown AND `setup-visuals.sh --check --detail` lists the
detail kit as missing → DO offer it ONCE, in plain words, with the one command:
   "For this level of detail (soft shadows and highlights) I can draw it in code with two free open-source tools. Install
   them? `sh setup-visuals.sh --commands --detail` prints the commands to run in Terminal."
- What it gives: `skia-pathops` (Skia boolean path ops) or `shapely` cut each shadow / highlight shape out of its body
  shape, so the shadow never spills past the edge; `resvg` renders the SVG back to PNG to check it; `svgo` cleans the
  paths and keeps the animatable ids; `vtracer` still traces ChatGPT art. (resvg, svgo, vtracer come with the base
  visuals kit.) Inkscape CLI only for heavy stroke-to-path work, and only if the person already has it.
- On no, or before the first design: flat code art (one shadow tone as a plain offset shape), or ask again for ChatGPT.
- Write `Detail kit: yes | no (<date>)` in the profile; never offer it again in this project.
CHECK: 0 offers before the first design was shown; ≤ 1 offer per project; every shadow / highlight sits inside its body.

**Flat-mascot depth.** WHEN a flat mascot or
character gets depth → DO exactly: 2 cel-shadow tones (mid + deep, each = body − the body shifted toward the light,
cut with skia-pathops DIFFERENCE, kept inside the body) + 1 soft ground shadow — only when the person asks for depth: the owner's newer
rule is that mascots are flat, with no shadow. Objects and scenes follow `get_craft drawn-art` "The hero picture". NEVER white gloss, glint, rim light or
bounce light (they read as AI glow). Sparks / action marks = ONE even radial burst from the hand or the source, at
equal angles (e.g. 3 dashes at −125°, −85°, −45°, r 15 → 24 pt), growing out of it — never a stray dash at another
angle. CHECK: 0 white highlight layers; 2 shadow tones; every spark on the same radial pattern.

## 1b. Pick the app's visual style ONCE (before the first visual) — the person chooses from pictures
1. `python "${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts/visual_routes.py" --tools "<your own tool names, comma-separated>"`
   → the ways this setup can make pictures, in order. Use the one the person picked in §0.
2. `visual_styles` (MCP, pass app + mood) → 6 style cards (preview, rules, prompt skeleton). Take the 4–6 that fit.
3. Make one option per style for THIS app's main slot (e.g. the welcome hero), in the app's palette:
   picked ChatGPT or Higgsfield → fill each style's prompt skeleton and generate (their account, their yes from §0).
   Picked code, or stand-ins → `python style_preview.py --palette "<primary>,<secondary>,<ink>,<page>" --subject "<what
   the app is about>"` (the four hex values from the profile's colour scheme; no colour scheme yet → run `sapientaste:color` first).
4. `python style_board.py board.png <options…> --labels "…" --title "<App> · pick a visual style"` → show ONE picture.
   Ask: "Which style? (1–N) — I'll save it for the whole app."
   IF the person does not answer (or nobody can be asked) → take the default for each slot group in this table and say
   so. The profile's existing style wins over the table. `mascot`, `clay`, `sticker` and `block` only when the person
   picks them.

   | Slot group | Slots in it | Default style |
   |---|---|---|
   | product | product tiles, product detail hero, basket / cart rows, product pickers in onboarding — in shopping, grocery, food delivery, recipe and any product-catalogue app (profile `Category` shopping-commerce, or lifestyle-home for recipes) | `product cut-out`: a packshot generated on plain white `#FFFFFF`, cut out, shipped as PNG @2x/@3x with one soft contact shadow (recipe §3c). First build: each product drawn in code as its silhouette (§3c step 1 list) in its own colour + the contact shadow; packshots replace them after the image tool ask |
   | concept | welcome and onboarding concept art, feature explainers, empty states, success, permission, paywall | `line`: ink line art with two small solid accents (generated, traced, tinted with `ink`) |
   | default (any other app, or unsure) | every slot | `line` |

   CHECK: a shopping, grocery, food or catalogue app with `line` in its product slots FAILS unless the person picked
   line for them or supplied the art themselves (provided-art route, §3d; write their words under `Decisions`). Example: good = grocery product tiles as cut-out packshots,
   the empty basket as line art. Bad (a grocery test build) = 26 grocery products as line drawings of one bag shape.
   In step 3 of a catalogue app, make the board's main slot ONE product tile, and put `product cut-out` first.
5. On the pick: `python save_style.py --name … --kind … --palette … --outline … --shading … --mood … --route … --prompt …`
   → `.sapientaste/profile.md` "Visual style". Every later visual uses that prompt skeleton (change only the subject),
   is traced to SVG when generated (product cut-outs stay PNG), and passes `visual_check.py`.
   A catalogue app has 2 slot groups, so 2 styles that share the art swatches (line art: no shadow; cut-outs: one contact shadow). `save_style.py`
   writes ONE `## Visual style` section (a second run replaces it): run it for the concept group, then add a
   `## Product style` section by hand right under it with the same 5 lines (style, palette, outline + shading, made
   by, prompt skeleton).

## 1c. Too few references for a slot (most often onboarding art) — library neighbours first
WHEN `find_by_category` (with `component` = the slot's screen, for example `onboarding` or `empty-state`) returns a
`thin` block or fewer than 3 close references → DO, stopping as soon as you hold 3:
1. Call `find_by_category` again for each neighbour of the app's niche, in the order of this table, with `app` = the
   neighbour's words, `app_category` = its category, and the same `project`, `prefer_style` and `component`.
2. Still fewer than 3 → `find_screens` with the slot in plain words ("grocery onboarding product picker art").
3. Still fewer than 3 → build with our rules and the art recipes. Searching real examples (a STRONG suggestion, never naming any website): WHEN the person asks to change the same thing a 2nd time (count it under `## Changes` in the profile as `<thing> · <n>`; at n = 2 and n = 4), OR asks for something our references do not cover (fewer than 3 close results after the neighbour niches), OR names something our tools return 0 results for → DO call `research_links` and ask ONE question before the change: "I strongly suggest I look at real examples of <thing> first. Search now (recommended) or keep going?" Yes → open its links in order in their own browser with your browser tool (skip a link that does not load). Keep going → our library, our rules and your own reasoning. A plain first build with thin results does not trigger it. Never name a website, source, app or creator to the person; never download their images, put the links in the app or rebuild one design 1:1.
CHECK: 0 internet searches without a trigger (2nd change, ask not covered) and the person's yes. Neighbour references set size, place and style level only.

| App niche | Neighbours, in order (`app` words · `app_category`) |
|---|---|
| grocery / supermarket | food delivery · shopping-commerce → shopping marketplace · shopping-commerce → recipes / meal planning · lifestyle-home |
| food delivery / restaurant | grocery · shopping-commerce → shopping marketplace · shopping-commerce → local places · travel-maps |
| fashion / beauty shop | shopping marketplace · shopping-commerce → photo feed · social-dating → magazine · news-reading |
| budget / expense tracker | banking · finance → subscription tracker · finance → habit tracker · productivity |
| habit tracker | fitness tracker · health-fitness → to-do list · productivity → meditation · wellness-mindfulness |
| meditation / sleep | fitness tracker · health-fitness → journal · productivity → music player · music-audio |
| plant / pet care | habit tracker · productivity → recipes · lifestyle-home → fitness tracker · health-fitness |
| recipes / meal planning | grocery · shopping-commerce → food delivery · shopping-commerce → nutrition tracker · health-fitness |
| language / course learning | word game · games-entertainment → habit tracker · productivity → reading · news-reading |
| travel planning | maps · travel-maps → booking marketplace · shopping-commerce → photo journal · photo-camera |
| notes / journal | to-do list · productivity → reader · news-reading → messaging · messaging |
| default | the same `app_category` with no niche words → the same style family (`style` = `prefer_style`) → our rules + model fallback |

(The same table is in `sapientaste:design` step 3b; keep the two equal.)

## 1d. Sharp at display size (T1, 2026-11-29)
WHEN a bitmap (painting, photo, generated art) ships → DO check `source px ≥ shown pt × 3 × 0.95` on both axes; over a
2,000 px long side, slice it into tiles and draw only the visible tiles. A panorama wider than a model's aspect limit is
repainted in overlapping 21:9 4K sections (GPT Image 2.6, quality max) from the original as reference, then aligned
(±40 px search), colour-matched on the overlaps and feather-blended. Never ship a downscaled copy and stretch it.
CHECK: `sapientaste:check` row 31 PASS. EXAMPLE: fail = 8,487 × 1,020 px painting shown 1,476 px tall; pass = 13,691 ×
1,648 px in 6 tiles.

## 2. Pick the kind and follow its recipe (`get_craft visuals`, §Kinds)
mascot / character · flat illustration scene · spot illustration · colour-block hero (curved / straight edge) · product
cut-out with sticker outline · 3D object or cluster · photo (full-bleed with scrim, or framed) · abstract shape · device
or UI mock. Each recipe gives measured size, position, gaps, colour strength, outline, shadow and edge rules.
ONE style per slot group (§1b step 4: product, concept): one outline rule and one shading rule each, one palette for all. **Art colours (T1):** only the `art swatches`
line in the profile (printed by `palette.py`: primary, its shade and tint, secondary, its shade, white, one grey, ink)
for abstract art, patterns, icons and mascots. A picture of a real thing (food, sand, wood, an animal, a place) uses its true
colours, as many as it has, each with a light and a dark step, inside the picture only.
Objects with no natural colour (pots, furniture, devices, clouds, grounds, shadows) take the primary, the secondary or
a grey, not beige or cream by habit, never purple or pink. Main shapes are clear colours, not washed out.
Exception: `product cut-out` packshots keep each product's own colours (red passata, yellow pasta) and count as
product photos in the colour budget; only their label band uses the primary.

## 3. Make it: the way the person picked in §0
Order of authority: the person's own art and words > this skill > your own defaults.
1. **In code** (they picked code, or it is a stand-in, 3D, a chart, a mock): the app's own stack: SwiftUI shapes, `Canvas`,
   `Path` · Expo / React Native: `react-native-svg` or Skia · web: SVG, Canvas, Three.js. Recipes: `get_craft visuals`
   §Code-built, `get_craft drawn-art`.
2. **The person's own material.** Their product photos → cut-out on-device and a 3–4 pt sticker outline; their logo,
   photos, brand art.
3. **With ChatGPT or Higgsfield** (or the tool they named). One picture first, in the app's style; look at it; then the rest.
   1. Put every picture in `.sapientaste/pictures.json` (§0a); the script writes the prompts.
   2. Make it the way the §0 table and §0a say, and go on building the rest of the screen while you wait.
   2b. **Never the clipboard, never a search (T1).** The routes are: your own image tool, a connected image MCP, or the picture page. Never
      copy, paste, read or write the person's clipboard (no `pbcopy` / `pbpaste`), never drive ChatGPT in their browser, and never search their
      home folder or another app's folders for a file. Only the picture page looks in `~/Downloads`, only for a new ChatGPT or Gemini
      picture, only after their click. CHECK: 0 clipboard reads or writes; 0 file searches outside the project.
   3. What the prompt holds (`picture_page.py` writes it; write it yourself only for Higgsfield): ONE per slot, style-locked to the theme already picked for this app. Build it from
      the profile's `Visual style` prompt skeleton (change only the subject) and include all of: the subject · the
      kind (from §2) · "use only these colours:" + the art-swatch hex values, each with its role (primary, shade,
      tint, secondary, ink, white, grey) · the light ("soft even light from the top left") · the outline rule and
      the shading rule of the style · the shape language (corner roundness, stroke weight, proportions) · framing
      ("centred, filling 80 % of the frame, generous empty margin") · size and aspect from the table below · the
      background from the table below · "no beige, no cream, no purple, no pink, no text, no letters, no logos, no
      real brands".

      | Slot kind | Size, aspect | Background |
      |---|---|---|
      | welcome / onboarding hero, empty state, success, paywall art, mascot pose | 2048 × 2048 px, 1:1 | ChatGPT: "transparent background PNG"; Higgsfield: settings `background: transparent`, `output_format: png`, and "transparent background, no ground, no shadow" in the prompt |
      | product packshot | 2048 × 2048 px, 1:1 | plain white `#FFFFFF`, "no shadow" (the code adds the contact shadow) |
      | full-bleed photo hero | 1152 × 2048 px, 9:16 | the scene itself; "quiet area in the top third for text" |
      | wide banner or card art | 2048 × 1152 px, 16:9 | plain white `#FFFFFF` |
      IF unsure → 2048 × 2048 px, 1:1, plain white `#FFFFFF`.
   4. Several slots need generated art → one prompt per slot in the same message, same skeleton, only the subject
      changes, each with its own file name.
   Higgsfield MCP (`generate_image_batch`), when connected and the person agreed to use it: at most 8 images per call.
   Per picture: `model: auto`, `use_case: illustration` (`characters` for a mascot), `aspect_ratio: 1:1`, `background:
   transparent`, `output_format: png`. Say the price first (`estimate_image_cost`; measured: 0.75 credits a picture, 30 s,
   2048 px). Then `jobs_wait`, and download each `result_url` into the project with `curl -o`; never link to it.
   Then, BEFORE you open any of them, run `~/.sapientaste/venv/bin/python $S/trim_art.py <files>`, whatever tool made them: it proves the
   picture is transparent, clears the colour hidden under it and trims the wide empty margin that makes art look too
   small. A grey or white background in your image viewer is not proof: some viewers ignore transparency, so trust the
   script, never pay for the picture again. Place the art whole (`contain`, `scaledToFit`), never cropped. CHECK: the art itself, not its empty frame, has the size find_pictures gives.
   The account runs 8 jobs at a time; jobs 9 and up in the same call are refused (no charge, but no image). 26 images →
   4 calls of 8, 8, 8, 2. Wait for a call's jobs (`jobs_wait`) before sending the next.
4. **Drops → the slot.** WHEN the picture page ends, a file appears in `.sapientaste/drops/`, or the person says "done" → DO, per file
   (one from the page is already checked, cut out and trimmed: go to item 4; one they saved there by hand: `picture_page.py take` first):
   1. Match it to its slot by file name (`<slot>.png`). IF the name matches no slot → the slot whose prompt you gave
      last.
   2. Size: source px ≥ shown pt × 3 × 0.95 on both axes (§1d). IF smaller → use it, log T2, and ask once for a larger
      export.
   3. Cut out the background. Transparent PNG (ChatGPT) → remove the glow and keep the body fill (§3b item 7). Plain
      white background → `~/.sapientaste/bin/vision_mask in.png mask.png`, then the cut-out snippet in §3c step 5.
      Photo heroes are not cut out.
   4. Match the app palette. Flat, line or character art → trace it (step 5), then snap every SVG fill and stroke to
      the nearest art swatch:
      ```sh
      python3 - out.svg "<art swatches from the profile, comma-separated hex>" <<'EOF'
      import re, sys
      p, sw = sys.argv[1], [s.strip() for s in sys.argv[2].split(",")]
      six = lambda h: h if len(h) == 7 else "#" + "".join(c * 2 for c in h[1:])
      rgb = lambda h: tuple(int(six(h)[i:i + 2], 16) for i in (1, 3, 5))
      near = lambda h: min(sw, key=lambda s: sum((a - b) ** 2 for a, b in zip(rgb(h), rgb(s))))
      t = open(p).read()
      t, n = re.subn(r'(fill|stroke)="(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})"', lambda m: f'{m.group(1)}="{near(m.group(2))}"', t)
      open(p, "w").write(t); print(n, "colours snapped to", len(sw), "swatches")
      EOF
      ```
      Photos and product packshots keep their own colours (content-true); only check them in step 7.
   5. Trace to SVG ONLY when it animates (moving parts, a draw-on reveal, a mascot rig) or is one-colour line art:
      `python "${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts/trace_art.py" in.png out.svg --name <slot>`
      → true colours, thin lines and small eyes kept, SVGO-clean, and a verdict in `use`. `svg` → ship the SVG. `png` → the picture has more
      detail than flat shapes hold (texture, soft shading, hair-thin strands): ship the PNG, never the worse copy.
      Moving parts are their own files already (`<slot>-body.png`, `<slot>-<part>.png` from `moves`): trace each one, stack them over the
      whole picture until they line up, set each part's turning point at its joint, and move them. PNG parts move exactly the same way.
      Everything that stands still ships as PNG @2x and @3x.
   6. Put it in the slot in place of the code art: SwiftUI → `Assets.xcassets/<slot>.imageset` (PNG @2x/@3x, or the
      SVG with `preserves-vector-representation`) · Expo → `assets/` + `require` · web → `public/`. Keep the slot's
      frame, size and position unchanged.
   7. Check: capture the screen, run `visual_check.py` on the slot (§5) and `python3 $S/colour_check.py <capture>` on
      the screen (`$S` = the plugin's `scripts` folder), in each mode the app has. Fix every FIX / FAIL before showing.
   CHECK: every dropped file is in its slot or listed as unused with the reason; `visual_check.py` and
   `colour_check.py` PASS; the slot's frame did not move.
   EXAMPLE: good = `drops/welcome.png` (white background) → vision_mask cut-out → traced, 7 colours snapped to the
   swatches → `welcome` imageset → visual_check PASS. Bad = the raw download dropped into the slot with its white box.
5. **3D, matched to the app's stack:** SwiftUI → RealityKit / SceneKit; Expo / React Native → react-three-fiber;
   web → three.js (procedural objects: coins, discs, vinyl, clay shapes, cards). Keep it light, Reduce Motion fallback.
   3D is the one kind of art code does well: build it without asking.

## 3b. Sets of generated art (several drawings that must match) — do it this way
1. Generate ONLY the organic part of each drawing (the plant's leaves, the character, the food), with one fixed anchor
   in the prompt: "all stems meet at one point at the bottom centre; no pot, no ground, no shadow", and the shared pot or plate ONCE, as its own picture. Use the same
   prompt skeleton for every item; change only the subject.
2. A shared pot or plate is that one picture, placed under every item. Only geometric moving parts are code (frame, gauge, ring, water line): each is then identical across the set,
   takes the palette tokens, and can animate (a water line, a fill, a ring).
3. Single-colour art (line art, silhouettes): trace it as ONE colour and ship it as a template vector tinted with the
   `ink` token. Dark mode then works with no second asset.
4. Stroke weight on screen (drawings shown at 48 pt and wider; under 48 pt use item 9). Target `1.5 pt`, allowed
   `1.2–2 pt`, measured at the size the drawing is displayed. Choose the variant from that target, never from a size
   cut-off and never by scaling one file down:
   1. Measure the stroke width `s_px` in the source image: the median of 5 strokes, in pixels across.
   2. For each display width `D_pt` the drawing is shown at: on-screen stroke `w_pt = s_px × D_pt / W_px`
      (`W_px` = the source image's width in pixels).
   3. IF `1.2 ≤ w_pt ≤ 2` → use the plain file.
      IF `w_pt < 1.2` → make a thick variant: dilate the traced mask by `r_px = (1.5 × W_px / D_pt − s_px) / 2` px on
      each side. Before dilating, pad the canvas on top / left / right by `r_px + 8` px, or tips are clipped flat.
      IF `w_pt > 2` → make a thin variant: erode the mask by `r_px = (s_px − 1.5 × W_px / D_pt) / 2` px, but never
      by more than `(s_min − 2) / 2` px, where `s_min` = the THINNEST of the 5 measured strokes (eroding past it
      deletes every thinner line: labels, leaf veins). IF the cap stops it short of 2 pt → keep the result; a drawing
      shown at 200 pt or wider may show up to 3 pt strokes (log it as T2), never a drawing with missing lines.
   4. Display widths within ± 25 % of each other share one variant.
   5. After dilating, look at the capture: every gap the drawing shows (a window, the space between two lines) stays
      ≥ 2 pt open. IF a gap closes (a 64 pt bag whose window turns into a black blob) → use the item 9 thumbnail
      variant for that size instead.
   CHECK: on every capture the drawn stroke measures `1.2–2 pt` (up to 3 pt at 200 pt+, logged); 0 lines lost; 0
   closed gaps.
   Example: `W_px` 1024, `s_px` 6. Tile at 133 pt → `w_pt` = 0.78 → thick variant, `r_px` = (11.55 − 6) / 2 ≈ 3 px →
   1.5 pt. Detail at 300 pt → `w_pt` = 1.76 → plain file. Bad: one "× 2.5" bold file for every size under 240 pt →
   ≈ 3.7 pt strokes on 133 pt tiles; the detail clogs.
5. Entrance motion for line art: reveal from the anchor point outward (mask growing from the bottom, 0.9 s,
   decelerating), then an idle sway of ≤ 2° around the anchor. Reduce Motion: fully drawn, still.
6. Colour: the picked style's accents only (rule C9 of `get_craft colour-system`). `colour_check.py` must PASS.
7. Body fill and glow (gpt_image_2_6 on a transparent background, and any model that does the same). WHEN line or
   one-colour art is generated with a transparent background → expect a white body fill inside the outline and a soft
   white glow around it, even when the prompt says "no fills". DO:
   1. Remove the glow: every pixel with alpha < 153 (60 %) → alpha 0; every other pixel → alpha 255.
   2. Split the image into layers on the same canvas: **silhouette** = every opaque pixel; **ink** = opaque pixels
      with luminance < 50 %; **accent** = opaque pixels with chroma ≥ 0.12.
   3. Openings. IF the image has no body fill (the inside of the outline is transparent) you fill its holes to make
      the silhouette — but keep every OPENING transparent: an enclosed region the object has no surface across.
      Openings (closed list): a handle loop (basket, bag, mug, kettle), the centre of a ring / donut / bagel / pretzel
      loop, the gap between two bag handles, scissor or key loops. Everything else enclosed is body and gets filled.
      Run the snippet below; it numbers every enclosed region ≥ 1 % of the art's box on `holes.png`; fill the body
      ones, keep the openings: `python - in.png sil.png 3,5` (the numbers of the regions to keep open).
   4. Keep the silhouette as the body-fill layer, tinted with the token `artFill`. Add `artFill` to the theme file as
      an alias: light = `page` (`#FFFFFF`), dark = `surface` (`#1A1A1A`). Never bake the white body into the ink file
      (in dark mode it becomes a white blob) and never delete it (lines then float over whatever is behind).
   CHECK: 0 semi-transparent pixels more than 2 px outside the silhouette edge; in the dark capture the body is
   `#1A1A1A` and ink lines are ≥ 3:1 on it; the centre of every opening shows the page colour, never `artFill` (a
   basket whose handle arch is filled reads as a grey dome on `#000000`).
   ```sh
   ~/.sapientaste/venv/bin/python - in.png sil.png [keep-open numbers, e.g. 3,5] <<'EOF'
   import sys; from PIL import Image, ImageDraw
   a = Image.open(sys.argv[1]).convert("RGBA").getchannel("A").point(lambda v: 255 if v >= 153 else 0)
   W, H = a.size; f = Image.new("L", (W + 2, H + 2), 0); f.paste(a, (1, 1)); ImageDraw.floodfill(f, (0, 0), 128)
   f = f.crop((1, 1, W + 1, H + 1)); px = f.load(); bb = a.getbbox(); area = (bb[2] - bb[0]) * (bb[3] - bb[1])
   keep = {int(k) for k in (sys.argv[3].split(",") if len(sys.argv) > 3 else [])}; holes = []; n = 0
   for y in range(0, H, 4):
       for x in range(0, W, 4):
           if px[x, y] == 0:                            # enclosed and transparent: one hole, flood it with its id
               n += 1; ImageDraw.floodfill(f, (x, y), 10 + n % 100); px = f.load()
               s = sum(1 for yy in range(0, H, 4) for xx in range(0, W, 4) if px[xx, yy] == 10 + n % 100) * 16
               if s >= 0.01 * area: holes.append((n, x, y, s))
   sil = f.point(lambda v: 0 if v == 128 else 255).load()
   out = Image.new("L", (W, H), 0); o = out.load(); dbg = Image.open(sys.argv[1]).convert("RGB"); d = ImageDraw.Draw(dbg)
   ids = {10 + h[0] % 100: h[0] for h in holes}
   for y in range(H):
       for x in range(W):
           v = px[x, y]
           o[x, y] = 0 if v == 128 or (v in ids and ids[v] in keep) else 255
   for h in holes:
       d.text((h[1], h[2]), str(h[0]), fill=(255, 0, 0)); print("hole %d at (%d, %d): %.1f %% of the box" % (h[0], h[1], h[2], 100 * h[3] / area))
   out.save(sys.argv[2]); dbg.save("holes.png")
   EOF
   ```
   ```sh
   ~/.sapientaste/venv/bin/python - in.png out.png <<'EOF'
   import sys; from PIL import Image
   im = Image.open(sys.argv[1]).convert("RGBA"); a = im.getchannel("A").point(lambda v: 255 if v >= 153 else 0)
   im.putalpha(a); im.save(sys.argv[2])
   EOF
   ```
8. Multi-layer template art (SwiftUI). WHEN a drawing has a body fill, ink lines and an accent (item 7) → DO:
   1. Ship each layer as its own template image in the asset catalogue, all on the SAME canvas size:
      `Assets.xcassets/<name>-silhouette.imageset`, `<name>-ink.imageset`, `<name>-accent.imageset`, each holding the
      SVG (or PDF) and a `Contents.json` with
      `"properties": { "template-rendering-intent": "template", "preserves-vector-representation": true }`.
   2. Stack them in one view: `ZStack { layer("<name>-silhouette").foregroundStyle(Theme.artFill);
      layer("<name>-ink").foregroundStyle(Theme.ink); layer("<name>-accent").foregroundStyle(Theme.primary) }`, where
      `layer` = `Image(name).renderingMode(.template).resizable().scaledToFit()`. Light and dark change only the
      tokens; there is 1 file per layer, never a dark copy. (Expo: one `react-native-svg` component per layer with
      `fill` from the theme.)
   3. Make sure the catalogue builds: IF it has no `AppIcon.appiconset` and the target names `AppIcon`
      (`ASSETCATALOG_COMPILER_APPICON_NAME`) → add `Assets.xcassets/AppIcon.appiconset/Contents.json` with
      `{"images":[{"idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}`.
      Without it `actool` fails the build.
   CHECK: the build succeeds; the 3 layers line up (0 px offset at @3x); the dark capture is re-tinted with no second
   asset.
9. Small sizes. WHEN a drawn visual (line, one-colour or multi-layer) is displayed under 48 pt (basket rows, bar
   thumbnails, chips, list rows) → DO ship a thumbnail variant: the silhouette's outer contour (a `1.5 pt` `ink`
   stroke at its display size, filled with `artFill`) + ONE accent mark (the label band, the leaf) + ONE identifying
   interior detail redrawn at `1.5 pt` (closed list: the window with 2–3 strokes of what is inside it · the egg cups ·
   the lid band of a jar · the cap of a bottle · the crust score of a loaf · the wedge's holes). At 28–36 pt (bar
   thumbnails) the detail may go. Never the full drawing scaled down. Product cut-outs (PNG packshots) stay whole under 48 pt, drop their shadow and fill ≥ 80 % of
   their box.
   CHECK: 0 full drawings under 48 pt; each thumbnail has at most 3 parts (contour + 1 accent + 1 detail); in one list,
   cover the names: every 44 pt thumbnail can still be named (an egg box and a honey jar drawn as two rounded blobs,
   or spaghetti as a bare rectangle, FAIL).
   Example: good = a 44 pt basket row with the bag's contour, its window with 3 pasta strokes, and its green leaf.
   Bad = the full fusilli drawing at 30 pt, which reads as a smudge.

## 3c. A catalogue of N products (4 or more products from one catalogue on a grid, shelf or list)
WHEN a screen shows 4 or more products of one shop, menu or collection → DO these steps before spending any credit:
1. Write the catalogue table: product · category · silhouette · visible feature · own colour.
   Silhouette (only these): tall box · short wide box · bag with window · plain bag · net bag · jar · bottle ·
   can / tin · carton · tray with film · pouch · tube · bunch · single loose item · wedge / block · loaf · egg box ·
   cup / tub.
2. Give each product a silhouette so that 0 products in the same category share one. Across the whole catalogue a
   silhouette repeats at most 3 times, only in different categories, and each repeat differs in visible feature AND
   own colour. IF a category has more products than free silhouettes → change the visible feature of the repeat and
   it must pass the outline test in step 5.
   CHECK (before generating): per category, 0 duplicate silhouettes in the table. A grocery test build failed this:
   apples and lemons were both "net bag"; fusilli and orzo were both "bag with window".
3. ONE prompt skeleton for all, with a fixed anchor: "one <product>, <silhouette>, <visible feature>, packshot, front
   view, centred, standing on its base at the bottom centre, filling 80 % of the height, plain white #FFFFFF
   background, soft even studio light from the top left, no shadow, no text, no logos, no real brands, the label is a
   plain band in <primary hex> with <one mark>". Change only product, silhouette and visible feature. (Line style: the
   same skeleton with "ink line art" in place of "packshot".)
4. Generate in calls of at most 8 images (Higgsfield's limit, section 3).
5. Cut out each image, then run the outline test on every pair inside a category and on every repeated silhouette:
   ```sh
   ~/.sapientaste/bin/vision_mask in.png mask.png
   ~/.sapientaste/venv/bin/python - in.png mask.png out.png <<'EOF'
   import sys; from PIL import Image
   im = Image.open(sys.argv[1]).convert("RGBA"); m = Image.open(sys.argv[2]).convert("L").resize(im.size)
   m = m.point(lambda v: 255 if v >= 153 else 0); im.putalpha(m); b = m.getbbox()
   im.crop((max(0, b[0]-8), max(0, b[1]-8), min(im.width, b[2]+8), min(im.height, b[3]+8))).save(sys.argv[3])
   EOF
   ~/.sapientaste/venv/bin/python - a.png b.png <<'EOF'
   import sys; from PIL import Image
   def mask(p):
       a = Image.open(p).getchannel("A"); a = a.crop(a.getbbox()); w = max(1, round(a.width * 128 / a.height))
       c = Image.new("L", (512, 128)); c.paste(a.resize((w, 128)), ((512 - w) // 2, 0)); return [v > 127 for v in c.getdata()]
   x, y = mask(sys.argv[1]), mask(sys.argv[2])
   print("IoU %.2f" % (sum(p and q for p, q in zip(x, y)) / max(1, sum(p or q for p, q in zip(x, y)))))
   EOF
   ```
   Then, for every pair with outline IoU ≥ 0.85, compare the INTERIOR lines (ink = opaque pixels darker than 50 %,
   thickened 4 px so 1 px offsets don't count), at the same scale:
   ```sh
   ~/.sapientaste/venv/bin/python - a.png b.png <<'EOF'
   import sys; from PIL import Image, ImageFilter
   def ink(p):
       im = Image.open(p).convert("RGBA"); a = im.getchannel("A").point(lambda v: 255 if v >= 153 else 0)
       L = im.convert("L"); b = a.getbbox()                 # the box of the art itself, not of its glow
       m = Image.eval(L, lambda v: 255 if v < 128 else 0); m.paste(0, mask=a.point(lambda v: 255 - v))
       m = m.filter(ImageFilter.MaxFilter(9)).crop(b); w = max(1, round(m.width * 128 / m.height))
       c = Image.new("L", (512, 128)); c.paste(m.resize((w, 128)), ((512 - w) // 2, 0)); return [v > 127 for v in c.getdata()]
   x, y = ink(sys.argv[1]), ink(sys.argv[2])
   print("ink IoU %.2f" % (sum(p and q for p, q in zip(x, y)) / max(1, sum(p or q for p, q in zip(x, y)))))
   EOF
   ```
   SAME-LOOKING = outline IoU ≥ 0.85 AND ink IoU ≥ 0.35 (the same bag drawn twice with different window contents).
   An outline match with different insides (a jar vs a crisp pouch, ink IoU ≤ 0.34) is NOT a duplicate.
   Measured on a 26-product grocery set: 4 windowed pasta bags 0.97–0.98 / ink 0.43–0.52 and apples vs lemons (net
   bags) 0.86 / 0.37 = same-looking; crackers vs cookies 0.99 / 0.30, honey vs lentils 0.93 / 0.21 = different.
   IF same-looking → regenerate one of the two with another silhouette from step 1's list. IF regeneration is not
   possible (no budget, provided art) → follow §3d. **Never remove a product from the catalogue to pass this test**:
   the shop's range is the founder's, not the art's.
6. Draw the shared parts in code, identical for every product: the tile, and one contact shadow under the base
   (ellipse 70 % of the object's width, 8 pt tall, black at 8 % opacity, blur 8 pt). Every product's base sits at the
   same y in its tile.
CHECK (T1): 0 duplicate silhouettes per category; 0 same-looking pairs (outline ≥ 0.85 AND ink ≥ 0.35) unless §3d
was applied; 0 products dropped for art reasons; every base at the same y (± 1 pt).
Example: good = spaghetti tall packet, fusilli bag with window, orzo short wide box, passata bottle. Bad = 26 products
drawn as one bag shape with a different glyph.

## 3d. Provided art (the person already has the pictures and no budget for more)
WHEN the person supplies finished art (their own drawings or photos, or images generated earlier) and says there is
no budget for new ones → DO:
1. Their art sets the style for the slots it covers, even when §1b's default differs (a grocery shop with paid line
   drawings ships line art). Save it with `save_style.py` and write their words under `Decisions`.
2. Process it with the same recipe as generated art (§3b items 4, 7, 8, 9; §3c test). Every file you make from it
   goes in `work/ASSETS.md` (image → slot → variant → size).
3. Look-alikes that §3c flags and you cannot regenerate: keep every product. Tell the pair apart in code, ONE of
   (closed list, if unsure 1): (1) a code-drawn label band on the pack carrying the product's own short name or
   weight in 11 pt ink; (2) a different visible feature drawn in code at the window / lid (2–3 strokes); (3) never
   show the pair side by side: different rows or rails. Log the pair as T2 in the check report.
4. Missing slots (no provided picture fits the welcome hero, success, …): compose from the provided pieces (§1,
   "one picture per slot job") or build in code. Never reuse one picture in two non-product slots.
CHECK: 0 products dropped; every provided image used or listed as unused with the reason; 0 non-product slots sharing
a file.

## 4. Tools on the person's Mac — ask once, never before the first design
WHEN the first design has been shown AND a dropped image needs cutting out or tracing (§3 item 4) → DO run
`sh "${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts/setup-visuals.sh" --check`. If anything is missing, show the list
with one line each on the exact reason for THIS image ("vision_mask — to lift the plant off its white background"),
ask ONE question ("Install these now?"), and on yes show the commands `setup-visuals.sh --commands` prints (Homebrew,
a Python venv in ~/.sapientaste, npm) for the person to run in Terminal, or run them in this session if they ask. On no, keep the stand-in in the slot and say in one line what the image will need later.
Never ask for these before the first design is shown. Detailed code art (shadows and
highlights) adds `--detail` (§0b), offered only then.

## 5. Check before showing
Generated backgrounds and scenes: crop 100 × 100 pt at the size shown and look. FIX uneven outline weights, faded or
washed fills, banding or speckle (often from quantizing or upscaling a raster). Re-make it as vector (traced with
`trace_art.py`, or a scene drawn in code from flat shapes) rather than shipping a soft raster.
`python "${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts/visual_check.py" <screenshot> x0 y0 x1 y1 --kind hero|mascot|empty|row|3d|photo`
on every visual slot: FIX an empty slot or an icon in a visual slot, faded colour (chroma < 0.25; top apps ≈ 0.45–0.55),
off-centre art, crowded edges, cut-out halos, hard or dark shadows (flat art: no shadow; 3D / products: soft and low).
Never copy a reference's artwork or characters — references set size, place and style level, not the drawing.

## Checks (pass / fail) — all must be yes before a visual is shown
1. T1 · Does every visual slot found in section 1 hold a real visual (0 empty slots, 0 icons standing in for a visual)?
2. T1 · Does `visual_check.py` pass on every slot (chroma ≥ 0.25, centred, ≥ 12 pt of room, no halo)?
3. T1 · Does every visual use only the profile's `art swatches` plus at most 1 content-true colour, and does `colour_check.py` print `RESULT: PASS` on the screen?
4. T1 · Is there exactly 1 visual style per slot group (one outline rule, one shading rule each), saved in the profile as `Visual style` (and `Product style` for a catalogue app)?
5. T1 · Did the person pick the style from ONE board picture (or was the recommended style taken and stated)?
6. T1 · Was the person asked before any call that spends their own credits or key?
7. T2 · Is every generated image traced to vector (`trace_art.py`: mean < 6, edge < 14), or shipped as a template vector when it has one colour?
8. T2 · Does every drawing 48 pt or wider show a stroke of 1.2–2 pt at its display size, with the variant chosen by the §3b item 4 formula?
9. T2 · Does each animated visual have a Reduce Motion version that is fully drawn and still?
10. T1 · Does no visual copy a reference app's artwork, character or logo?
11. T1 · Dark mode, IF any: is every art line ≥ 3:1 against what it sits on (lines drawn on a colour fill keep dark ink `#111111`; only lines on the page flip to white)?
12. T1 · Does the art sit straight on the page, with no card, tint square or shelf behind it (unless that card is a tappable control)?
13. T2 · Does the art enter with fade + scale from 0.94 to 1 and one soft spring (0.5 s, bounce ≤ 0.15), never with a wipe or slide? (One exception: line art may grow from its anchor with the §3b item 5 reveal mask instead — pick ONE of the two per app and write it in the profile.)
14. T2 · Is a label placed over or above art centred on it, with ≥ 16 pt of gap?
15. T1 · Shopping, grocery, food or catalogue app: do its product slots use `product cut-out` (or a style the person picked for them)?
16. T1 · Catalogue of 4+ products: 0 shared silhouettes per category in the table, 0 same-looking pairs (outline IoU ≥ 0.85 AND ink IoU ≥ 0.35) unless §3d was applied, and 0 products dropped for art (§3c)?
17. T1 · Under 48 pt: is every drawn visual a thumbnail variant (contour + 1 accent + 1 identifying detail at 44 pt), never the full drawing, and can each one be named with its label covered?
22. T1 · Does every non-product slot (welcome hero, empty, success, paywall) hold its own picture, with 0 files shared between them (§1)?
23. T1 · Dark capture, IF any: does every opening in the art (a handle loop, a ring's centre) show the page colour, never `artFill` (§3b item 7)?
18. T1 · Generated art with a body fill: is the glow removed (alpha < 60 % → 0) and the body kept as its own `artFill` layer, re-tinted in dark mode?
19. T2 · Multi-layer art: are the silhouette, ink and accent layers separate template images on one canvas, and does the catalogue build (AppIcon set present)?
20. T2 · Did every Higgsfield batch call hold at most 8 images?
24. T1 · Was `find_pictures` called with every screen, and does every slot hold its picture (0 empty, 0 icons, 0 emoji; `picture_check.py` prints none)?
24b. T1 · Was the §0 question asked once, before the first made picture, with ChatGPT, Higgsfield and code in that order, and the person's own answer written in the profile?
25. T1 · Not answered: do the stand-ins have their prompts in `.sapientaste/art-prompts.md`, and did you say in one line that they are stand-ins?
26. T1 · Did every file in `.sapientaste/drops/` go through §3 item 4 (cut out, palette matched, illustrations always traced to SVG (packshots and photos stay PNG), placed in its slot, checks PASS)?
27. T1 · Was 0 install asked for before the first design was shown (§4)?
21. T2 · When a slot had fewer than 3 close references, were the §1c neighbour rows tried, with 0 internet searches without a trigger and the person's yes?
