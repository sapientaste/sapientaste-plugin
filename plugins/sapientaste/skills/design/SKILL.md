---
name: design
description: Design a new app screen, flow or whole app from a plain sentence, the way a senior product designer would, from real measured apps instead of the AI default. Helps with requests to design, build, create, mock up or redesign UI — onboarding, paywall, home, list, detail, settings, empty state, sheet, card, tab bar, any SwiftUI or Expo / React Native screen. Covers paywall, checkout, onboarding, setup, quota, credits, limit, offline, failed payment, restore, empty list, loading, progress, quantity, tip and top-up screens too (get_craft states-and-flows: UX only, never layout).
---

# Sapientaste · design

Uses the `sapientaste` MCP tools and the plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"`.
Do the steps in order. Do not skip a step. When a step says "If unsure", take that default and say so in one line.

## Words (one meaning each)
- **person** = the human you are working for.
- **profile** = `.sapientaste/profile.md` in the project root: the app's design memory.
- **reference** = a real app screen from the library, returned as written text (never an image).
- **anchor** = one of the 2–3 references you read in full for a screen.
- **direction** = one possible look for the app: feel, colours with their source, type, one signature idea.
- **key screen** = the ONE screen you build and get approved first. Default: Home. For an onboarding-only job: its first step.
- **visual slot** = a place on a screen that needs an illustration, mascot, 3D object or photo.
- **core job** = the ONE thing the app exists for, in the person's words (a recipe-box app:
  "cook tonight's meal one step at a time").
- **structure** = how the person reaches the core job: the key screen's layout, its navigation, where the core job's
  result lives, and the gesture that reveals it (the 4 axes in step 6). Colour, density, type and radii are NOT structure.
- **signature interaction** = the ONE interaction only this app has, on the core job (step 6b).
- **facet** = one quality the app wants people to feel (calm, playful …), ranked, scored 1–5 (step 6a).
- **range** = directions that reach the core job by a different mechanism. The same control restyled is NOT range.
- **T1** = must pass before anything is shown.

