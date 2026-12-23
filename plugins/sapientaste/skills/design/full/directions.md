# Brand, colour summary, ideas, the person's own reference, directions for a whole app, facets

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

### Step 4 — Brand.
`python3 $S/keep_check.py show`. It prints nothing to keep, or the app's own brand and features.
- No Keep list yet → go back to the brief's step 1b and write it. Never draw before this.
- The app EXISTS → its brand is the Keep list. Q-0 (brief step 10) is answered or defaulted to "keep everything". Skip the
  colour picking of step 5: the theme file stays.
- `get_craft` `brand-direction` for a logo, a site or brand files.
ELSE (a new app with no brand) the directions of step 6 are the brand; after the pick, write `docs/design/BRAND.md` (10 lines: name, feel,
colours with sources, type, signature idea).

### Step 5 — Colour (T1).
An existing app: its own colours (`palette.py` prints them as they are); add no theme it does not have. The rules below
are for a NEW app. Run `sapientaste:color` now. It chooses the scheme, builds every colour with `palette.py` and writes the
`Colour scheme:` line into the profile. The five rules it enforces:
1. Page and cards are pure neutrals: `#FFFFFF` + `#F5F5F5` in light, `#000000` + `#1A1A1A` in dark. Never cream, beige or warm white.
   Slight tints only in the 4 cases of colour-system C1 "Tinted greys" (art, primary lean, dark surfaces, asked).
2. Never purple, violet, indigo, pink, skin / beige / sand / peach or terracotta, unless the person asked or it is their brand.
3. ONE primary colour. At most ONE secondary.
4. The secondary is the primary's complement (the script picks it).
5. Illustrations use the same colours plus at most one content-true colour.
If unsure about the scheme: neutral + one primary.

### Step 6 — Direction.
- **Ideas (T1).** WHEN the person asks for ideas, options, concepts or suggestions, with or without a reference → DO, in
  the SAME reply, before any text about them:
  1. Write 2–4 ideas (default 3). Each changes ONE visible thing and keeps the rest of the content and its order.
  2. Draw every idea as its own phone frame in ONE picture: `python3 $S/direction-board.py board.json board.png`. Use
     the `blocks`; IF the layout does not fit them (a full-bleed picture, a floating card, an object, a badge) → draw the
     frame yourself as SVG in a 402 × 874 box and pass it as `art`. Rough is fine; a reader must see the layout, the
     real colours, the screen's real words and the idea's one visual change without reading your text.
  3. Open the PNG yourself: text inside its frame, nothing overlapping, the ideas tell apart in 2 s. Fix, draw again.
  4. Show the IMAGE in the reply with the client's image or file tool. A folded widget, a link or a path is not showing.
  5. Under it: one line per idea, your pick and why in one line, then ask "Which one should I build?" and stop.
  CHECK: 1 image in the reply; frames = ideas; 0 ideas described in text only; 0 frames made only of grey boxes; 0 code.
  Example: good = three framed sketches of the same sign-up screen (daylight map, night map, membership pass), then 3
  lines. Bad = a table of three ideas; bad = three grey wireframes in a panel the person has to open.
- **An existing app (T1).** Every direction and idea is drawn with the Keep list: the same theme, page, main colour, font,
  navigation and ALL features of the screen, with their real names and numbers. Directions differ in hierarchy, grouping,
  spacing, type and motion inside the screen. The structural outlier (item 2 below) may change the layout and the reveal; it
  changes the navigation only as an idea the person can say yes to, labelled "changes your navigation" on the board.
  Tag every kept feature on the thing that draws it (`data-keep="price scale"` in `art`, `"keep"` on a block, the tab bar =
  `navigation`); an idea that moves or drops one lists it in that direction's `"asks"`. `direction-board.py` refuses a board in
  other colours or with a feature missing. Then open the PNG and point at every feature in every frame before you say "nothing
  removed". A picture made any other way is held to the same rule.
  Charts and scales: a price tag, marker or crosshair sits at its value on the scale, and the last candle closes at the
  last-price tag. A tag at the wrong height is a wrong number.
- IF the person gave a reference screen (image, link or named app) → it sets the structure (never the colours of an
  existing app). DO:
  1. Measure it and write its 4 axes (table below) and its animation style in 3 lines ("what I take").
  2. Make 2–3 directions that ALL keep the reference's 4 axes, its section order and its animation style. They differ
     only in theme, colour (step 5), art and copy. No structural outlier (item 2 below is skipped).
  3. Never 1:1: change ≥ 2 things inside the same structure (proportions, the scene's subject, the shape of the
     track, the reward object) and never reuse the reference's signature art or motif.
     Never reuse its names, labels or copy (people, places, button words). IF the work will be posted or shipped →
     the concept changes too (a different subject and goal in a similar category and feel), not only the theme.
  4. Apply every change the person asks for on top of it (for example "swipe sideways through milestones, badges
     below") and redraw the board with it before asking.
  CHECK (T1): every direction row in the structure table equals the reference's row (or the person's stated change);
  0 directions with a different layout. Bad (2026-11-29): a step-race reference got a third "Level Map" direction with
  a different layout — the person wanted the reference's layout in a new theme.
