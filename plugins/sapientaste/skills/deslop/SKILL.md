---
name: deslop
description: Improve an EXISTING app screen that looks AI-made, generic, flat or "off", with proof — measure it, find what makes it look AI-made, fix it in the app's own code, measure again and show before → after. Helps when someone says make this screen better, polish, clean up, it looks AI-made / vibe-coded / generic / like every other app, unslop or deslop, or asks to improve the design of a screen that already exists.
---

# Sapientaste · deslop

Uses the `sapientaste` MCP tools and the plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file).
Every claim needs a number measured before and after. Do the steps in order.

## Words
- **profile** = `.sapientaste/profile.md`.
- **mode** = how much may change. Closed list: `polish` (keep the design system and colours; fix craft) · `refresh`
  (same brand colours, better style) · `new theme` (new look; the person picks from 2–3).
- **finding** = one measured problem: what, the measured value, the rule or reference it breaks.
- **baseline** = the platform-default version of the screen: what stock iOS parts alone would give (step 4b).
- **refinement log** = the ordered list of changes, one change per step (step 6).
- **facet** = one quality the app wants people to feel, ranked, scored 1–5, from the profile's `Facets:` block.

## Order of authority (T1, every step)
WHEN two sources disagree → DO follow this order:
1. The person's own words (what they typed, then the references they gave).
2. Sapientaste rules and data (this skill, the MCP rules, the library references).
3. Your own model defaults — only where fewer than 3 close references remain after the neighbour rows AND
   our rules (the strong "search real examples" suggestion only on its triggers: step 2). Write each such choice in the profile's `Decisions` as `<choice> — model fallback`.
Push-back: WHEN the person asks for something that looks AI-made or unlike real top apps (closed list: a purple,
violet or indigo gradient · a cream, beige or warm-white page · 3 or more unrelated colours · glass or glow on every
card · emoji as icons · a radial glow behind a number · text on a busy photo with no scrim) → DO say it ONCE, in ≤ 2
lines, kindly, with the reason and what real apps do instead; default option: our way. IF they agree → our way. IF they
keep their choice → apply it exactly (their colour, their gradient) and keep every other rule; write `Decisions: <their
choice> — person kept it after push-back`; never raise it again in this project.
CHECK: ≤ 1 push-back per topic per project; every finding and fix names its source; 0 model-fallback lines where ≥ 3
close references existed.
Setup asks: never ask for installs or settings (Xcode, simulators, Bold Text, tools) before the first "after" capture is
shown. IF the app cannot be run here → measure the person's screenshot and the code, fix, and offer the missing tool
in ONE line after the result, with the exact reason (`sapientaste:setup` §"After the first design").

## Procedure

### Step 1 — Get the screen and the profile.
0. Map the flow first (`get_craft` with `name: "states-and-flows"`, §30): write the screens before and after this
   one and what the person came to do; treat a feature request as a symptom (2–3 root-cause fixes in grey, keep the one
   that changes the first week). Then the `also` line on each anchor names the states this screen needs.
0. IF `.sapientaste/brief.md` does not exist → run `sapientaste:brief` first (silent brief, ≤ 3 questions). IF it
   exists → read it and never ask what it already answers.
0b. The Keep list (T1). deslop always works on an app that EXISTS. IF `.sapientaste/keep.json` is missing → write it now
   (`sapientaste:brief` step 1b: theme, page, main colour, meaning colours, font, navigation, every feature of the screen
   and what each control does; only a picture → ask Q-G).
   Nothing on it changes without the person's yes, in every mode.
1. Read the profile. IF it is missing → create it with `sapientaste:profile`.
2. IF the person points at the running app and not at a file → run `sapientaste:screen` step 1 and step 2 to capture
   the screen and find its code.
3. Read the profile's `Facets:` block. IF it is missing → write one now by the rules of `sapientaste:design` step 6a
   (3–5 ranked facets from the closed list there, each with a 1–5 target) and say so in one line.