## Rules for every reply to the person
1. At most 8 lines, a plain list, simple words.
2. Three parts, in this order: **Done** (1–3 lines, plus the picture if there is one) · **Decide** (exactly ONE question
   with 2–4 options, your recommendation first; use the client's question tool if it has one) · **Next** (one line).
3. Never ask what you can infer from the brief, the code or the profile.
4. IF the person does not answer → take your recommended option and say which one you took.
5. A direction is always shown as ONE picture, never as text only (step 6).
6. Never ask for installs or settings (Bold Text, tracing tools, a browser extension, an image tool account) before the
   first design is shown. Offer them only in step 8c, after the key screen is shown. ONE exception: Xcode / a simulator
   (rule 7), because the first design runs there.
7. Platform (T1). WHEN the job is an app
   or a screen → DO build a NATIVE app: the project's own stack if it has one (SwiftUI, Expo / React Native, Flutter),
   else SwiftUI; run it in the iOS Simulator; never a website or HTML page unless the person asks for web. Before the
   first build run `xcode-select -p` and `xcrun simctl list devices available`. IF either fails → ONE line: "To see the
   app as it really runs I need Xcode: install it from the Mac App Store and open it once, then say done." and wait;
   meanwhile show the direction picture. Codex / sandboxed clients: building needs write access outside the project
   (DerivedData) → pass `-derivedDataPath ./build` to xcodebuild so everything stays in the project folder.
   Codex: IF no tool whose name contains xcodebuildmcp (any letter case; the Codex app shows mcp__xcodebuildmcp__*) is in your tool list → ask ONCE before building:
   "To run and see your app in the iOS Simulator inside Codex, install OpenAI's Build iOS Apps plugin: Plugins in the
   sidebar → search Build iOS Apps → Install (or run: codex plugin add build-ios-apps@openai-curated), then start a new
   chat." With it: build + run with its ios-debugger-agent, mirror the Simulator in the Codex in-app browser
   (ios-simulator-browser), screenshot the key screen and check it before showing. Never build an iOS app blind.
   NEVER WAIT for that answer: ask it in the same message as the work you continue with. No answer, or no way to ask
   (a headless, scheduled or background run) → build and run with plain `xcodebuild -derivedDataPath ./build` and
   `xcrun simctl` (install, launch, `simctl io booted screenshot`), and check those captures. The plugin is an upgrade,
   never a blocker.
   CHECK: 0 HTML / web builds for an app request; the key screen is shown as a Simulator capture.

## Order of authority (T1, every step)
WHEN two sources disagree (the person, Sapientaste rules and data, your own habits) → DO follow this order:
1. The person's own words (what they typed, then the references they gave).
2. Sapientaste rules and data (this skill, the MCP rules, the library references).
3. Your own model defaults — only where Sapientaste is thin: fewer than 3 close references after step 3b's neighbour
   rows (the strong "search real examples" suggestion only on its triggers (step 11)). Write each such choice in the profile's `Decisions` as `<choice> — model
   fallback (<n> close references)`.
CHECK: every choice in the profile names its source (person · their reference · rule id · library app · model fallback);
0 model-fallback lines for a screen that had ≥ 3 close references.

### Push-back (once, gently)
WHEN the person asks for something that looks AI-made or unlike real top apps. Closed list of triggers: a purple,
violet or indigo gradient · a cream, beige or warm-white page · 3 or more unrelated colours · glass or glow on every
card · emoji as icons · a radial glow behind a number · text on a busy photo with no scrim → DO:
1. Say it ONCE, in ≤ 2 lines, kindly, with the reason and what real apps do instead. Example: "Purple gradients are the
   most common sign of an AI-made app; the top finance apps use one clear colour on white. Use our pick, or keep
   purple?" Default option: our way.
2. IF they agree → use the Sapientaste way.
3. IF they keep their choice → apply exactly what they asked (their colour, their gradient) and keep every other rule
   (pure-neutral page, one primary, contrast, spacing, type). Write `Decisions: <their choice> — person kept it after
   push-back` in the profile. Never raise it again in this project.
CHECK: ≤ 1 push-back per topic per project; the person's final choice is in the build; every other T1 rule still passes.
EXAMPLE: good = they keep `#7B3FE4`: it becomes the one primary, the page stays `#FFFFFF`, no second colour is added.
Bad = refusing, asking again on the next screen, or turning the whole palette purple because one colour was purple.

## Gate (every model, every screen, T1 — do this even if you skim the rest)
1. Before showing ANY screen: call the MCP tool `check_screen` with every visible string in reading order (`texts`),
   the tappable labels (`buttons`), the hex colours (`colours`), the `anchor` you studied and built from, the `sketch`
   you showed first, the `palette_primary` you ran palette.py with, and `gaps` in pt (`headline_to_subtitle`,
   `subtitle_to_next`). Missing anchor / sketch / palette = FAIL.
2. FAIL → fix in the current code (delete words first), call it again. Never show a screen until it says PASS.
3. iOS app: capture the running screen in the Simulator, then run `python3 $S/capture_check.py <capture.png> --type <screen|success|empty|onboarding>`
   (ghost shapes left at low opacity, dead space over 140 pt / 240 pt on success, clipped edges). FAIL → fix, capture again.
4. The method, every time: sketch the direction first (one picture; asked for ideas = every idea drawn in it) → build → run in the Simulator with real taps and
   drags (XcodeBuildMCP in Codex, the simulator tool in Claude) → check_screen + capture_check → only then show.
5. Every drag / swipe / flick: build it from `get_craft gestures` section "Drag to commit" (finger 1:1, release spring
   seeded with the finger's speed, commit on 0.5 of travel or a > 450 pt/s flick, grab mid-glide with no jump), then run
   its 3-touch feel test in the Simulator: half-drag release glides back (≤ 12 pt per frame), short flick commits, re-grab
   doesn't jump. Never position a draggable from @GestureState.

6. An app that already exists keeps its brand and its features. Pass `app_status: "existing"` and `keep` (theme, page,
   primary, colours, features) to `check_screen`, and run `python3 $S/keep_check.py check --screen <name> --has "<every
   feature=where it is on the capture>" --capture <capture.png>`. FAIL → put it back, or ask the question it prints. Never explain it away.

## The Keep list (T1, every step; the brief's step 1b writes it)
WHEN the app already exists (`.sapientaste/keep.json` says `existing`) → DO:
1. Keep its theme (light or dark), page, surfaces, main colour, meaning colours (buy / sell, up / down, status), font, logo
   and navigation exactly. Every number in this skill about white pages, pure neutrals, one primary or the never-list is
   for NEW apps and for things you add; it never changes a colour the app already has.
2. Keep every feature of the screen. The calm budget (step 8) orders and groups features: a tool may move into a sheet,
   a menu or a second row only after the person says yes to that move. It never deletes one.
3. WANT to change an item on the list? ASK FIRST, one item, with their value and yours: "Your page is dark navy #171A26.
   Keep it (recommended), or change it to white?" No answer = keep. A yes → `keep_check.py allow <item> --to … --words "…"`.
4. What you DO improve without asking: hierarchy, spacing, alignment, type sizes, contrast of text, tap areas, states,
   motion, and how the features are grouped inside the screen.
CHECK (T1): `keep_check.py check` prints `RESULT: PASS` on every screen of the job.

## Procedure

### Step 0 — Brief first.
IF `.sapientaste/brief.md` does not exist → run `sapientaste:brief` now (it writes the brief silently and asks at most
3 questions). IF it exists → read it. Every step below starts from the brief and never asks a question the brief
already answers. When the person later changes a decision, add a `[user]` line under the brief's `## Changes`.

### Step 1 — Read. No question.
Read the brief, the person's sentence, everything attached (images, links, a named app or brand) and the project's code.
Read the profile. IF it does not exist → create it with `sapientaste:profile` after step 2.

### Step 2 — Write each screen's job.
One line per screen: what the person opens it for in THIS app, and the question it answers.
For every flow, call `get_craft states-and-flows` once and write under the flow: its peak screen and its ending (§1),
step-1 progress > 0 (§2), its break-it states (§5); add §4 (limit reached) for capped actions, §6 (show work vs 0.4 s)
for waits, §7 (cost known before the tap) for buy / add / pay screens, §31–§35 (trial days with the exact charge date, real price as clear as any free wording and never a trial switch, optional renewal reminder, paywall continues onboarding, plans say who they are for) for paywalls, §36 (leaving a screen closes the keyboard, the draft stays) for text fields, §37 (every retry answers) for retries, §38 (a slip never overwrites saved progress, the earlier value one tap away) for saved places, drafts and done marks. This guide is UX only (what a flow contains): it
never decides layout, order, components, placement, sizes or type; those come from the anchors and the screen's own
components.
Example: a money app's list = its transactions; an empty state = the main list before the first item, full screen.
References decide style and details. They never decide which screen it is.

WHEN a screen is named only by its type ("home", "list", "detail") or you must decide which screens the app needs →
DO read the row for the profile's `Category` in this table. The person's brief wins over the table. IF the category
is not listed or you are unsure → use the `default` row.
CHECK: every screen line written in this step names the row's meaning (for example "Detail = product page"), and every
screen in the row's "Also key" column exists in the plan or has one line saying why it is not needed.

| Category | Home = | List = | Detail = | Also key |
|---|---|---|---|---|
| shopping-commerce (shop, grocery, marketplace, food delivery) | categories + featured products + the live basket bar | the product grid of one category or search | the product page: big product picture, name, size, price, quantity stepper, add to basket | basket / cart with total, delivery gap and the next step; empty basket |
| finance | balance + the latest transactions | transactions | one transaction: amount, merchant, date, category, note | add / transfer; budget; empty transactions |
| health-fitness | today: plan, rings or totals | the history log (workouts, meals, runs) | one workout or session with its numbers | the live session / tracking screen |
| wellness-mindfulness | today's session + streak | the session library | the session page with its play button | the player; the check-in (mood, sleep) |
| social-dating | the feed or the match deck | matches, followers or likes | a person's profile | compose; chat |
| messaging | the conversation list | the conversation list | the conversation thread | compose; contact info |
| productivity (tasks, notes, habits) | today's items | all items of one project or list | one item, editable in place | quick add; empty list |
| ai-assistant | a new chat: prompt field + 3–4 suggestions | past conversations | one conversation | voice; attachments |
| music-audio | listen now | the tracks of a playlist or album | the album or artist page | the now-playing player |
| video-streaming | rows of titles | a category grid or search results | the title page: play, episodes, details | the player |
| photo-camera | the camera or the photo grid | an album grid | one photo, full screen, with edit | capture; edit |
| travel-maps | the map or my trips | places or search results | the place or trip page | booking; directions |
| education-learning | today's lesson + progress | the course path or units | one lesson or exercise | the result screen |
| news-reading | the story feed | a section or saved stories | the article reader | listen / audio |
| games-entertainment | play + level select | levels or leaderboard | the game screen | the result screen |
| lifestyle-home (recipes, plants, pets, home) | my items + what is due today | the item collection | the item page (recipe steps, plant care, pet profile) | add item; cook / care mode |
| utilities-tools | the tool itself, ready to use | history or saved results | one result | the settings it needs |
| default | the core job's main action + the latest items | all items of the app's main noun | one item | add / edit; empty state |

Example: a recipe-box app (lifestyle-home) → Home = what to cook tonight + saved recipes; Detail = the recipe page
with ingredients and steps, not an "info" page; Also key = cook mode, one step per screen.

### Step 2b — Architecture before pixels (new apps and whole flows; skip for a single screen).
WHEN the job is a new app or a whole flow → DO, before any visual choice:
1. Write the stock iOS version in 3 lines: the navigation (`TabView` or one `NavigationStack`), plain `List` screens,
   system sheets. This is the baseline.
2. Test every tab with one question: "peer of the core job, or support?" Peer = something the person opens the app for
   on its own. Support = it helps a peer (profile, settings, help chat, search, account). Support moves to a header
   button, an inline field on the peer screen, or a sheet. IF fewer than 2 tabs are peers → no tab bar: one screen +
   sheets. IF unsure → support.
3. Every change from the baseline gets one line: what changed and why the core job needs it. A change with no line is
   reverted to the baseline.
4. Write it into the profile: `Architecture: <tabs, each marked peer> · <support items and where they live>`.
CHECK: the profile has the `Architecture:` line; 0 tabs marked support; every change from the baseline has its reason.
EXAMPLE: good (recipe box) = tabs Tonight · Recipes (both peers); account → avatar button in the header; "ask about a
recipe" → a field on the recipe page that opens a sheet. Bad = tabs Home · Chat · Profile where Chat only answers
questions about the recipe on screen.

### Step 3 — Pull references.
1. For each screen type call `find_by_category` with the same three arguments every time: `app` (what the app is, for
   example "habit tracker for students"), `project` (its name), `prefer_style` (its style family; first call: your
   best match from `get_family` with no name). It returns the closest references first.
2. IF the result has a `thin` block (fewer than 3 close references) → do step 3b. Searching real examples is step 11: only on
   its triggers (the 2nd change to the same thing, or an ask our references do not cover).
3. `get_rules` part `core` (≈ 28 KB: the only rules you read before building; taste is in it and wins). READING BUDGET:
   the bulk of your reading is the 2 anchors' deep specs and your teardown of them (step 8). Any other rule, guide or family
   is opened only to settle a doubt, by section (`get_component <name> section=<word>`, `get_craft <name>
   section=<word>`), at most 3 sections per screen. Never fetch a whole long guide; never fetch the same part twice.
   CHECK: the profile's `Reading:` line lists each fetch with its size; references ≥ 60 % of the bytes read (the core card not counted).

### Step 3b — Too few references: use the neighbouring niches in the library.
WHEN `find_by_category` returns a `thin` block, or fewer than 3 close references, for any screen (onboarding
most often) → DO these steps in order and stop as soon as you hold 3 close references for that screen:
1. Find the app's niche in the table below. IF it is not listed → use the `default` row.
2. For each neighbour in the row, in order: call `find_by_category` with `app` = the neighbour's words, the same
   `project` and `prefer_style` as always, `component` = the screen (for example `onboarding`) and `app_category` =
   the neighbour's category. Keep the references that fit the screen's job from step 2.
3. Still fewer than 3 → `find_screens` with the screen's job in plain words (for example "grocery onboarding pick
   first products").
4. Still fewer than 3 → build from what you hold plus our rules and your own reasoning, labelled `model fallback` in
   the profile's `Decisions` (see "Order of authority"). Searching real examples is step 11 (only on its triggers).
CHECK: the profile's `References used` marks each neighbour reference "(neighbour: <niche>)"; 0 internet searches
without a step 11 trigger and the person's yes.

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

Example: good = a grocery onboarding with 1 close reference → the food delivery row (shopping-commerce) adds 2 → 3
reached, no outside search. Bad = opening an outside site on the first build.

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

### Step 6b — Signature interaction (whole apps and whole flows; skip for a single settings, form or sheet screen).
WHEN the job is a new app or a whole flow → DO, after the direction is picked:
1. Write ONE line: "<trigger> → <what moves> → <what it shows about the core job>". It must:
   - sit on the core job's action (from step 2), on the key screen;
   - show information the person needs (an amount left, a total, progress, a result), not decoration;
   - be more than a stock pattern. Stock alone (never enough): press scale · fade · standard push · standard sheet ·
     confetti · a haptic only · a number that only changes.
   IF unsure → "adding the core item shows how far the person is from the core job's goal".
2. Take its motion from the picked direction's clip or pick id (step 6, item 3). IF step 6 followed the person's
   references (no direction cards) → run `find_motion` now with the line from item 1 and the same `app`, `project`,
   `prefer_style`. IF there is no measured clip → step 11 for this interaction before building it.
3. Write it into the profile as `Signature interaction: <the line> (motion: <clip / pick id>)`.
4. Build it FIRST on the key screen (step 8, item 1), alone, before any other component. Build it in plain grey shapes
   first: rounded rectangles in the `surface` / `ink3` neutrals, no art, no colour, no copy, with the real motion
   values. Record it on the running app (`python3 $S/tap_record.py --bundle <id> --x <x> --y <y> --out work/ --name
   signature`, add `--drag-to X Y` for a drag), step its frames and answer "does it feel right?". Only then add art,
   colour and copy, and record again before step 8 item 2 starts.
5. It appears again wherever the core job's result shows (other screens use the same motion and the same numbers).
6. Depth ladder. Rungs (closed list): R1 works with real data · R2 matches the family (type, colour and radius tokens) ·
   R3 every state change animated · R4 tuned to measured values (timing and spring from the `find_motion` clip or pick,
   never guessed) · R5 per-part detail (each part moves on its own: each digit rolls, each item lands on its own beat,
   on one shared clock). Write the rung in the profile line (`… (motion: <id>) · rung R4`). It never ships below R4.
   Before calling it done, write what R5 would add, and build it IF the Motion dial is 4–5.
CHECK (T1): the profile has the `Signature interaction:` line; a grey-shapes recording AND a dressed recording exist in
the project before any screen other than the key screen is built; 0 stock-only signatures; the rung is R4 or R5.
Example: good (a recipe-box app) = "tick a step in cook mode → the step slides up and shrinks into the progress
strip, the next step rises into its place and the timer for it starts → tonight's meal, step by step". Bad = "tap
the step → a checkmark appears" (stock: a mark that only changes).

### Step 7 — System.
`get_family` with the family name. Put colours (from step 5), type, spacing and radii in ONE tokens file. Every
screen uses only those tokens. No colour, font size or radius value anywhere else in the code.
Priority: the family sets spacing, density, type, card radii and component layout. Its colour scheme and its main-button
shape never override step 5: where they disagree, `sapientaste:color` wins (person > their references > colour skill >
family) and one `Decisions` line in the profile records it.

### Step 8 — Build the key screen first.
1. Signature interaction first (step 6b): build it alone on the key screen with the picked direction's structure
   (its 4 axes from step 6), record it, step its frames. Then build the rest of the screen around it.
2. Pick 2 anchors from the step 3 list (prefer ones that come back with a `deep` spec; never take a look from one marked
   `never_take`). Read each IN FULL, TWICE — pass 1 structure, pass 2 character (what makes it not generic; write 1–3
   character lines; your screen keeps at least one). Reference text: every anchor and move returned for the screen read in full (≥ 3 anchors, or all there are), ≥ 8 KB and ≥ 50 % of what you read (merged anchors are ~4 KB each, 2026-12-07). Read each with
   `study_screens`, then write a TEARDOWN per anchor into `docs/design/teardown-<screen>.md` before any code:
   - read order: what reads 1st / 2nd / 3rd and how it wins (size pt, weight, colour role, space around it);
   - blocks top to bottom with their measured heights and paddings; the spacing rhythm (the distinct gaps);
   - the type ladder (every size and its role); colour roles;
   - the bold idea and how it is built; what you take (3–5) and what you change (your content, palette, glyphs).
   Your screen's numbers come from the teardown (margins, gaps, type ladder), not from a guide.
3. Write per anchor: what you take, what you change. Follow the anchors strictly in structure, flow, sizes and
   restraint, and KEEP each anchor's one bold visual idea; change the details (your content, palette, glyphs), never its
   brand art or copy. The picked direction's 4 axes win over the anchors' structure.
3b. Visual move. WHEN the screen is a key screen (home,
   progress, detail, reward, challenge, leaderboard, onboarding, empty, paywall, profile) → DO `find_moves` with the
   screen in plain words + `app` + `project` (old sessions: `get_craft name=moves section="<screen> | app: <app>"`).
   Only moves made for THIS kind of app come back; never borrow a move made for another kind of app (a budget app
   with a step tracker's hero is a template). Open the best
   with `get_move`, and build it as the hero of the first screen at its `hero_share` (≈ 30 % or more of the first screen
   height): the treated number, scene, object, map or mascot the recipe gives, in the app's palette (colours are roles).
   Its art: on the first build it is ALWAYS drawn in code (SwiftUI shapes / Canvas, react-native-svg / Skia, SVG /
   Three.js / WebGL on the web), even when `build.route` says "generate". IF code cannot do it well (photoreal, a
   complex character, a texture) → `sapientaste:assets` §3 "Image tool ask": once per project, ChatGPT (recommended)
   · Higgsfield · Magnific, each with its link, plus one style-locked prompt; the code art stays until their image
   is in `.sapientaste/drops/`. IF no move fits → write the screen's one bold idea yourself
   (a treated hero number, a scene, an object, a map, a mascot) in the same recipe shape before building.
   Write `Visual move: <id> (<screen>)` in the profile.
   CALM BUDGET. The move does not license packing every fact onto the first screen. The first screen holds:
   - the hero (the move) + at most 2 supporting blocks, each answering one of the brief's asks with ONE visual form;
   - ≤ 10 numbers outside the hero (count every figure: amounts, counts, dates, ranks) — calm references: 4–14;
   - ≤ 4 containers (cards / tiles / pills that hold content) — a list of 5 people or 4 categories is ONE container;
   - lists show the top 3 (plus "You" when you are not in it) and a "See all"; secondary facts (per-day averages,
     split totals, trios under the hero) move to the detail screen.
   An existing app: its own features are not "extra facts". Count only what you add; group and order the rest, and ask
   before moving one off the screen.
   Pro tools (trading, charts, editors, dashboards, `pro-data`): people open them to see many numbers at once. The budget
   does not apply to the tool area (chart, scales, indicators, order buttons, timeframes); it applies to everything around it.
   Write the cut list in the profile: `Moved off screen one: <fact> → <where>`.
   CHECK (T1): the first screen's hero is the move (name it in the report); 0 key screens made only of default grey
   cards + text rows + thin bars; the calm budget holds (≤ 2 supporting blocks, ≤ 10 numbers outside the hero, ≤ 4
   containers). Example: bad = "Today 8,432" in a grey card over a list (a running app Squad test,
   2026-11-30); good = the challenge as one segment per day with small mascots on top (`segmented-challenge-card`). Never a radial
   glow / tinted sphere behind a number.
   EXCEPTION — settings, preferences, notification settings, account and profile screens: `get_component
   settings-profile`, then `settings-profile-<kind>` (147 picked references in 28 kinds). Choose the reference by
   kind → theme → layout → category, copy its layout 1:1 (order, sizes, gaps) in the app's own colours and type, and
   pass its basics SP1–SP13.
4. Write two layouts for the screen in words. Keep the calmer one that answers the screen's job fastest.
5a. Home / Today / Feed tab (any tab root): `get_component home-header` FIRST. Pick ONE of its 15 top kinds by the
   person's first-second job (its table), write `Home top: <kind> (<reason>)` in the profile, and build the top-left
   exactly as that row says. Never the stock block (small grey label + big number top-left + round button right).
   CHECK: the profile names the kind; the top-left corner holds what the row says.
5. Cards (2026-11-30): for EVERY card write its job in one line, then `get_component card-catalog` and pick ONE of its
   23 kinds by that job (not by look) and one size class (small · half · strip · medium · large · hero; ≤ 3 classes
   per screen). Pull 3 real cards of that kind: `find_by_category` with `card=<kind>` (+ `app_category`, then
   `style`). Copy their structure and sizes, never their colours.
   Components: build them from the teardown. Open `get_component <name> section=<word>` (its default spec, or its
   `Checks`) only for a component the anchors do not show or that you are unsure of — a section, never the whole
   guide, and within the 3-section budget of step 3.
6. Visual slots: `get_craft visuals` (the brief's `## Picture slots` already lists them). Mark each slot with its kind
   and size and make it through `sapientaste:assets`. Needs a visual: welcome, onboarding, feature intro, empty state,
   success, paywall, permission, product lists, profile photo. No visual: settings, forms, text lists.
   First build (T1): EVERY slot is filled with art made in code in the app's stack (SwiftUI shapes / Canvas; Expo:
   react-native-svg or Skia; web: SVG, Three.js or WebGL), in the app's palette. Never empty, never an icon in a
   picture slot. Illustrations: the method question (code recommended, ChatGPT as backup, traced to SVG) is asked
   when the first illustration is planned (`sapientaste:assets` §0 / brief Q-F); default code.
6b. Copy: for every headline, button, helper line and empty-state text, take its length, tone and rhythm from the
   anchors' `copy_pattern` (returned by `study_screens` / the anchor: word count, structure and tone per block, e.g.
   «3 words · Sentence · ends ?»; the MCP serves patterns, never real words), and write it in your own words for THIS
   app (a 2–3 word button, a one-line helper, a short headline). Never paste a line.
   CHECK: every text on the screen is within ± 30 % of the matching pattern's word count; 0 lines copied.
7. Build it with the build rules below.
8. Every interaction on it → `sapientaste:animate` (it starts with `find_moments` for the screen, so the moments nobody
   asked for still get designed).
9. Run `python3 $S/judge_probe.py <capture.png>` (our judgement, measured) and `sapientaste:check` on it. Fix every FAIL
   and T1 miss — and every later correction from the person — with the STRICT FIX
   PROTOCOL (`get_craft fix-protocol` Part A): from the current code, smallest change first (delete words → merge → space
   → restyle → move → restructure only if asked), composition fingerprint unchanged, template test passes.
10. Show it (light, dark) framed in the iPhone shape (`python3 $S/frame_shot.py in.png out.png`: 55 pt corners +
   Dynamic Island, no bezel) and the signature recording. Ask: "Keep this for the rest, or change colour / layout / density?" IF they say it doesn't look good → ask Q6 first: "Fix the details, or try a different look?" (default: fix; a different look = 2–3 variants on another layout or style axis as ONE picture, same brand and content; never a rejected one).

### Step 8c — Offer installs only now (after the key screen is shown).
WHEN the key screen has been shown once AND a tool in `sapientaste:setup` §"After the first design" is missing → DO
add ONE line under Next: "To make it better I can set up: <tool> — <the exact reason for THIS app>" (at most 3 tools,
one reason each, from that table). Never before the first design. IF the person says no or does not answer → go on
without it and do not ask again in this project.
EXAMPLE: good = "Xcode's simulator — so I can tap the basket animation and check it in dark mode." Bad = asking to
install Xcode, a simulator and Bold Text before any screen exists.

### Step 8b — Onboarding (when the job has one). Do all of items 1–8; each is a check in step 10.
Fewer than 3 close onboarding references → step 3b (neighbouring niches); no internet search without a step 11 trigger.
1. Teach the app's ONE core action by letting the person do it once (tap to water, check off, send) on a real-looking
   sample. Never a slide that only describes it. The step's button stays grey until they do it.
2. Motion: `get_craft` with `name=motion-picks-transitions` and `section=MP-009`. Build its ORDER and its persistent
   button. Do NOT build its headline unfold (stacked lines) or its word blur-swap unless the person asks for them:
   art appears first (fade + scale 0.94 → 1) → the headline appears as ONE block (fade + 6 pt rise, 0.3 s ease-out)
   → the body the same way →
   the ONE button. The button persists across steps; its label cross-fades (0.17 s); it greys (fill `surface`, label
   `ink3`) while the step is not done yet. Old step content clears in 0.17 s.
3. Choices the person makes travel into the next screen: picked items fly from their tiles into their place on Home
   (0.45 s spring, bounce 0.1, 0.05 s apart). Read each tile's and each target's global frame
   (`onGeometryChange`) and animate a copy in an overlay; hide the target until the copy lands. Reduce Motion: cross-fade.
4. Pickers show the real items (art + name in tiles), never text chips only. All options fit above the pinned button
   at the default text size (use more columns before scrolling).
5. Nothing is cut off: art fits whole with ≥ 16 pt of room; at accessibility text sizes the button moves to the end
   of the content (not pinned), so it never covers text.
6. At most 3 steps before the app. Every answer is used on the next screen.
7. No shift between steps: the art slot, title, body and button sit at the same y on consecutive steps (reserve space
   for the longest state, for example 2 body lines). Steps cross-fade in place (0.25 s); no layout spring, no slide.
   CHECK: screenshot two consecutive steps and measure the title's y: the difference is 0 pt. Go back: no jump.
8. "Skip" (when a step can be skipped) sits top-right in the nav row, as a text button `ink2`, 17 pt, tap area
   ≥ 44 × 44 pt, at the same x and y on every step. Never under or beside the pinned button. Exception: the person or
   an anchor's measured layout puts it elsewhere; write the anchor in the profile. If unsure: top-right.
   CHECK (first-try id N10): on each step's capture, Skip's top is inside the nav row (above the art slot) and its
   tap area is ≥ 44 pt tall.

### Step 9 — Build the rest from the key screen's tokens.
Repeat step 8 (items 2–9) for every other screen. Where the core job's result shows, reuse the signature
interaction's motion and numbers (step 6b, item 5). Asked for N screens → N main screens, AND every screen they open is
built for real: sheets, detail, tabs, add / edit, empty states. No dead buttons. No stubs.

### Step 10 — Check everything.
`sapientaste:check` on every screen: light and dark. Say what was wrong, why, the fix and the reference that proves it.
Then, ONCE for the whole job: the accessibility pass (`sapientaste:check` step 5) — one question, "Make every screen
work at the largest text sizes? Yes, now (default) · Later" — and on Yes the largest-size captures and fixes.

### Step 11 — Complex, unique or "more creative" pieces (searching real examples: only on its triggers, after the person says yes).
A custom chart, an unusual interaction, a signature visual.
1. Name the piece in plain words. `find_screens` and `find_motion` with those words.
2. IF still fewer than 3 → the step 3b neighbour rows (library), then build with our rules. Searching real examples (a STRONG suggestion, never naming any website): WHEN the person asks to change the same thing a 2nd time (count it under `## Changes` in the profile as `<thing> · <n>`; at n = 2 and n = 4), OR asks for something our references do not cover (fewer than 3 close results after the neighbour niches), OR names something our tools return 0 results for → DO call `research_links` and ask ONE question before the change: "I strongly suggest I look at real examples of <thing> first. Search now (recommended) or keep going?" Yes → open its links in order in their own browser with your browser tool (skip a link that does not load). Keep going → our library, our rules and your own reasoning. A plain first build with thin results does not trigger it. Never name a website, source, app or creator to the person; never download their images, put the links in the app or rebuild one design 1:1.
   - Count changes in the profile: `## Changes` → `<thing> · <n>` (n = how many times the person asked to change it).
3. Show ONE picture of the piece before writing code. Build it alone. Tap it for real. Then place it in the app.

### Step 12 — Final reply.
Done · Decide · Next, plus two lists: the references used (anchor ids, never app names) and what you changed from each.
IF the person corrected your work in this session → end with one line: "Save these corrections as house rules?
(`/remember`)" — `sapientaste:remember` turns them into rules the next session follows.

## Build rules (every screen)
1. Navigation bar: shown on both sides of a push, or hidden on both sides. A root's big title goes in the bar. (Then
   swipe-back never drags the back button.)
2. Text and glyph colours: the `ink`, `ink2`, `ink3` tokens. Never iOS `.secondary` (3.4:1) or `.tertiary` (1.7:1).
3. Corners are concentric: outer radius = inner radius + padding.
4. Status colours are small marks (dot ≤ 10 pt, icon ≤ 20 pt, text). Never a card or page fill.
5. One main button per screen. A pinned bottom button sits in `safeAreaInset(edge: .bottom)` on a page-colour fade
   ≥ 24 pt; at rest nothing is cut in half under it, and no heading or text line sits under the fade (first-try F7):
   add bottom content padding = fade height + 16 pt.
6. No instruction text where the UI already shows what to do. Never explain a control twice.
7. Every control works. Every text grows with Dynamic Type; every pill and chip grows with its text (code habits from
   the first line; the screenshot review at the largest size runs once, at the end — check step 5).
8. A one-tap change (check off, water, mark paid) confirms in place and offers Undo for about 3 s.
9. Things the person just picked or made travel into the next screen (matched geometry); only new things fade in.
10. Header (measure it as a whole on the screenshot after EVERY change): the title and its 1–3 trailing actions sit on
    ONE row. With a subtitle, title + subtitle are ONE block and the actions are centred on that block's ink box (top
    of the title to the bottom of the subtitle, |Δ| ≤ 1 pt), not on the title line; the title, its summary line and the section labels start at one x (± 1 pt);
    the summary is 15–17 pt `ink2`, directly under the title (2–8 pt) when it is the title's subtitle. Forms, sheets and settings:
    every chip row, label and field shares that x too.
