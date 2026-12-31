---
name: color
description: Choose and place every colour of an app so it looks calm and designed — pure neutral pages, ONE primary colour, at most one secondary that is the primary's complement — built by a script so the result is the same on every model, and checked on screenshots. Never the AI look (cream or beige pages, purple, pink, terracotta, five unrelated colours). Helps with any colour, palette, theme, accent, button colour, dark mode, illustration colour, gradient or "make it less flat" decision, and when colours look mismatched or AI-made.
---

# Sapientaste · color

Uses the `sapientaste` MCP tools and two plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file).
Full rules and measured tables: `get_craft colour-system` (read it once per project, before step 2).

## Words (one meaning each)
- **page** = screen background. **surface** = card / sheet / input fill. **ink, ink2, ink3** = main, secondary, hint text.
- **neutral** = white, black or a grey with R = G = B.
- **primary** = the ONE colour for action and selection (main button, selected tab, toggle, link, progress). It is one hue,
  or neutral (black in light mode, white in dark mode).
- **secondary** = the ONE second hue. Tags, highlights, hero blocks, charts and art only. Never the main button, never text.
- **never-list** = purple / violet, indigo, pink, cream / ivory / beige / sand / peach / skin tones, terracotta / rust / clay.

## An app that already exists (T1, before the 5 rules)
IF `.sapientaste/keep.json` says `existing` → its page, surfaces, main colour, meaning colours and theme (light / dark) stay
exactly as they are. `palette.py` prints them unchanged and refuses another main colour; `colour_check.py` accepts them and
fails a different page. The 5 rules below are for a NEW app and for a colour you ADD.
WANT to change one? ASK FIRST, with both values: "Your main colour is blue #5E7BF0. Keep it (recommended), or change it to
#165BE1?" No answer = keep. A yes → `python3 $S/keep_check.py allow colour.primary --to "#165BE1" --words "<their words>"`.
IF there is no keep.json → write it first (`sapientaste:brief` step 1b). Never choose a colour before that.
CHECK: 0 changed theme colours without an `allowed` line in keep.json.

## The 5 rules that must pass (T1)
1. Page and surfaces are pure neutrals: light `#FFFFFF` + `#F5F5F5`; dark `#000000` + `#1A1A1A`. Never cream / beige.
   A slight tint is allowed only in 4 cases (`get_craft colour-system` C1 "Tinted greys"): inside art and photos; a
   light lean toward a non-warm primary (chroma ≤ 0.005, hue ± 40°); dark surfaces (chroma ≤ 0.009); the person asks.
2. No never-list colour in the interface (page, cards, buttons, chips, text), unless the person asked for it or it is their existing brand.
3. One primary. At most one secondary. Count the hue families of all fills: 0, 1 or 2.
4. The secondary is the primary's complement (the opposite hue). `palette.py` picks it.
5. Pictures of real things use their true colours, as many as the subject has, each with a light and a dark step: also
   the ones the interface may not use. They stay inside the picture. Abstract art, patterns, icons and mascots use the
   primary, the secondary, their shades, white, grey and ink. Check the screen with `--art-box left,top,right,bottom` (points).
   The primary: try the hero's SUBJECT first: the thing the app is about, not a wall, tile, cloth or prop you added around it. Never invent scenery to earn a colour.
   No colour in the subject passes → the category row.

## Priority (when two sources disagree)
WHEN two sources give a different colour scheme, colour value or main-button shape → DO take the higher row:
1. The person's own words, brand or existing app.
2. The person's references (measured).
3. This skill and `get_craft colour-system` (the scheme from step 3, the values from `palette.py`, and the main
   button's shape from `get_component button`'s default spec).
4. The style family (`get_family`): its colour scheme and its button shape and radius.
The family still sets spacing, density, type, card radii and component layout; it never sets colour or the main
button's shape when it disagrees with row 3.
Resolve it in 2 steps: (a) build with the row-3 values; (b) write one line under `Decisions` in the profile:
`<date> family <name> says scheme <X> + <button shape>; colour skill wins → scheme <Y> + <button shape>`.
CHECK: 0 colour or main-button values taken from the family where row 3 disagrees; the `Decisions` line exists.
Example: marketplace-dense says scheme C with radius-12 buttons; this skill says scheme A with 52 pt pills → build
scheme A + pills and write the line.

## Procedure (do every step, in order)
0. `python3 $S/keep_check.py show`. An existing app → skip steps 2–5: its colours are the scheme and its theme file stays. Go to step 6.
1. Read `.sapientaste/profile.md`. IF it has a `Colour scheme:` line → use those colours and go to step 7.
2. Find the source of the primary. Take the FIRST that exists:
   - a. The person named a colour, a brand or an app → use exactly that. Add `--brand` in step 4.
   - b. The person gave references (images, links) → measure them. Primary = the colour of their main button or
     selected state.
   - c. Nothing given → `get_craft colour-system`, section 6, the row for this app's category. Offer the person the
     row's 3 directions in ONE question (each direction: scheme, hex values, source app). Recommend the first.
     IF they do not answer → use the first.
     Food apps (grocery, food delivery, restaurant, recipes, meal planning): the FIRST direction offered is a
     food-true primary in scheme B or C — the grocery / food row of `colour-system` section 6 if it names one, else
     orange `#FE4806` (measured: a food delivery app's buttons) or yellow `#FEDC00` (measured: a furniture shop's price tag). Neutral-only
     (scheme A) may be offered only as a later direction.
