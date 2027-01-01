---
name: steady
description: Find and fix layout jumps in an app — icons that shift a little and come back while a button, row, card or tab is pressed, icons that slide when a button like Search is tapped, tab or chip labels that nudge their neighbours when selected, numbers that jiggle, badges that push icons, buttons that resize when a spinner shows, screens that jump when images, data or fonts arrive, bars the keyboard shoves around. Taps each control on the running app, measures every element that moved without changing (shift_check.py), names the cause in the code, fixes it, and measures again. Part of /check and /animate verify; helps when someone says "it jumps", "the icons move", "it twitches", "the layout shifts".
---

# Sapientaste · steady

Uses the `sapientaste` MCP tools and the plugin scripts in `$S` (the plugin's `scripts/` folder). The causes and fixes are served as
`get_craft steady-layout`; this skill is the measuring loop.

## The pass rule
After a tap, only the tapped element and what the tap is about may change. Every other element: **0 shifts ≥ 1 pt**
(measured by `shift_check.py`). An intended move is animated, never a jump.
INSIDE the tapped element too: while it is held, **0 icons move ≥ 0.34 pt** (one pixel; measured by `press_check.py`, because
`shift_check.py` skips the tapped element). The most common icon shift is a button that shrinks while pressed.
What ARRIVES must stay too: once a word, icon or picture first stands within 0.3 pt of its place, it is never found
further away again (measured by `rest_check.py`; `shift_check.py` only looks at what stands around the tap and only from
1 pt). The most common cause is a spring with a small bounce (damping 0.8–0.95, `.snappy`) on something that is read.

## Procedure

### Step 1 — List what to tap.
Every control in the top bar, toolbar and tab bar; every search field; every chip / segment / tab; every button that
shows a spinner, a badge, a count or a message. Plus each screen's first load. One line each: `screen · control · point (x, y)`.
Read point coordinates from a screenshot (`sh $S/sim-shot.sh`; pixels ÷ 3 on a @3x phone).

### Step 2 — Measure each one on the running app.
0. First, once per screen: `python3 $S/press_check.py --bundle <id> --args "<opens the screen>"`. It holds every button with a
   real finger, cancels each touch (no action runs) and names every icon that slides, the cause and the fix.
1. `python3 $S/tap_record.py --bundle <id> --x <x> --y <y> --name <screen>-<control>` (add `--args` to open the screen).
2. `python3 $S/shift_check.py --video <screen>-<control>.mp4 --tap <x> <y>`.
   Region the tap is MEANT to change (the field that opens, the list that filters) → `--allow x0 y0 x1 y1` and write why.
2b. `python3 $S/rest_check.py --video <screen>-<control>.mp4 --from <tap s> --to <rest s>` → `RESULT: PASS`. `SHIFT past` →
   damping 1 on what carries the words, icon or picture; `SHIFT snap` → let the spring run out, whole-pixel sizes.
3. First load: record a cold launch (`tap_record.py` on a harmless spot, `--settle 0 --after 4`) and run
   `shift_check.py --video` on it: anything that moves after it first appeared is an arrival shift.
4. IF the scripts cannot run here (no simulator, no numpy) → do not ask for installs before the first design is
   shown; read the code against the cause table instead and write "steady: code-read only, not measured".

### Step 3 — Name the cause.
For each SHIFT line, open the view code and match it to a row of the cause tables in `get_craft steady-layout`
(inserted into a stack · symbols of different width · bold selection · proportional digits · badge in the stack ·
label → spinner · toolbar item removed · keyboard safe area · unanimated height change · late image / data / font).
For each fix, also `get_component <component>` (toolbar, tab bar, search, button, chip) and follow its measured spec.

### Step 4 — Fix in the shared component, not the screen.
Apply the fix from the table in the component or style used everywhere (icon slot frame, chip style, button style),
so every screen gets it. Keep everything else the same (`get_craft fix-protocol`: smallest change first).

### Step 5 — Measure again.
Re-run Step 2 for the failed controls AND for one other screen that uses the same component. All `RESULT: PASS`.

## Report (short)
Done · table: `screen · control · before (dx, dy) → after · cause · fix (file:line)` · anything allowed with
`--allow` and why · Next.

## Checks (all must be yes)
1. T1 · `press_check.py` printed `RESULT: PASS` on every screen (`NOT MEASURED` is not a pass).
1b. T1 · Every control from Step 1 was tapped on the running app and `shift_check.py` printed `RESULT: PASS`
   (or the report says "code-read only, not measured" with the reason).
2. T1 · Every fix sits in a shared component or style, and a second screen using it was re-measured.
3. T2 · Every `--allow` region is named with the reason.
4. T2 · Icon slots have fixed frames; changing numbers are tabular; UI shown on tap uses overlays or reserved space.