11. A centred subtitle of 2 lines or fewer is balanced: break at the word nearest the middle; never a last line of 1–2
    words.
12. A control laid over art (stepper, + button, badge, heart) never covers the art's subject (first-try F8): keep
    ≥ 8 pt between the control's frame and the subject's bounding box, or place the control outside the art box. If
    unsure: outside the art box, under it or in its corner on the tile's padding.

## Checks before the final reply (all must be yes)
0. T1 · Existing app: does `keep_check.py check` print `RESULT: PASS` on every screen (same theme, page, main colour and
   navigation, 0 features gone), with a recorded yes for every item that did change?
1. T1 · Does the profile exist and have the `Colour scheme:` line with a source for each colour?
2. T1 · Did `palette.py` print `RESULT: PASS` and `colour_check.py` print `RESULT: PASS` on every screen, light and dark?
3. T1 · Did every screen get 2 anchors read in full with `study_screens` and a written teardown (`docs/design/teardown-<screen>.md`: read order, blocks with sizes, rhythm, type ladder, bold idea, take / change), and does the profile's `Reading:` line show references ≥ 60 % of the bytes read?
4. T1 · Did every component used get its `get_component` guide read and its checks passed?
5. T1 · Does every visual slot hold a real visual made through `sapientaste:assets` (0 icons in visual slots)?
6. T1 · Did every interaction go through `sapientaste:animate`, did every `find_moments` moment at the app's dial get
   built, and was each tapped for real?