### Step 2 — Classify and pull references.
1. Write: app category · current style family · screen type · light or dark.
2. `find_by_category` with `app`, `project`, `prefer_style` (from the profile) → 10–15 references, closest first.
3. IF it returns a `thin` block or fewer than 3 close references → call it again for the app's neighbouring
   niches, in the order of the neighbour table in `sapientaste:design` step 3b (grocery → food delivery → shopping
   marketplace → recipes; default: the same `app_category` with no niche words → the same style family). Still thin → our rules and your own reasoning (model fallback). Searching real examples (a STRONG suggestion, never naming any website): WHEN the person asks to change the same thing a 2nd time (count it under `## Changes` in the profile as `<thing> · <n>`; at n = 2 and n = 4), OR asks for something our references do not cover (fewer than 3 close results after the neighbour niches), OR names something our tools return 0 results for → DO call `research_links` and ask ONE question before the change: "I strongly suggest I look at real examples of <thing> first. Search now (recommended) or keep going?" Yes → open its links in order in their own browser with your browser tool (skip a link that does not load). Keep going → our library, our rules and your own reasoning. A plain first build with thin results does not trigger it. Never name a website, source, app or creator to the person; never download their images, put the links in the app or rebuild one design 1:1.

### Step 3 — Choose the mode (ONE question, only if the person has not said).
IF the person only said it "doesn't look good" / "I don't like it" (no mode, no detail) → FIRST ask Q6: "Fix the
details, or try a different look?" (default: fix the details). Fix = `polish` below (keep the composition and every
praised part, fix the measured misses). Different look = offer 2–3 other variants that change the layout or style axis
(same brand, tokens and content) as ONE picture (`direction-board.py`); never one you already showed and they rejected
(note rejected ones in the profile under `Decisions`). CHECK: 0 layout swaps before this answer.
Ask: "Polish only, refresh, or a new theme?" Recommend `polish`. IF no answer → `polish`.
- IF `polish` (the person wants basic changes) → T1: keep the layout, blocks, theme and every creative part (step 4a).
  Input is only a screenshot → first rebuild it as given (launch arg `-original`), capture it, compare it with the
  screenshot, and only then fix. Anchors may inform a finding; they never replace the layout. A multi-select "Fix all"
  still means polish-sized steps. Never a new layout or theme in polish mode.
- IF `refresh` → `get_craft` `brand-direction` first, and read the real brand. The theme (light / dark), page, main colour,
  font, navigation and features stay; hierarchy, spacing, type sizes, surfaces' order and motion get better.
- IF `new theme` → ask Q0 before drawing: "A new theme changes your <dark navy #171A26> and <blue #5E7BF0>. Change the
  colours, or keep them and change only the style?" (default: keep the colours). Record a yes with `keep_check.py allow`.
  A new theme is new colours, never fewer features.