3. Choose the scheme (closed list). If unsure: B. Default look: white page, minimal screens, ONE
   calm natural primary (blue, green, teal, orange or yellow at a real-world strength, never neon) on the main action
   and selection only. Fewer colours, not none. Conflict winner (2026-12-07): the person's pick from step 2c
   wins; with no answer, this step's mood rule (friendly / playful → C, tools / calm → B) wins over the category row's
   first direction.
   - A · neutral only — ONLY when the person asks for black and white / monochrome, or their existing brand is
     monochrome. Never the silent default, also not for minimal, premium, finance or productivity apps.
     A fully monochrome result (0 % coloured area on every screen, art included) needs a written reason: add
     `monochrome on purpose: <the reason, in the person's words or from their references>` to the `Colour scheme:`
     line and pass `--mono-ok` to `colour_check.py`. Without both, `colour_check.py` FAILS a screen whose coloured
     area is under its floor (it prints the floor). Never monochrome by default for food apps (step 2c).
   - B · neutral + one primary — tools; calm or pro mood.
   - C · primary + secondary — friendly, playful or illustrated apps; onboarding and rewards need a second colour.
4. Build the colours with the script (never by hand):
   - Scheme A: `python3 $S/palette.py --primary none`
   - Scheme B: `python3 $S/palette.py --primary "#HEX" --pair none`
   - Scheme C: `python3 $S/palette.py --primary "#HEX"` (a pair copied from a reference: add `--secondary "#HEX"`)
   - IF it prints `RESULT: FAIL` → change the colour it names and run it again. Do not continue on a FAIL.
5. Copy the printed tokens into ONE theme file with the same names: the column of the app's one mode (both columns only when the
   profile says `Appearance: light + dark`; adding the other later = paste its column): `page, surface, surface2,
   hairline, ink, ink2, ink3, primary, onPrimary, primaryTint, primaryShade, secondary, onSecondary, secondaryShade,
   success, warning, error`. No other colour value may appear anywhere else in the code.
6. Write into `.sapientaste/profile.md`:
   `Colour scheme: A|B|C · primary #HEX (source: …) · secondary #HEX (source: complement | measured pair | <reference>)`
   and the `art swatches` line the script printed.
7. Place the colours with this table. A job not listed for a colour is not allowed for it.

   | Job | Colour |
   |---|---|
   | Main button (one per screen) | `primary` + `onPrimary` label |
   | Second button | `surface` fill + `ink` label, or `primaryShade` text with no fill |
   | Selected tab / toggle / checkbox | `primary` (scheme A: `ink`) — one selected look in the whole app |
   | Selected chip | filled `ink` + `page` label, no tick (taste #9), in every scheme |
   | Link, progress, slider | `primaryShade` for text, `primary` for bars |
   | Tag, badge, highlight, hero block, chart fill | `secondary` + `#111111` label, or `primaryTint` + `primaryShade` label |
   | Titles, body text, row icons | `ink`, `ink2`, `ink3` — never `primary`, never `secondary` |
   | Card, sheet, input | `surface` |
   | Success / warning / error | status tokens as dots ≤ 10 pt, icons ≤ 20 pt or text — never a card or page fill |
   | Illustration | the art swatches only |

8. Colour budget per screen (coloured area, photos excluded): settings / forms ≤ 6 %; lists ≤ 8 % (room for a pinned mini-cart bar); home / detail / empty
   ≤ 20 %; onboarding / paywall / success ≤ 45 %. A full coloured page only for splash or a reward moment.
9. After building each screen, on a screenshot in each mode the app HAS (never build dark mode just for this check):
   `python3 $S/colour_check.py <screenshot.png> --type <settings|list|form|home|detail|empty|onboarding|paywall|success> --primary "#HEX" --secondary "#HEX" [--content "#HEX"]`
   IF the art uses a content-true colour (leaf green, skin in a portrait) → write it in the profile and pass it as
   `--content "#HEX"`, so flat art in that colour is counted as art, not as a UI fill.
   Add `--mono-ok` only when the profile's `Colour scheme:` line says `monochrome on purpose: …` (step 3).
   Fix every `FAIL`. A `WARN` needs one line of reason in the profile.
10. Gradients: none by default. IF a gradient is needed (`sapientaste:design` asked for one) → it uses only the primary
    and its tint or shade; run `check_gradient_copy` before shipping.

## Examples
- Good: page `#FFFFFF`, cards `#F5F5F5`, text `#111111`, main button blue `#016DF4`, tags and pots amber `#FEB502`
  (180° from the blue), leaves green inside the plant art only. `colour_check.py` → PASS.
- Bad: page `#FBF8F3` (cream), cards `#F3EFE7`, blue button, sage-green art, sand pots, amber dots → 5 unrelated
  families and two never-list colours. `colour_check.py` → FAIL on checks 1, 2 and 3.

## Checks before reporting (all must be yes)
1. `palette.py` printed `RESULT: PASS` for the colours in the theme file.
2. `colour_check.py` printed `RESULT: PASS` on every screen, in each mode the app has.
3. The profile has the `Colour scheme:` line with a source for each colour.
4. There is exactly one main button per screen and it uses `primary` (or neutral in scheme A).
5. `secondary` appears only in tags, highlights, hero blocks, charts and art.
6. No colour value exists outside the one theme file.
7. T1 · Where the style family and this skill disagreed on scheme or main-button shape, this skill's value was built
   and a `Decisions` line records it.
8. T1 · A screen set with 0 % coloured area has `monochrome on purpose: <reason>` in the profile and was checked with
   `--mono-ok`; a food app was offered a food-true primary as its first direction.
