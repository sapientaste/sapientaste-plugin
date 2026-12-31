---
name: screen
description: Fix what is on screen right now — screenshot the app running in the iOS Simulator or an Android emulator, find the code behind it, measure it against the Sapientaste rules and references, fix it and show before → after. Use when someone says fix this, this screen looks off / AI-made, what's wrong with this screen, clean this up, polish what I'm looking at, or points at the running app instead of a file.
---

# Sapientaste · screen ("fix what's on screen")

Uses the `sapientaste` MCP tools and the plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file).
Do the steps in order.

## Procedure

### Step 1 — See it.
1. `sh $S/sim-shot.sh` → it prints the screenshot path and the device. Open the image.
2. IF nothing is running → build and run the app, then repeat. IF you cannot tell which screen the person means →
   ask ONE question: "Which screen should I open?" (list the app's screens as options).
3. IF the app cannot run here (no Xcode, no simulator or emulator) → do NOT ask for installs now. Use the screenshot the
   person gave (or measure from the code alone), fix, and show the result first. Only then offer the missing tool in
   ONE line with its exact reason (`sapientaste:setup` §"After the first design").

### Step 2 — Find the code.
1. Search the project for the visible strings on the capture (titles, button labels). Open the view file(s).
2. Read `.sapientaste/profile.md`. IF it is missing → create it with `sapientaste:profile`.
3. Read `.sapientaste/keep.json`. IF it is missing → write it (`sapientaste:brief` step 1b). The app's theme, colours, font,
   navigation, features and what each control does stay; ask before changing any of them.

### Step 3 — Measure ("before"), with numbers.
From the code and the capture, write:
1. Side margins and the spacing values between blocks.
2. Every type size and weight.
3. Corner radii; are nested corners concentric (outer = inner + padding)?
4. Tap areas under 44 × 44 pt (count).
5. Contrast of every text colour on its background: `sh $S/contrast.sh <text-hex> <background-hex>`.
6. Colours: `python3 $S/colour_check.py <capture> --type <settings|list|form|home|detail|empty|onboarding|paywall|success>`.

### Step 4 — Compare.
1. `get_rules` parts `taste` and `first-try-mistakes`.
2. `find_by_category` with the profile's `app`, `project`, `prefer_style`; read the `writtenSpec` of the 3–4 closest
   references for this screen type.
3. `get_component` for each component on the screen; run its `Checks (pass / fail)` section.
4. Write the findings: one line each (what · measured value · rule id or reference app).

### Step 5 — Fix.
Fix in the project's own tokens and shared components. Never a one-off value. Every interaction you touch →
`sapientaste:animate`. Colours → the app's own colours stay (Keep list); move a failing text colour to the nearest token the app already has.
Then `python3 $S/keep_check.py check --screen <name> --has "<feature>=<where it is>|…" --capture <after.png> --tried "<control>=<before.png>><after.png>"` (one per control you touched or moved, tapped in the running app) → `RESULT: PASS`.

### Step 6 — Show it.
1. Rebuild. Capture again with the same script, in each mode the app has; add the largest text size only when the fix touches
   text sizing or the profile says the accessibility pass is done (keep it passing).
2. Show a table: `what | before | after | rule or reference`.

## Checks before reporting (all must be yes)
1. T1 · Is there a "before" capture and an "after" capture from the same script?
2. T1 · Does every fix have a "before" and an "after" number?
3. T1 · Was every fix made in the tokens or a shared component?
4. T1 · Does text contrast reach ≥ 4.5:1 (body) and ≥ 3:1 (large text, glyphs) in each mode the app has?
5. T1 · Does `colour_check.py` print `RESULT: PASS` on the "after" capture, in each mode the app has?
6. T1 · Is every tap area ≥ 44 × 44 pt?
7. T2 · Are the 3–4 references you compared with named in the report?
8. T1 · Was 0 install or setting asked for before the first "after" result was shown?
