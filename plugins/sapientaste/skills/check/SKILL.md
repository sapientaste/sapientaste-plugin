---
name: check
description: Review an app screen before showing it or calling it done — taste rules, the first-try checks, colour system, contrast in light and dark, spacing, type scale, tap sizes, large text, states — with numbers, then fix what fails. Helps before presenting, reporting or screenshotting a screen built or changed with Sapientaste, and when someone asks does this look right, review, critique or check this screen. Covers paywall, checkout, onboarding, setup, quota, credits, limit, offline, failed payment, restore, empty list, loading, progress, quantity, tip and top-up screens too (get_craft states-and-flows, UX only, never layout).
---

# Sapientaste · check

Uses the `sapientaste` MCP tools and the plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file).
Nothing is "fine" without a number. A check you could not run is reported as "not run", never as passed.

## Words
- **T1** = must pass before the screen is shown. **T2** = should pass; a miss is reported with its reason.
- **light and dark** (in any row below) = the modes this app HAS, from the profile's `Appearance` line. A light-only app is captured and
  checked in light only: its dark rows are "n/a". Never build a second mode to fill a row; it needs the person's words (check 14).
- **capture** = a screenshot of the running app. While building you need, per screen: one for each mode the app has, and one with Bold Text on.
  The largest text size is captured ONCE, at the end of the whole job, in the accessibility pass (step 5).

## Gate (every model, every screen, T1 — do this even if you skim the rest)
1. Before showing ANY screen: call the MCP tool `check_screen` with every visible string in reading order (`texts`),
   the tappable labels (`buttons`), the hex colours (`colours`), the `anchor` you studied and built from, the `sketch`
   you showed first, the `palette_primary` you ran palette.py with, and `gaps` in pt (`headline_to_subtitle`,
   `subtitle_to_next`). Missing anchor / sketch / palette = FAIL.
2. FAIL → fix in the current code (delete words first), call it again. Never show a screen until it says PASS.
3. iOS app: capture the running screen in the Simulator, then run `python3 $S/capture_check.py <capture.png> --type <screen|success|empty|onboarding>`
   (ghost shapes left at low opacity, dead space over 140 pt / 240 pt on success, clipped edges, a tab bar's line touching or
   squeezing an icon or the round middle button). Run it on EVERY tab, in each mode the app has. FAIL → fix, capture again.
4. The method, every time: sketch the direction first (one picture) → build → run in the Simulator with real taps and
   drags (XcodeBuildMCP in Codex, the simulator tool in Claude) → check_screen + capture_check → only then show.