- IF `new theme` → offer 2–3 themes that fit the category as ONE picture (`python3 $S/direction-board.py`).
  At least one theme is a structural outlier (a different layout, navigation, place for the core job's result or
  reveal gesture — `sapientaste:design` step 6's 4 axes, ≥ 2 axes different), and each theme names its signature
  interaction with a `find_motion` clip or pick id.

### Step 4 — Measure the screen now ("before").
Run the app and take a capture (`sh $S/sim-shot.sh`), in each mode the app already has (never add one). Write these numbers:
1. Side margins (pt) and whether they match the app's other screens.
2. Spacing between blocks: list the distinct gap values.
3. Type: list every size and weight used.
4. Contrast of every text colour on its background: `sh $S/contrast.sh <text-hex> <bg-hex>`.
5. Corner radii, and whether nested corners are concentric.
6. Tap areas under 44 × 44 pt (count).
7. Colours: `python3 $S/colour_check.py <capture> --type <type>` (page class, hue families, never-list colours, coloured area).
8. Facets: score each facet of the profile 1–5 on the capture (1 and 5 are defined in the `Facets:` block).

### Step 4a — Name the creative parts (every mode, before any fix).
WHEN reading the screen (and every reference, trace or drop, video included) → DO list each creative part, one line:
`creative: <part> · <what it does> · replaces: <the stock default>`. Parts (closed list): layout · section labels /
dividers · type treatment · colour use · shapes and radii · imagery · motion · interaction · theme / design language ·
copy tone. None → `creative: none, default pattern`. Something our data does not cover → `unknown: <what>` (flag it;
never guess). Every creative line goes on the step 6 keep list.
CHECK: 0 creative parts replaced by a default. EXAMPLE: good = keep the fine-line "— • LESSONS • —" label (darken its
greys only). Bad = swap it for a left "Lessons" title + "3 units" count — every design then looks the same.

### Step 4b — Write the baseline (platform default) before changing anything.
WHEN: every run, before step 5. DO:
1. Write in 3 lines how stock iOS would build this screen with system parts only: `NavigationStack` with the title in
   the bar, `List` / `Form` rows, system controls (`Toggle`, `Picker`, `.borderedProminent` button), system text styles,
   on our pure-neutral page with the app's primary. (Colour still follows `craft/colour-system.md`.)
2. Every change in step 6 must beat this baseline on ONE named axis from this closed list: the job is answered faster ·
   fewer elements · clearer hierarchy · the signature interaction · the app's brand. A change that beats it on no axis
   is dropped. IF unsure whether a change beats it → drop the change.
CHECK: the report shows the 3-line baseline; every refinement-log step names its axis; 0 steps whose reason is
"looks nicer", "more premium" or "more modern".
EXAMPLE: good = "basket total: grey footer text → inside the pinned Checkout button · axis: the job is answered faster".
Bad = "plain list → glass cards with a gradient · more premium" (no axis; the system list was better).

### Step 5 — Compare.
1. `get_rules` parts `taste` and `first-try-mistakes`.
2. `find_screens` for this screen type; read the `writtenSpec` of the 3–4 closest references.
3. Write the findings: one line each (what · measured value · the rule id or the reference app it breaks).
4. IF the person asked for `--audit` or "just tell me what's wrong" → show the findings and stop here. Change no code.

### Step 5b — Ask what to fix (vague request: one optional question).
WHEN the person gave no specifics ("this looks AI-generated", "fix it", "make it better", "deslop this") → DO, after the
findings are written and before any code changes:
1. Pick the 3–6 findings with the biggest effect (T1 first, then the ones a person sees in 1 second: clutter, repeats,
   the stock home top, colour, contrast, balance).
2. Ask ONE multi-select question (the client's question tool if it has one), each option written as a suggestion in
   plain words with the measured value: "<what is wrong> → this could be <the fix>". Example options:
   "Stops shown 3 times → show them once, on the progress bar" · "Grey label + big number top-left → this could be a
   journey strip or a date strip" · "Black label on the blue button in dark mode → white label, darker blue".
   First option = "Fix all of these (recommended)".
3. The question is OPTIONAL: IF there is no answer, or the person says "just fix it" → fix every listed finding plus
   every T1 miss, and say so in one line. IF they pick some → fix those plus every T1 miss.
CHECK: a vague request got exactly 1 question with 3–6 measured suggestions and a "fix all" default; 0 questions when
the person already said what to fix.

### Step 6 — Fix.
00. Motion part of the problem ("too much animation", slow, floaty, every row fades in)? → run `sapientaste:calm` on
    the screen first (only subtracts). Things jump when tapped or when content loads? → `sapientaste:steady`.
0. STRICT FIX PROTOCOL (T1, `get_craft fix-protocol` Part A): start from the current screen's
   code, never rebuild it from a rule; write `Fix:` (target + keep list: block order, hero axis, hero type, colours, bold
   idea, everything the person praised) before editing; make the smallest change in this order — delete words → merge words →
   add space → restyle one element → move one → restructure only if asked; after each change the composition
   fingerprint is the same; if the screen turned into "big left title + grey meta + plain list" and was not before,
   the fix is wrong. Show before / after framed (`frame_shot.py`).
1. Fix in the app's own tokens and shared components. Never a one-off value on one screen.
2. Colours: the app's own colours stay (Keep list), in every mode. Fix only what breaks reading: a text colour under
   4.5:1 moves to the app's nearest own token. A cream page, a never-list colour or a third hue family that IS their brand
   is a finding you REPORT as one question ("Your page is cream #FBF3E4; top apps use white. Keep it, or change it?",
   default keep), never a silent fix. Only stray one-off colours that are not on the Keep list are removed.
3. Every interaction you touch → `sapientaste:animate`. Every empty picture slot, or icon standing in a picture slot →
   `find_pictures` for this screen + `python3 $S/picture_check.py <app folder>`, then the picture through `sapientaste:assets` (asked once: 1 ChatGPT, 2 Higgsfield, 3 code — assets §0). In their app this is one line in the question of step 3, never a silent change.
   Copy you rewrite: length and tone from the closest references' `copy_pattern` (`study_screens`), in your own words.
3b. A login, paywall, permission, AI or posting screen that lacks something Apple asks for (`python3 $S/store_check.py --rules
   <login|paywall|permission|ai|feed>`) → ONE line at the end: "Apple may reject this: <what> (<rule>). Want me to add it?" Never add or
   remove a feature in their app without the yes.
4. One change per step, in order, and log each step as `N · before → after · why (axis from step 4b)`. Capture after
   every step and look again before the next one. A later step may undo an earlier one: write "undoes step N" and the
   reason. Never batch several findings into one rewrite.
5. Subtract pass (after the findings are fixed): first make it consistent, then try removing it. For every element a
   step added, restyled or made consistent (dividers, borders, containers, labels, icons, badges): hide it, capture,
   compare. Keep the removal when the screen's job is still answered and every T1 row of `sapientaste:check` still
   passes. Log each kept removal as its own step. IF unsure → keep the element.
CHECK: the log has ≥ 1 step per fixed finding, each with before → after · why; the subtract pass tried every element the
log touched (write "tried: N, removed: M").
EXAMPLE: good = "3 · two tiles with a 1 pt border, one without → border on all three · one card style" then
"7 · border on all three → none · undoes step 3: the `#F5F5F5` fill already separates the tiles on the white page".
Bad = "restyled the whole screen" (one step, no before → after, nothing tried for removal).

### Step 7 — Measure again and prove it.
1. Repeat step 4 on the new capture.
2. Show a table: `what | before | after | rule or reference`.
3. Show the refinement log from step 6 (numbered, in order, with the subtract-pass steps).
4. Show a facet table: `facet (rank) | before | after | target`. IF the top-ranked facet is still below its target →
   say so in one line and name the next step that would raise it.
5. Run `sapientaste:check`.
6. End with one line: `Engine used:` the rules and references you read.

## Checks before reporting (all must be yes)
1. T1 · Does every finding have a measured "before" value and a rule id or reference app?
2. T1 · Does the table have a "before" and an "after" number for every fix?
3. T1 · Was every fix made in the tokens or a shared component (0 one-off values)?
4. T1 · Did `sapientaste:check` pass every T1 row?
5. T1 · In `polish` mode: is the app's brand colour unchanged, and are the layout, blocks and theme the original's?
5a. T1 · In every mode: does `keep_check.py check --screen <name> --has "…" --capture <after.png> --tried "<control>=<before.png>><after.png>"`
   (one per control, tapped in the running app) print `RESULT: PASS`?
5b. T1 · Is every `creative:` line from step 4a still true on the "after" capture (0 swapped for a default)?
6. T2 · Were 3–4 references read in full, and are they named in the report?
7. T1 · For a vague request ("looks AI-generated, fix it"): was exactly 1 optional question asked, with 3–6 measured suggestions and "Fix all" first — and 0 questions when the person named the fixes?
8. T1 · Does the report show the 3-line baseline (step 4b), and does every change name the axis on which it beats it?
9. T1 · Is there an ordered refinement log (one change per step, before → after · why) with a subtract pass at the end?
10. T2 · Does the facet table score every profile facet before and after, and is the top facet at or above its target
    (or the gap named)?
11. T1 · Did the job start from `.sapientaste/brief.md` (made by `sapientaste:brief` if missing)?
12. T1 · Order of authority followed, push-back said at most once per topic, and the person's final choice applied?
13. T1 · Was 0 install or setting asked for before the first "after" capture was shown?