- ELSE make 2–3 directions. Each has: a name · the feel in ≤ 5 words · page + ink + the primary (and secondary, if
  any) with hex values and the app each comes from · the type · its structure (the 4 axes below) · its signature
  interaction (step 6b, item 1), named with the `find_motion` clip or motion pick id it is built from.
  1. Fill the structure table, one row per direction. Each cell takes ONE value from its closed list:

     | Axis | Allowed values (only these) |
     |---|---|
     | a · key-screen layout | grid · list · sideways shelf · card stack · single focus item · map · timeline · canvas |
     | b · navigation | tab bar · one screen + sheets · push pages · reveal behind the screen · sideways pager |
     | c · where the core job's result lives | bottom sheet · bar that expands · reveal behind the grid · inline on the item · own tab · own pushed screen |
     | d · reveal gesture | tap · drag up · swipe sideways · long-press · pull down · scroll |

  2. Make at least ONE direction (default: the last one) the **structural outlier**: a different way to reach the core
     job. It differs from EACH other direction on at least 2 of the 4 axes. The other directions may share a
     structure. IF unsure which axes to change → change c and d (where the result lives and how it is revealed).
  2b. Range before depth. Before filling the table, write one line answering: "Could the core job happen
     automatically, with no screen at all (the app does it; a screen only confirms)?" Then draw the outlier from ONE
     range generator in this closed list and name it on the board: (1) automatic / no screen · (2) drop or add one
     constraint · (3) borrow a mechanism from another domain (a game, a physical object) · (4) invert the job (remove
     instead of find, confirm instead of enter) · (5) push one quality from the brief to its maximum. IF unsure → (1)
     when the answer to the line above is yes, else (4).
     Variant test (T1): two directions whose core job uses the same control type in a different style (three basket
     bars in three colours, three keypads in three shapes) are ONE structure, even if their table rows differ.
  3. Signature interaction per direction: `find_motion` with the core job in plain words (for example "add to basket",
     "cart bar expands into cart"), the same `app`, `project`, `prefer_style` as `find_by_category`; then `get_craft
     motion-picks`. Name the clip or pick id. IF 0 close clips → write "no measured clip" and plan step 11 for it.
  4. Write them as a small JSON (format at the top of the script) and draw them:
     `python3 $S/direction-board.py board.json board.png`
     The board prints only `name` and `feel` as text, so write `feel` as "<feel, ≤ 5 words> · <signature interaction,
     ≤ 6 words>", and draw each direction's structure with its own `blocks` (the outlier's blocks show its different
     layout, not the same blocks in other colours).
  5. Show the PNG and the structure table. Ask which one. Recommend the first.
  CHECK (T1): the structure table has 2–3 rows; at least one row differs from every other row on ≥ 2 axes; every direction names
  a signature interaction with a clip id, a pick id or "no measured clip". Directions that differ only in colour,
  density, type or radii FAIL. The outlier names its range generator, the "automatic?" line is written, and it passes
  the variant test.
  Example (grocery, core job "fill the basket and reach free delivery"):
  - Good: A · Shelf = grid · tab bar · bottom sheet · tap. B · Counter = list · tab bar · bottom sheet · tap.
    C · Pantry (outlier) = grid · reveal behind the screen · reveal behind the grid · drag up — the black basket bar
    drags up, the grid shrinks into a card and the dark basket shows behind it.
  - Bad: Shelf, Counter and Market are all grid · tab bar · bottom sheet · tap, in three colours.

### Step 6a — Facets (at the direction pick).
WHEN the person picks a direction (or the default is taken) → DO, in the same turn:
1. Choose 3–5 facets for THIS app from the brief and the picked direction. Closed list (only these): calm · trustworthy
   · focused · precise · warm · clear · friendly · playful · expressive · energetic · inventive · premium. Constants
   (usable, accessible, consistent, fast) are never facets: they are T1 checks.
2. Rank them (1 = matters most). Give each a one-line meaning for this app, both ends of a 1–5 scale in words, and a
   target score. IF unsure → Feel dial 1–2: calm, clear, trustworthy · Feel 3: clear, warm, focused · Feel 4–5:
   playful, expressive, inventive; target 4 for rank 1 and 3 for the rest.
3. Write the block into the profile:
   ```
   Facets: (ranked · 1–5 · target)
   1. calm — nothing on Home asks for action before the person does (1 = alerts and badges everywhere, 5 = quiet until asked) · target 4
   2. clear — the next step is readable in 1 s (1 = hunt for it, 5 = one obvious action) · target 4
   3. warm — copy and art speak like a person (1 = form codes, 5 = a friend explaining) · target 3
   ```
4. Use them: score them in `sapientaste:check` and the deslop facet table; when two good options disagree, the
   higher-ranked facet decides.
CHECK: the profile has a `Facets:` block with 3–5 ranked items from the closed list, each with both ends and a target.