5. Every drag / swipe / flick: build it from `get_craft gestures` section "Drag to commit" (finger 1:1, release spring
   seeded with the finger's speed, commit on 0.5 of travel or a > 450 pt/s flick, grab mid-glide with no jump), then run
   its 3-touch feel test in the Simulator: half-drag release glides back (≤ 12 pt per frame), short flick commits, re-grab
   doesn't jump. Never position a draggable from @GestureState.

## Procedure

### Step 1 — Load the rules (once per session).
1. `get_rules` part `core` (≈ 28 KB; already read in design? then skip it). For a row you need to judge, fetch only that
   check's full text: `get_rules` part `first-try-mistakes` with `ids` (e.g. `["L4","T1"]`). Never load the whole taste or
   first-try file here.
2. `get_craft` `review`.
3. Read `.sapientaste/profile.md`: take the primary and secondary hex values from its `Colour scheme:` line.

### Step 2 — Capture the screen.
1. Build and run the app. `sh $S/sim-shot.sh` prints the screenshot path. Take each mode the app has (most apps: one). (Largest Dynamic Type
   size: only in step 5, the accessibility pass at the end.)
2. These are captured with Bold Text OFF (`sh $S/sim-bold.sh off`), and size and weight are judged there. Home and key screens:
   `python3 $S/calm_check.py <capture> --picture <top>,<bottom>` must print PASS. Then `sh $S/sim-bold.sh on`, capture once, then `sh $S/sim-bold.sh off`. (Many people run with it on; text
   renders about 30 % heavier.)
3. IF an image script says numpy or Pillow is missing → before the first design is shown, do NOT ask: skip that one
   script, mark its rows "not measured (needs setup)", and run the rest. After the first design is shown, offer it in
   ONE line with the reason (`sapientaste:setup` §"After the first design"); on yes give them the commands
   `sh $S/setup-visuals.sh --commands` prints. The scripts switch to `~/.sapientaste/venv` by themselves afterwards.
4. IF the app cannot run here (no Xcode, no simulator) → do NOT ask for installs before the first design is shown:
   check from the code and token values (`sh $S/contrast.sh` on every text / background pair), mark capture-only rows
   "not measured (needs a simulator)", and offer the simulator after the design is shown.

### Step 3 — Run every check in this table.

| # | Tier | Check | How to measure | Pass when |
|---|---|---|---|---|
| 0 | T1 | Brand, features and what they do kept (an app that already exists) | `python3 $S/keep_check.py check --screen <name> --has "<Keep list name>=<where it is on the capture>|…" --capture <capture> --nav "<tabs>" --font "<font>" --label "<fill>=#TEXT on #FILL"` (one per coloured fill, once in light and once in dark) `--tried "<control>=<before.png>><after.png>"` (one per control on the list: tap it in the running app, one capture before and one after; a moving background: two captures 1 s apart; no simulator: `"<control>=code <file>:<line>"`); read the names off the CAPTURE, never from memory; open each after picture | prints `RESULT: PASS`. A FAIL is put back, or asked with the question it prints; never waived. n/a only when keep.json says `new` |
| 0b | T1 | No dead buttons (every app, new ones too) | `python3 $S/keep_check.py dead <project folder>` | prints `RESULT: PASS`. A button with an empty action is wired, or the person is asked what it should do; never shown dead |
| 1 | T1 | Text and icon contrast | `sh $S/contrast.sh <text-hex> <bg-hex>` for every text and glyph colour, in each mode the app has | body ≥ 4.5:1; large text and glyphs ≥ 3:1. iOS `.secondary` (3.4:1) and `.tertiary` (1.7:1) always fail |
| 2 | T1 | Colour system | `python3 $S/colour_check.py <capture> --type <settings\|list\|form\|home\|detail\|empty\|onboarding\|paywall\|success> --primary "#HEX" --secondary "#HEX" [--content "#HEX"]` on the capture of each mode the app has | prints `RESULT: PASS`; add `--content "#HEX"` with the profile's content-true art colour if it has one, and `--mono-ok` only when the profile says `monochrome on purpose: <reason>` (no cream / beige page, no never-list fill, ≤ 2 hue families in the UI and ≤ 3 with art, pair ≥ 40° apart) |
| 3 | T1 | Theme colours | `python3 $S/palette.py --check "<every fill in the theme file, comma separated>"` | prints `RESULT: PASS`. A FAIL is fixed by rebuilding the theme with `palette.py`, never by hand-picking a hex. An existing app's own colours pass and are never rebuilt |
| 4 | T2 | Layout | read the code and the capture | one spacing grid; the same side margin on every screen; one type scale; corners concentric (outer radius = inner radius + padding), measured on the outermost DRAWN edge (a ring, stroke or outline drawn outside a frame counts), never on the frame in code |
| 5 | T1 | Cards, grouped lists, tiles, filled buttons | `python3 $S/card_probe.py <capture> x0 y0 x1 y1` (rough box in pixels) | `padding_check` PASS: the ink gap above the content = the gap below ± 2 pt (text ink sits ≈ 3 pt below its frame, so a card starting with text needs ≈ 3 pt less top padding; fail = a meter card at 18.7 top / 15.7 bottom); left / right equal unless intended; the content's left edge lines up with the title outside the card (± 1 pt); shadow reported (y, blur, opacity) or none |
| 6 | T1 | Tap areas | measure every tappable thing | ≥ 44 × 44 pt |
| 7 | T1 | Toolbar and nav-bar buttons (iOS 26) | read the code | system buttons (`Button(role: .close)` and similar); no custom circle or capsule behind them (it stacks into a white ring) |
| 8 | T1 | Largest text size (step 5 only; during the build write "n/a · accessibility pass at the end") | the largest-text capture + `python3 $S/layout_probe.py <capture>` on it | every pill and chip grows with its text; nothing is cut off or overlaps; layout_probe check C (L13) PASSES — no floating bar over content (a mini-cart bar becomes a nav-row basket button from `.accessibility1` up); a title with a trailing link stacks (`ViewThatFits`); a label on a photo is capped at `.dynamicTypeSize(...DynamicTypeSize.xxLarge)` and covers < 25 % of the photo; icons in fixed circles cap at `...xxxLarge` |
| 9 | T2 | Bold Text | the Bold Text capture | nothing wraps, clips or crowds |
| 10 | T1 | Pinned bottom button | the capture at rest | it sits in `safeAreaInset(edge: .bottom)` on a page-colour fade or bar ≥ 24 pt; no card, row or text is cut in half under it; on a paywall every plan is whole above it; its side margin and width are the SAME on every screen (measure each capture, ± 1 pt), the cart's "Checkout · total" included (never a split total + half-width button) — lock the screen root with `.containerRelativeFrame(.horizontal)` so wide hero art cannot widen the bar |
| 11 | T2 | One-tap changes | tap the control | it confirms in place and offers Undo for about 3 s |
| 12 | T2 | Hand-offs | step through the transition | items the person just picked travel into their new place; only new items fade in |
| 13 | T1 | Visual slots | `python3 $S/visual_check.py <capture> x0 y0 x1 y1 --kind hero\|mascot\|empty\|row\|3d\|photo` on each slot | no empty slot; no icon where a visual belongs; chroma ≥ 0.25 (line / mono styles skip it: the style is read from the profile's `## Visual style`); centred; ≥ 12 pt of room around it; no halo on cut-outs; flat art has no drop shadow; 3D / product art has one soft low shadow; every non-product slot holds its OWN picture (0 files shared between welcome, empty, success, paywall); in the dark capture every opening in the art (a handle loop) shows the page colour, never `artFill` |
| 14 | T1 | States | open each state | empty, loading and error states exist |
| 15 | T1 | Swipe back | swipe from the left edge on every pushed screen and step the frames | the back button and bar items never slide sideways (the bar is shown on both screens of the push, or hidden on both) |
| 16 | T2 | Search field | tap every search field | field, lens and text move as one piece |
| 17 | T1 | Switches, sliders, selected segments | the capture of each mode the app has (dark is where this fails most) | the switch's on-track is ≥ 3:1 against its thumb; no control is tinted with an ink token that flips between light and dark (an app-wide `.tint` reaches every Toggle: override it) |
| 18 | T1 | Settings and profile screens | `get_component settings-profile`, basics SP1–SP13 | all 13 pass: identity first on a profile tab, groups by purpose, one effect line per control and never twice, values visible, greys ≥ 4.5:1, every row works |
| 19 | T1 | Destructive flows (delete or close account) | open the flow | the tab bar is hidden; the data export is offered inside the flow; the red button and the safe button have different weights |
| 20 | T2 | Interactions | tap everything | press feedback and haptics as written by `sapientaste:animate`; every `find_moments` moment at the app's Motion dial is built |
| 21 | T1 | Component checks | `get_component <name>` for each component on the screen, section `Checks (pass / fail)` | every test in that section is yes |
| 22 | T1 | Bottom fade at rest (first-try F7) | the capture at rest (not scrolled), on every screen with a pinned bottom button or bar; measure the fade's top y and every text line's box | 0 headings or text lines overlap the fade's height; fix with bottom content padding = fade height + 16 pt. Example: fail = the "About the product" heading under the fade on detail |
| 23 | T1 | Control over art (first-try F8) | every stepper, + button, badge or heart drawn on top of art: measure the control's frame and the art subject's bounding box (the object, not the tile) | ≥ 8 pt between them, or the control sits outside the art box. If unsure: move it outside the art box (under it, or in the tile's padding corner). Example: fail = the "🗑 1 +" stepper over the bottom of the rigatoni bag |
| 24 | T1 | Onboarding Skip (first-try N10) | every onboarding capture that has Skip | Skip is a text button top-right in the nav row (default), above the art slot, same x and y on every step, tap area ≥ 44 × 44 pt; never under or beside the pinned button. Elsewhere only when the person or a measured anchor puts it there (named in the profile) |
| 25 | T1 | Root title top (first-try L11) | `python3 $S/layout_probe.py <capture> --root` on every root / tab screen (Home, each tab), in each mode the app has | prints `L11 … PASS`: the first ink under the status bar starts ≤ 80 pt on 874 (status + 24 pt). Fix: no empty nav row above the title — put the large title IN the bar row with `.toolbarTitleDisplayMode(.inlineLarge)` (bar stays shown on both sides of a push, row 15); never hide the bar on a root that pushes. Example: fail = native large title under an empty bar, ink at 131 pt; pass = inline-large, 69 pt |
| 26 | T1 | Pill bar with a leading circle (first-try L4) | `python3 $S/layout_probe.py <capture>` on every capture with a full-width bar (mini-cart, player, toast, bottom bar), in each mode the app has, default text size | prints `L4 … PASS`: the circle's padding top = bottom = leading ± 1 pt and bar radius = circle radius + leading padding ± 1 pt, measured on the drawn edge. Fix: draw rings and outlines INSIDE the thumb's frame (`Circle().inset(by: lineWidth / 2).stroke(…)`), never with negative padding; circle = bar height − 2 × pad. Example: fail = a ring 4 pt outside a 44 pt thumb in a 60 pt bar → padding 2.5 / 2.5 / 6.5; pass = 44 pt ring, 8 / 8 / 8 |
| 27 | T1 | Home's top line (first-try L12) | Read the first text line of every Home / tab-root capture | it is a greeting, the date or the app / account name, never the selected tab's own label ("Home" on the Home tab). Fix: replace it, or drop the title and start the hero under the status bar. Example: fail = "Home" 34 pt on Home; pass = "Good evening, Alex" with "+" and avatar right |
| 28 | T1 | Floating button or bar over content (first-try L13) | `python3 $S/layout_probe.py <capture>` on the first-screen capture at the default AND the largest text size, and the scrolled-to-bottom capture, of any screen with a pinned or floating button, pill or bar | every `L13 … PASS`: the 1–4 pt strip above each bottom bar is page colour. Fix: move the action into the header row, or add a bottom inset = button + 16 pt; at accessibility sizes a mini-cart bar becomes a nav-row basket button (`get_component cart-basket` §5a). Example: fail = the basket bar over the inline "Add to basket" at the largest text (91 % ink in the strip); pass = "+" in the header |
| 29 | T1 | Proof of checks | `python3 $S/proof.py record <capture> --screen <name> --state light\|dark\|large-text [--primary "#HEX"] [--secondary "#HEX" when the app has one] [--type <type>] [--root]` for every capture, then `python3 $S/proof.py verify` | prints `PROOF COMPLETE`: every screen has a large-text capture and one for each mode on the profile's `Appearance` line, each newer than the latest code change and passing its checks. Never report a screen as done while it prints `PROOF INCOMPLETE` |
| 30 | T1 | Overlays on art line up (2026-11-29) | `python3 $S/overlay_probe.py <capture> --card L,T,R,B --fill <each overlay's token hex> --card-radius <the card corner>` (see-through controls, row 36: capture with Reduce Transparency on and pass `--fill-at X,Y` inside each overlay instead of `--fill`) on every capture where a tag, chip, button, timer or live bar floats on a picture, map, video or card, in each mode the app has, at rest AND in each state it changes into (idle button → recording bar) | `D1–D4 PASS`: one inset per row, corner overlays on equal side and top / bottom insets ± 1 pt, paired overlays the same height, and card corner = control radius + inset ± 2 pt (concentric; our repeat rule). Fix: grow hit areas with `.contentShape(…inset(by: -4))`, never with `.frame(minHeight: 44)` (that moved a button 4 pt off its pair). Example: fail = tag top inset 12, button 15; pass = 13 / 13 |
| 31 | T1 | Art is sharp at display size (2026-11-29) | for every bitmap on screen: `source px ≥ shown pt × 3 × 0.95` (height and width), read from the asset and the frame in code | a painting shown 492 pt tall needs ≥ 1,402 px. Fix: regenerate at 4K / repaint in tiles and stitch, never upscale in the app; ship large art as tiles and draw only the visible ones. Example: fail = 1,020 px shown at 1,476 px (×1.45, soft); pass = 1,648 px |
| 32 | T1 | Every visible word earns its place (2026-11-29) | read every string on the capture aloud: what does it tell the person that nothing else on the screen already says? | 0 strings that repeat another element, 0 labels without a job (a "Coast Road · this week" tag over the art), stats named by their measure (Time, Distance, Speed) with units on the numbers. Fix: delete it or merge it into the element that already shows it |
| 33 | T2 | Consistency counts (first-try C11) | read the code and the capture; write each count | icons: 1 fill style (all `.fill` or all outline) + 1 weight + 1 colour token per screen · cards: 1 style (fill, radius, shadow, stroke) · 1 gap value between top-level blocks · the display text style used once per screen · ≤ 1 filled (primary-style) button per step or sheet. Fix in the shared component, never per screen. Library range for each count: value: measure in our library (TODO). Example: fail = an outline toolbar with one filled `plus.circle.fill`; two filled buttons in one sheet |
| 34 | T2 | Alignment counts | cluster the left x of every text and icon box on the capture (± 1 pt; `layout_probe.py` lists text frame origins) and count distinct left edges; count icon centre spines | report the count before → after; it never goes up after a change. Pass limit per screen type: value: measure in our library (TODO). The three named fixes: (1) a container that opens with a title gets less top padding than bottom so the ink gaps match (row 5 measures it); (2) on rows whose title can wrap, the accessory (value, chevron, toggle) centres on the row, not on the first line (`HStack(alignment: .center)`, not `.firstTextBaseline`); (3) when one row's icon is larger or tinted, all icons centre on ONE vertical spine and the text keeps one left edge |
| 35 | T1 | State table + state sheet (screens with 2+ independent conditions) | WHEN the screen or card depends on 2+ conditions that change on their own (status × modifiers, e.g. a budget card: under · near · over × synced · offline) → write the table (rows = status, columns = modifiers) in the spec; model it as one Swift `enum` + modifier flags; add one `#Preview` or DEBUG switcher entry per cell; capture every cell and join them into ONE labelled PNG (the state sheet) | every cell is drawn or ruled out with a written reason; the state sheet exists and is opened before reporting; n/a for screens with 0–1 conditions |
| 36 | T1 | Controls on art are see-through | every capture where a button, chip, pill, timer or live bar floats on a photo, painting, map or video: read the code for its fill; take one capture with the control over the brightest part of the art and one over the darkest; `sh $S/contrast.sh <label hex> <fill hex sampled behind the label>` in both; one capture with Reduce Transparency on | the fill is a system material (`.ultraThinMaterial` … `.thickMaterial`, or iOS 26 `.glassEffect`; the one primary action tinted with the primary), never a solid capsule; label ≥ 4.5:1 (icons, ≥ 18 pt bold ≥ 3:1) in both captures; still readable with Reduce Transparency. Fix: the next thicker material, never a solid fill unless `.thickMaterial` fails (reason in the profile). Example: fail = solid `#FFFFFF` live bar on the coast painting; pass = `.thinMaterial` capsule, 7.1:1 over sky, 5.2:1 over rocks |
| 37 | T2 | Every card has one job, one kind, few sizes (card drop, 2026-11-30) | list every card on the capture: its job in one line, its kind from `card-catalog` (23 kinds) and its size class; count size classes | each card's kind matches its job (an onboarding answer with no price is `option-select`, not a plan card); ≤ 3 size classes per screen; one text level wins by size, one by weight or a solid shape, the rest one grey step down. Fix: merge or re-size cards; re-set the hierarchy in the shared card component |
| 38 | T1 | Not AI slop: one visual move per key screen | key screens (home, progress, detail, reward, challenge, leaderboard, onboarding, empty, paywall, profile): name the screen's visual move (`find_moves` / `get_move` id, or the written bold idea) and measure its height on the first-screen capture ÷ the first-screen height; count the area made only of default containers (grey rounded card + text rows + thin bars + list rows) | the move exists, is the hero, and takes ≥ 25 % of the first screen (its `hero_share` ± 10 %); default containers ≤ 60 % of the first screen; every picture slot filled with their own content or art from an image tool (code only when they picked it or you have no image tool; never an icon or an empty box). Fix: build the move (design step 3b), never only re-space the cards. Example: fail = a running app Squad X (2026-11-30): grey Today card + list, hero 0 %; pass = a stamp passport or segmented challenge card as the hero; a radial glow / tinted sphere behind the number FAILS |
| 39 | T1 | Calm first screen | on the first-screen capture count: blocks below the hero (a block = one titled group), containers (cards / tiles / pills holding content), and numbers outside the hero (`measure_screen.py --json` lines containing a digit, minus the hero and the tab bar) | ≤ 2 supporting blocks; ≤ 4 containers; ≤ 10 numbers outside the hero; lists show top 3 (+ You) and See all; the profile lists what moved off screen one. Fix: cut and move facts to the detail screen, never shrink type to fit. Example: fail = Pocket test (hero + trio + 2 × 2 category cards + 3 bill cards = 4 blocks, 9 containers, 16 numbers); pass = Abode-style challenge home (hero + 1 card, 4 numbers) |
| 40 | T1 | Built from a teardown, not from rules | open `docs/design/teardown-<screen>.md` and the profile's `Reading:` line; compare the capture with the teardown | a teardown exists for 2 anchors (read order, blocks with sizes, rhythm, type ladder, bold idea, take / change); the build's margins, block order and type ladder match what the teardown says it takes (± 2 pt); references ≥ 60 % of the bytes read. Fix: read the anchors again and write the teardown, then rebuild — never patch the screen from a guide |
| 41 | T1 | Our six rules from the 5-category test (2026-11-30) | look at the framed capture (`frame_shot.py`) | (a) "me" in a ranked list = 2 pt primary avatar ring + name in the primary, no row outline, no tint; (b) 0 faint icons / shapes / stickers behind any text; (c) 0 places where ink and the blue (or any saturated) primary sit in one element or title — on a primary fill everything is white; (d) full-width cards ≤ 24 pt radius; (e) the first title ≥ 16 pt below the nav row; (f) list rows ≥ 56 pt, 0 stray coloured dots beside labels. Show every screen framed: 55 pt corners + Dynamic Island, no bezel |
| 42 | T1 | A fix keeps the character | only when the screen is a fix of an earlier version: compare before and after captures and read the profile's `Fix:` block | `Fix:` lists target + keep; block order, hero alignment axis, hero type (size ± 15 %), colours, card style and bold idea are the same; every praised element is still there; the after is NOT "big left title + grey meta + plain list" unless the before was; the change came from the smallest step that works (delete → merge → space → restyle → move → restructure only if asked). Fix: revert to the before and redo with (a)–(c) only |
| 43 | T1 | Judgement probe (our verdicts, Stage 1 of the judgement plan, 2026-11-30) | `python3 $S/judge_probe.py <unframed capture.png>`; on a fix of an earlier version add `--before <earlier capture.png>` (fix passes only, never redesigns) | `RESULT: PASS`: hero ≤ 7 text items (≤ 9 when the lead is ≥ 3 × the next size); lead ≥ 1.75 × the next text size unless a picture is the hero; ≤ 4 text items side by side; one alignment axis above the hero; no template (left big title + grey meta + plain rows with no visual hero); glow / tint < 25 % of the hero area; faint art behind text < 3 %; no ink + blue in one element; no tinted / outlined "me" row; rows ≥ 50 pt apart; card radius ≤ 30 pt; first title ≥ 16 pt below the status zone; no stray dots. Calibrated on 24 of our verdicts (24 / 24). Fix every FAIL with the fix protocol |
| 44 | T1 | Layout holds still on tap (sapientaste:steady) | for every control in the top bar, toolbar and tab bar, every search field and every chip / segment: `python3 $S/tap_record.py --bundle <id> --x <x> --y <y> --name <control>` then `python3 $S/shift_check.py --video <control>.mp4 --tap <x> <y>` (`--allow` the region the tap is meant to change) | `RESULT: PASS` — 0 elements moved ≥ 1 pt without changing. A FAIL → `sapientaste:steady` Steps 3–5 |
| 44b | T1 | No icon slides inside a pressed button (2027-01-01) | once per screen with something to tap: `python3 $S/press_check.py --bundle <id>` → `RESULT: PASS` (every button held with a real finger, touches cancelled, so no action runs). No simulator: `press_check.py --code <source folder>` | a row that shrinks to 0.97: its left icon goes 4.7 pt inwards and back. Fix: same size, 75 % opacity; only a lone sign in a round button < 65 pt scales |
| 45 | T1 | House checks (sapientaste:remember) | every row of `## House checks` in `.sapientaste/profile.md`: `rg -n '<pattern>' <files>` | 0 hits on `fail` rows (hits on `warn` rows are listed, not failed); every `### Overrides` line was applied instead of the Sapientaste rule it names |
| 46 | T1 | States and flows, UX only (`get_craft states-and-flows`, first-try S1–S33) | read the guide once, then per flow in the brief: (S1) name its peak and its ending (result, progress, next step); (S2) on step 1 read the progress; (S4) list every capped action and the words it shows; (S5) force each break-it state (airplane mode mid-flow, a failed sandbox purchase, an empty account, Restore with no purchases) and capture it; (S6) time every action from tap to first change (`tap_record.py`), and note what shows during waits > 0.4 s; (S7) read what tells the person the cost before the tap; (S26–S30) on a paywall read the trial days with the exact charge date and amount, compare how clear the charged price is against any free or $0 wording, look for a trial on/off switch, the optional renewal reminder, the headline that continues onboarding, and a "for …" line per plan; (S31) type in a field and leave the screen every way the app allows, then look for a keyboard left up; (S32) with no connection tap Try again twice and look for a visible change each time; (S33) make a slip (scrub, start over, mark done) and try to get the earlier value back; (S25) put the capture before the UX change next to the capture after it and compare composition, alignment and type ladder | PASS: S1 peak + ending named and covered · S2 progress > 0 on step 1 · S4 count + plain sentence + exact refresh date + the way past it · S5 every break-it state has a defined message, none a raw error or endless spinner · S6 0 artificial waits on routine actions, long jobs say step + time · S7 cost known before the tap · S26–S30 paywall: charge date + amount stated, real price at least as clear as the free wording, 0 trial switches, reminder optional, plans say who they are for · S31 no keyboard left on the next screen, draft kept · S32 every retry shows a visible answer · S33 the earlier value is one tap away after a slip · **S25 the UX fix did not change composition, alignment or type ladder (before and after differ in content and states only)**. FAIL examples: onboarding progress empty on step 1; "You've hit your limit" with no date; a UX fix that left-aligned a row on a centred screen, wrapped a pill to two lines or left the main button dead |
| 47 | T1 | iPhone Duo — ONLY when the person asked for it or the app already supports it, else "n/a" (`get_craft iphone-duo`) | `python3 $S/duo_shots.py --bundle <id> --udid <Duo simulator> [--tap "<button>"] [--type 123]` folds the phone, takes closed, open and half open, and runs `duo_check.py` (own pictures: `duo_check.py --closed c.png --open o.png --half h.png`) | `RESULT: PASS` (tabs in the side strip, no control wider than one part, nothing on the fold) and nothing typed or chosen is lost when the phone opens or closes; picking another item empties what was typed for the old one |
| 48 | T1 | A picture where one belongs, never an icon | `find_pictures` for this screen; `python3 $S/picture_check.py <app folder>`; `check_screen` with `screen`, `pictures`, `image_tool` | 0 icons or emoji in a picture slot; a screen that needs a picture has one; settings, forms and text lists have none; a made picture has the person's answer (1 ChatGPT, 2 Higgsfield, 3 code) or is named as a stand-in |
| 49 | T2 | App Store, only on a login, paywall, permission, AI or posting screen | `python3 $S/store_check.py --rules <login\|paywall\|permission\|ai\|feed>` | what Apple asks for on this screen is there, or said in ONE line; other screens: skip this row. Whole app: `sapientaste:ready` |

A row that does not apply to this screen (for example row 19 on a Home screen, row 24 on a screen that is not
onboarding, row 25 on a pushed screen) is written as "n/a". Row 46 applies to every flow (S4, S6, S7 only where the screen type has them; S25 on every UX change). Rows 22–26 carry the first-try ids F7, F8, N10, L11 and
L4: report a miss as `row 22 · F7 · …` so it matches `get_rules` part `first-try-mistakes`.

**Before this table: the two look passes** (`sapientaste:design` step 5). No `Look 1:` and `Look 2:` lines in the profile → do them first.
A FAIL that is wrong for this screen (clock times, bark grain, a hero scene over the colour budget): one line why, then go on. Never
make a good picture worse to please a script.

### Step 3b — Person-kept choices and known false positives (waivers, 2026-12-07).
WHEN a check fails on something the PERSON chose to keep (their page wash, a content-true colour, their layout), or on a
known false positive from this table → DO write one line in `.sapientaste/profile.md`:
`waive: <check id> · <reason> (<person | known false positive>, <date>)` — check id = `colour <n>` for colour_check
check n, or the probe id (`L13`, `L4` …). `proof.py` then prints that line as WAIVED and still passes. Content-true art
colours go in the profile as `Content colour: #HEX` (colour_check and proof read it). Never waive a real miss to pass:
no waiver without the person's words or a row below. CHECK: every waiver has a reason and a source.

| Known false positive | Seen | Fixed in the probe? |
|---|---|---|
| L13 on a plain pinned button (its own resampled edge) | Dewy | yes (0.5.54) |
| me-row on a strong filled button or a capsule leader pill | Volt, segmented-challenge-card | yes (0.5.56) |
| OCR reads a drawn face as a short letter+digit token ("Y1") | Pawly | yes (0.5.56) |
| hierarchy splits one two-line headline | Volt | yes (0.5.49, merge_stacked) |
| L4 reads a tall card as a pill bar | Pagewise dark | yes (0.5.49, > 60 pt skipped) |
| L4 reads a tinted pill's own rounded cap as its circle (0 / 0 / 0 padding) | Pawly dark | yes (0.5.58) |

### Step 4 — Report and fix.
1. List every miss as one line: `row # · tier · measured value · the fix`.
2. Fix every T1 miss in the tokens or the shared component (not as a one-off value on one screen).
3. Capture again and re-run the rows that failed.
4. Show the screen only when every T1 row is yes. Report T2 misses you left, each with its reason.

### Step 5 — Accessibility pass (once, at the END of the whole job — not per screen, not per round).
WHEN: every screen of this job is built, checked in the modes it has, and approved (the last step before the final
reply). Not on the first key screen, not after each change. Exception: the person asks for it earlier.
DO:
1. Ask ONE question (the client's question tool if it has one): "Last step: make every screen work at the largest
   text sizes? People with low vision use them, and it's cheapest now." Options: **Yes, now** (recommended, default) ·
   **Later**. IF nobody can be asked → take Yes.
2. IF Yes → capture EVERY screen at the largest size (`xcrun simctl ui <udid> content_size
   accessibility-extra-extra-extra-large`, or the app's Dynamic Type preview), in one mode (the second too, IF the app has it, when a screen has a
   coloured surface under text). Run row 8 and first-try F4 on each. Fix in the shared components (stack instead of
   truncate, grow pills, one column grid, scroll), capture again, then reset to `large`.
3. IF Later → write `Accessibility pass: pending (person chose Later, <date>)` in `.sapientaste/profile.md` and
   name it as the Next step in the final reply.
CHECK: every screen has a largest-text capture with row 8 = yes, or the profile says pending by the person's choice.
EXAMPLE: good: 7 screens built → one question at the end → Yes → 7 AX5 captures, 3 fixes (truncated
nav subtitle, empty state "…", 2-column grid → 1 column). Bad: AX5 captures and fixes after every screen of round 1.
Note: the CODE habits apply from the first line (text styles or scaled fonts, no fixed heights on text containers,
pills that hug their text) — they cost nothing while building and are expensive to retrofit. Only the screenshot
review and the fixes move to the end.

## Checks on this review itself (all must be yes)
0. T1 · Was row 0 run on every screen of an existing app, and does it print PASS?
1. T1 · Were the build captures taken (each mode the app has, and Bold Text)? At the end of the job: was the accessibility pass
   (step 5) run, or left pending because the person chose "Later"?
2. T1 · Does every row of the table have a result: a number, PASS, FAIL, "n/a" or "not run"?
3. T1 · Are there 0 open T1 misses?
4. T1 · Was every fix made in the theme file or a shared component?
5. T2 · Is every remaining T2 miss listed with its reason?
6. T1 · Were rows 22 (F7 fade), 23 (F8 control over art) and 24 (N10 Skip) measured on the at-rest captures, or
   written "n/a" with the reason?
7. T1 · Was `layout_probe.py` run on every capture — the largest-text ones included — (with `--root` on root and tab
   screens), and does every line it printed say PASS? (Rows 25, 26 and 28: these are the misses a person spots first,
   so they are never left to the eye.)
8. T1 · Does `proof.py verify` print `PROOF COMPLETE` (row 29)? Paste its last line in the report.
9. T1 · Were rows 30–32 run on every capture with an overlay, a bitmap or text — and, after a correction round, was the
   WHOLE table re-run (not only the rows for the items the person named)? Each item the person listed is reported with
   the measurement that proves it (e.g. "Start ride: bottom 13 pt, side 13 pt, row 30 PASS").
10. T1 · Were rows 33–35 run: every consistency count written as a number, the alignment count before → after, and a
    state sheet for every screen with 2+ independent conditions (or "n/a" with the reason)?
11. T2 · IF the profile has a `Facets:` block: is each facet scored 1–5 on the capture, with the top facet at or above
    its target (or the gap named)?
12. T1 · Was row 36 run on every capture with a control on a photo, painting, map or video (material fill, contrast over
    the brightest and the darkest part of the art, Reduce Transparency capture)?
13. T1 · Noticing pass — every screen, every time, small fixes included. After the table, watch
    a recording of the flow (cold open → core job → back) and answer 7 lenses in one line each, naming the cause:
    (1) where did I hesitate? (2) where did something do other than I expected? (3) where did the feeling change?
    (4) what did I look for that was not there? (5) what does the screen assume, hide or push? (6) does the type,
    colour and hierarchy look made or assembled? (7) does it respond at once and move as connected pieces?
    Pass: 7 answers, each a numbered finding (fixed before showing) or "nothing". Never "clean", "nice" or "off".
14. T1 · One mode unless they asked: is `Appearance:` one mode, or `light + dark` with the person's words in brackets, and was the dark
    mode question asked once, after the first screen was approved (new app, their words did not say)?