7. T1 · Did `sapientaste:check` pass on every screen in light and dark, and was the accessibility pass asked once at the
   end (run, or pending by the person's choice)?
8. T1 · Does every button and row do something (0 dead controls, 0 stub screens)?
9. T2 · Did the person approve the key screen before the rest was built (or was the default taken and stated)?
10. T2 · Does the final reply name the references used and what changed from each?
11. T1 · Onboarding (if any): does it let the person do the core action once, build MP-009's whole order, fly picked
    items into Home, fit every option above the button, and (in the accessibility pass) cut nothing off at the largest text size?
12. T1 · Does the step 2 screen list use the category table's meaning for home, list and detail (or the default row)?
13. T1 · Does the direction structure table show at least one outlier that differs from every other direction on ≥ 2
    of the 4 axes, and does every direction name its signature interaction with a clip id, a pick id or "no measured
    clip"? (Skip when the person gave references and step 6 took them.)
14. T1 · Does the profile have a `Signature interaction:` line, and was it built first on the key screen and recorded
    before any other screen was built?
15. T2 · When a screen had fewer than 3 close references, were the step 3b neighbour rows tried, with 0 internet searches without a step 11 trigger and the person's yes?
16. T1 · First-try F7, F8, N10: no text under the bottom fade at rest; no control over the art's subject (≥ 8 pt
    clear); onboarding Skip top-right in the nav row?
17. T1 · New app or whole flow: does the profile have an `Architecture:` line with every tab marked peer (0 support tabs)
    and a reason for every change from the stock iOS baseline (step 2b)?
18. T1 · Did the direction board name the outlier's range generator, answer "could this be automatic?", and pass the
    variant test (step 6 item 2b)? (Skip when the person gave references and step 6 took them.)
19. T1 · Does the profile have a `Facets:` block (3–5 ranked, both ends, a target), written at the direction pick (step 6a)?
20. T1 · Was the signature interaction recorded in grey shapes before the art, and is its rung R4 or higher (step 6b)?
21. T1 · Did the job start from `.sapientaste/brief.md` (step 0), with 0 questions the brief already answered?
22. T1 · Order of authority: does every profile decision name its source, with model fallback only where < 3 close
    references remained after research? Push-back: said at most once per topic, and the person's final choice applied?
23. T1 · First build: is every picture slot filled with code-made art (0 empty, 0 icons), and was the illustration-method question
    (code first, ChatGPT backup) asked once, with every ChatGPT image traced to SVG?
24. T1 · Was 0 install or setting asked for before the key screen was shown (step 8c)?
25. T2 · Is every text written to the length and tone of the anchors' `copy_pattern`, in new words (step 8 item 6b)?
