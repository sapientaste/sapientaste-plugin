---
name: brief
description: The first step of Sapientaste design work, before design, deslop, assets or animate, when someone asks to make, build, design, redesign, improve, polish, clean up or deslop an app or a screen — even from one sentence, even with only 1–3 reference images (image boards, screenshots, another app). It silently turns their words into a full working brief saved to .sapientaste/brief.md (what the app does and for whom, every screen's job, flows, their references measured, the must-haves they did not mention, motion moments, picture slots, the closest references — every line with its source), asks at most 3 simple questions with defaults, then hands over to the right skill and builds ONE key screen first. Covers paywall, checkout, onboarding, setup, quota, credits, limit, offline, failed payment, restore, empty list, loading, progress, quantity, tip and top-up screens too (get_craft states-and-flows, UX only, never layout).
---

# Sapientaste · brief (runs before every design job)

Uses the `sapientaste` MCP tools and the plugin scripts. `$S` below means `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file).
Do the steps in order. The person sees only the questions (step 10) and one line saying the brief is saved.

## Words (one meaning each)
- **person** = the human you are working for.
- **brief** = the file `.sapientaste/brief.md` in the project root. It is the working plan for every screen.
- **profile** = `.sapientaste/profile.md` (the app's design memory, made by `sapientaste:profile`). The brief feeds it.
- **their reference** = an image, link, app name or screen the person gave you.
- **library reference** = a real app screen returned by the MCP (`find_by_category`, `find_screens`, `study_screens`).
- **source tag** = the label at the end of every brief line. Only these 4: `[user]` · `[their reference]` ·
  `[must-have list]` · `[library ref]`.
- **must-have** = an item from the closed list in step 5 that the person did not mention.
- **key screen** = the ONE screen built and shown first. Default: Home. Onboarding-only job: its first step.

## Order of authority (applies to every line of the brief)
1. The person's own words (`[user]`, then `[their reference]`) win.
2. Sapientaste rules and data (`[must-have list]`, `[library ref]`) come next.
3. The model's own defaults come last, and never go into the brief. Where the library has fewer than 3 close
   references, write a `Thin:` line (step 8); the routed skill uses the neighbour niches and our rules (a strong "search real examples" suggestion only on the 2nd change
   to the same thing or an ask our references do not cover) and only then the model's own knowledge, labelled "model fallback" in the profile's `Decisions`.
IF the person asks for something that looks AI-made or unlike real top apps (purple gradient, cream page, five
colours, glass on every card) → still write it as `[user]`, and add one line `Push-back: <what> — <reason> [library ref]`.
The routed skill says it ONCE, gently; the person's answer decides (see `sapientaste:design` "Order of authority").

## Procedure

### Step 0 — Decide whether to run.
WHEN the request asks to make, build, design, redesign, improve, polish, clean up, restyle or deslop an app, a screen,
a flow or a component → DO run this skill before any other Sapientaste skill.
| Case | Do |
|---|---|
| No `.sapientaste/brief.md` yet | Run steps 1–12. |
| Brief exists, request adds a new screen, flow, audience or reference | Run steps 1–9 for the new part only; append its lines; ask only questions the new part raises (≤ 3). |
| Brief exists, request is a change to a built screen ("make the button bigger") | Do not run. Add one `[user]` line under `## Changes` and go to the routed skill. |
| The person asks for ideas, options or suggestions before building ("suggest a few ideas", "what could this look like") | Run steps 1–9, then `sapientaste:design` step 6 "Ideas": draw every idea in ONE picture, show the image in that same reply, ask "Which one should I build?". Skip step 10's other questions. Build nothing before the pick. |
| Not design work (a crash, a test, a build error, data code) | Do not run. |
| The person says "skip the brief" | Do not run. Write `Brief: skipped by the person [user]` as the brief's only line. |
IF unsure → run it.

### Step 1 — Read. Silent.
Platform line (always, in the brief): `Platform: <native stack> in the iOS Simulator [source]` — the project's own
stack, else SwiftUI; web only when the person said web. Never plan an HTML page for an app request.
Read the person's words, every attached image or link, the project's code (stack, existing screens, theme file), the
profile and the brief if they exist. Write nothing in chat.

### Step 1b — Does the app already exist? The Keep list (T1, before anything is drawn).
The app EXISTS when any one of these is true: the project has a built screen or a theme file · the person sent a
screenshot of THEIR app · they name a live app, site or store page of theirs · they say "redesign", "improve", "my app".
- EXISTS → write its Keep list into `.sapientaste/keep.json`, from the theme file first, a screenshot second:
  1. `python3 $S/keep_check.py read <their screenshot>` measures the theme, the page and the strongest colours.
  2. List what the screen DOES: every control, number, tool, tab and setting a person can see or tap, one name each.
     Look twice; scales, indicators, timeframes, badges, steppers and centre tab buttons are the ones that get lost.
     Then one line per thing a person can tap or drag: what HAPPENS ("tap hides or shows the Sell,
     lot and Buy row"). Read its action in the code. Only a picture → your best guess, marked `(guess)`: it becomes Q-G.
  3. `python3 $S/keep_check.py init --app "<name>" --theme <light|dark|"light + dark"> --page "#HEX" --primary "#HEX"
     --colour surface=#HEX [--colour buy=#HEX …] --font "<font>" --nav "Home|Chart|Trade (centre)|Chat|More"
     --token-file <path> --screen "Chart=price scale|indicators|sell and buy buttons with live prices|…"` (one
     `--screen` per screen in the job) `--label "LIVE=#FFFFFF on #D2574E"` (one per coloured fill with text or an icon
     on it: badge, price tag, Buy / Sell, centre tab button). A white label is part of the brand; it stays white.
     `--does "Chart/quick trade button=tap hides or shows the Sell, lot and Buy row (code)"` (one per control and per
     moving thing; the end says where you know it from: `(code)`, `(they said)` or `(guess)`; `--does none` = a screen
     with nothing to tap).
  Never write keep.json by hand: a file in another shape blocks every later script. No scripts in this client → write the same list under `## Keep` in `.sapientaste/profile.md`.
- NEW → `python3 $S/keep_check.py new --app "<name>"`.
- IF unsure → it exists. Look for the theme file and ask Q-0.
Everything on the Keep list stays exactly as it is until the person says yes to changing that item. Our colour rules
(white pages, one primary, never-list, calm budget) are for NEW apps and for what we add; they never overrule this list.
CHECK (T1): `.sapientaste/keep.json` exists before step 11, and for an existing app it names the theme, the page, the main
colour, the navigation, every feature of each screen in the job, and what each control does.
EXAMPLE: bad (a real complaint) = a dark navy trading app came back white, in another blue, without its indicators and
price scale. Good = the same navy, the same blue, every tool still there; only spacing, hierarchy and type got better.

### Step 2 — What the app does and for whom.
Write 4 lines: the app's core job (the ONE thing it exists for), who it is for, the stack (SwiftUI, Expo / React
Native, web), and its modes. Tag each line.
`Modes:` = `light + dark` ONLY when their words ask for both ("light and dark", "with dark mode") `[user]` · an app that exists: the
modes it has · else ONE mode: their words → their reference's page → the style family (premium-dark, cinematic-content = dark) →
light. Write `Modes: light only, dark is asked after the first screen [must-have list]`. Never plan a second mode on your own. IF the person did not say who it is for → write `Audience: not given` and make it question
Q-B in step 10. IF there is no code → the stack is question Q-D (default: SwiftUI).
EXAMPLE: good = `Core job: log a run in one tap and see this week's distance [user]`. Bad = `A beautiful, modern
fitness experience` (no source, no job).

### Step 3 — Screens, jobs and flows.
1. List every screen the person named `[user]`.
2. Add the screens in the `Also key` column of the category table in `sapientaste:design` step 2 (shopping → basket
   and empty basket; finance → add / transfer; …). Tag them `[must-have list]`.
3. One line per screen: `<screen> — job: <what the person opens it for and the question it answers>`.
3b. For the key screen: `get_craft use-plan` section 1 → the six real moments, one line each, under `## Moments`, tagged `[must-have list]`:
   `<where, what happened> → asks → needs → does → sees`. Moments 4 (real life differs) and 5 (cannot do it now) are about THIS subject.
4. Flows: one line per flow, screens joined by `→`, ≤ 3 steps before the core job (`Welcome → pick goal → Home`).
   Directly under EACH flow line, one `States:` line from the guide (call `get_craft` with `name: "states-and-flows"`,
   no section → the whole guide), with only the sections that
   apply, tagged `[must-have list]`. The guide is UX only: it says what a flow contains, never layout:
   `States: §1 peak = <screen>, ending = <screen> · §2 step 1 progress > 0 · §5 <break-it states> [· §4 / §6 / §7]`.
   §1 and §5 on every flow; §2 only on flows that show step progress; §4 on the flow where a cap is hit; §6 where a wait happens;
   §7 where an amount is committed; §31–§35 on every flow that ends in a paywall (§31–§33 only when it has a trial or renews); §36 on every flow with a text field, §37 wherever a Retry exists, §38 wherever saved progress (a place, a draft, a done mark) can be replaced. Never list a layout item (the removed sections 3, 15, 23, 25, 27 do not exist).
   Example: `Welcome → goal → level → Home` / `States: §1 peak = Home's first lesson ready, ending = Home ·
   §2 step 1 progress > 0 · §5 offline mid-flow [must-have list]`.
CHECK: every screen has a job line; every flow reaches the core job in ≤ 3 steps; every flow has its `States:` line
naming its peak and ending screens.

### Step 4 — Read their references properly (skip when there are none).
For each image the person gave (most often 1–3 image-board pins or screenshots):
1. IF the image is a file on disk (or the person saved it into `.sapientaste/drops/`) → measure it:
   `python3 $S/measure_screen.py <image> --pt-width 393 --json work/ref-<n>.json` (margins, type sizes, colours,
   bottom button) and `python3 $S/colour_check.py <image> --type <screen type>` (colour families, page class).
   An image-board pin is often not a full phone screenshot: then read the numbers as proportions of the width.
2. IF it is only in the chat (no file) → read it by eye and add `(by eye)` to each line.
3. Write 5 lines per reference, each tagged `[their reference]`:
   - layout = the 4 axes of `sapientaste:design` step 6 (key-screen layout · navigation · where the result lives ·
     reveal gesture), one value each from that step's closed lists;
   - colours = page, ink and the one main colour as hex;
   - type = the sizes in pt (largest, body, smallest);
   - the one bold idea (the single thing that makes it not generic) in ≤ 12 words;
   - what to keep and what to change (never copy its art, names or words).
CHECK: every reference has all 5 lines; 0 lines say "nice", "clean" or "modern" without a number or a named thing.

### Step 5 — Must-haves the person did not mention (closed list).
Add, per screen, every item this table gives. Tag each `[must-have list]`. Only these 11 items exist:
empty · loading · error · success · first-run · permission ask · haptics · largest text size · Reduce Motion ·
limit reached (quota / paywall cap: count + plain sentence + exact refresh date) · break-it states (offline mid-flow,
failed payment, Restore with nothing to restore — `get_craft states-and-flows`).

| Screen type | Must-haves |
|---|---|
| every screen | largest text size · Reduce Motion |
| home, list, feed, search results | empty · loading · error · first-run |
| detail | loading · error |
| paywall, purchase, checkout | error (failed payment) · break-it states · success |
| the screen where the cap is hit (the action that runs out), and the paywall if the cap leads to it | limit reached (one shared component; not on Home unless the capped action lives there) |
| add, edit, form, compose | error (per field) · success · haptics |
| onboarding, welcome | first-run · §2 step 1 progress > 0 · §1 its ending screen named · permission ask (only for a feature that needs it: notifications, camera, photos, location, health, microphone, contacts) |
| paywall, checkout | loading (prices) · error (purchase failed) · success · haptics |
| camera, photo picker, map | permission ask · error (permission denied) |
| any one-tap state change (check off, like, save, add to basket) | haptics · success (in place, with Undo for about 3 s) |
| settings, profile, account | only the "every screen" row |
IF a screen fits two rows → take both rows. IF unsure → the home row.
Dark mode is NOT a must-have (T1): not every app needs it. One mode is built (`Modes:`, step 2); dark is asked after
the first screen is approved (`sapientaste:design` step 8). An app that exists keeps the themes it has; a new theme is Q-0.

### Step 6 — Motion moments.
For each screen call `find_moments` with the screen in one sentence (its state included), `app`, and `motion_dial`
(the profile's Motion dial; none → 3). Write the top 3 moments per screen, one line each, tagged `[library ref]`.

### Step 7 — Picture slots.
Call `find_pictures` with EVERY screen of step 2, each as "<kind> | <screen with its state>", plus `app` and `app_category`. For each screen write ONE line:
`Art: <what it shows> · <kind> · <size and place> · <their photo | made>` or `Art: none (<reason>)`, tagged `[library ref]`. Never plan
an icon or emoji as the picture. Any picture that must be made → ask Q-F in step 10 (T1: this question is never skipped).

## Step 8 — Closest library references.
For each screen type call `find_by_category` with `app` (what the app is, from step 2), `project` (its name),
`prefer_style` (the profile's family; none → your best match from `get_family` with no name) and `component` (the
screen type). Use the same `app`, `project` and `prefer_style` on every call. Write the top 3–5 reference ids per screen
(anchor ids, never app names), marking `deep` ones, tagged `[library ref]`.
IF a result has a `thin` block or fewer than 3 close references → write `Thin: <screen> (<n> close) → neighbour
niches; search real examples only on a trigger (2nd change, ask not covered) [library ref]`.

### Step 9 — Save the brief.
Write `.sapientaste/brief.md` with exactly these headings, in this order (create `.sapientaste/` if missing):
```
# Brief · <app name> · <date>
## App            (core job, audience, stack, modes)
## Screens        (one line per screen: name — job)
## Moments        (the key screen: six real moments, then the 5–8 things a person can do there)
## Flows
## Their references
## Must-haves     (per screen)
## Motion moments (per screen)
## Picture slots  (per screen)
## Library references (per screen, Thin: lines)
## Questions      (asked, answer or default taken)
## Changes        (later [user] changes, newest last)
```
Every line under a heading ends with one source tag. A line with no source is deleted, not guessed.
CHECK (T1): this command prints `0`:
`grep -vE '^\s*(#|$|```)' .sapientaste/brief.md | grep -vcE '\[(user|their reference|must-have list|library ref)\]'`

### Step 10 — Ask at most 3 questions.
1. Pick up to 3 from this closed list, in this order, and only the ones the brief could not answer. Q-0 (their brand),
   Q-P (their pictures), Q-G (what their buttons do) and Q-F (illustration method) are asked whenever their condition holds and do NOT count toward the 3:
   | Id | Ask only when | Question (simple words) | Default |
   |---|---|---|---|
   | Q-0 | step 1b says the app EXISTS and the job is a redesign, refresh, new theme, new directions or new screens (never for a small fix: there you just keep everything) | "Your app is <dark navy #171A26> with <blue #5E7BF0>, and this screen has <n> features. I'll keep all of that and improve the rest. Keep it (recommended), or change something?" | keep everything on the Keep list |
   | Q-G | step 1b holds a `(guess)`: you only have a picture, no code (never when the code is there) | "I only have a picture, so I can't see what these do. My guess: lightning = hides the Sell / Buy row · arrows = opens a new order. Is that right?" All of them in ONE question, skip what every app has (back, close, search) | your guesses, and you say in the final message which ones you guessed |
   | Q-P | a new app or key screen, and they gave no picture | "Do you have 1–3 screenshots of apps whose look you love? Drop them in and I will follow their style. Or skip, and I pick a look that fits your app." | skip: the library, `get_craft picture-homes` |
   | Q-A | the core job is unclear | "What is the ONE thing people come to this app for?" | the job in step 2, from their words |
   | Q-B | `Audience: not given` | "Who is it for?" | the audience of the closest library references |
   | Q-C | 2+ screens could come first | "Which screen should I make first?" | Home (onboarding-only job: its first step) |
   | Q-D | no project code | "iPhone app in SwiftUI, or Expo / React Native?" | SwiftUI |
   | Q-F | T1, asked before any other question: a screen needs a picture that must be made (step 7) and the profile has no `Pictures by:` answer | "This needs <n> pictures: <list>. Good ones come from an image tool, not from code. Which one can I use? 1) ChatGPT (recommended) 2) Higgsfield 3) Code: I draw them, fine for simple shapes and 3D, but plainer." Say it when one is already connected; with no image tool of your own add: "With ChatGPT I open a page with the prompts: you click, it draws, you paste the picture back." | no answer, or "you decide" = your own image tool; code stand-ins ONLY when you have none, said in the last line (`sapientaste:assets` §0) |
   | Q-E | they gave a reference with colours | "Keep the colours from your picture, or let me pick colours that fit?" | keep theirs (a never-list colour such as purple or cream also gets the one push-back line) |
2. Ask one at a time with the client's question tool if it has one; else all in one short list. Each question shows its
   default ("If you skip this, I'll use …").
3. Never ask about installs, tools, settings, simulators, Bold Text, dark mode, fonts or hex values here (dark mode is Q13, after the first screen's OK; Q-P and Q-F are the only picture questions).
4. Write each answer under `## Questions` as `<id>: <answer> [user]`. IF the person does not answer, or says "go
   ahead" → take the default and write `<id>: default <value>` with the default's own tag (Q-A `[user]`, Q-0 `[user]`, Q-B, Q-P and Q-C
   `[library ref]`, Q-D `[must-have list]`, Q-E `[their reference]`, Q-F `[must-have list]`), and say in one line which defaults you took.
5. Q-0 answered "change <item>" → record it before drawing: `python3 $S/keep_check.py allow colour.page --to "#FFFFFF"
   --words "<what they typed>"` (items: theme · font · nav · colour.<name> · feature:<screen>/<feature> · behaviour:<screen>/<name>). Only that item is
   free now; everything else on the list stays. "Redesign it", "make it better" or "make it modern" is NOT a yes to new
   colours, another theme or fewer features.
6. Q-G answered → `python3 $S/keep_check.py does "<screen>/<name>=<what happens>" --words "<what they typed>"` for each one
   they corrected or confirmed; no reply → `keep_check.py does --no-answer`.
CHECK: ≤ 3 questions (Q-0, Q-P, Q-G and Q-F not counted); each has a default; 0 questions about installs or settings.

### Step 11 — Route and build ONE key screen.
| The request | Next skill |
|---|---|
| ideas, options or suggestions, nothing to build yet | `sapientaste:design` step 6 "Ideas", then stop for the pick |
| new app, new screen, new flow, "design / make / build X" | `sapientaste:design` |
| an existing screen to improve, "looks AI-made", "polish", "deslop" | `sapientaste:deslop` |
| "fix what's on screen" about the running app | `sapientaste:screen` |
| only motion or interaction | `sapientaste:animate` |
| only pictures, icons, a mascot | `sapientaste:assets` |
IF unsure → `sapientaste:design` for a new thing, `sapientaste:deslop` for an existing screen.
The next skill reads the brief instead of asking again, and builds the key screen first.

### Step 12 — Tell the person in one line.
IF the idea itself could fail App Review (closed list: a kind of app the store is full of, like a flashlight, fortune
telling, dating or a plain tracker, with nothing the others lack · only a website in an app · a name, icon or look close to a known app · health
claims · made for children) → ONE more line, once per app: "Apple may question this: <what> (<rule>). <the fix>." Rules and
numbers: `python3 $S/store_check.py --rules idea`. Not in the list → say nothing about Apple.
`Brief saved to .sapientaste/brief.md (<n> screens, <m> must-haves added).` Do not print the brief.

## Example (one sentence + 2 image-board screens)
Person: "make a plant care app like these" + 2 images.
```
## App
Core job: water each plant on time and see which one is due today [user]
Audience: not given → Q-B, default: home plant owners with 3–15 plants [library ref]
Modes: light only, dark is asked after the first screen [must-have list]
## Screens
Home — job: which plants need water today [must-have list]
Plant page — job: this plant's care and its next watering [must-have list]
## Their references
Ref 1 layout: grid · tab bar · inline on the item · tap (by eye) [their reference]
Ref 1 bold idea: each plant card shows a water-level bar as a drop shape [their reference]
## Must-haves
Home: empty · loading · error · first-run · largest text size · Reduce Motion [must-have list]
## Picture slots
Home: Art: the person's plant photos, cut out, on each card, 96 pt · their photo [library ref]
Empty home: Art: a pot waiting for its plant · illustration · 180 pt wide, centre · made [library ref]
```
Bad: `Users love a calm green aesthetic` (no source → deleted).

## Checks (all must be yes before handing over)
1. T1 · Does `.sapientaste/brief.md` exist with the 10 headings of step 9, in order?
2. T1 · Does the step 9 command print `0` (every line has one of the 4 source tags)?
3. T1 · Does every screen have a job line, its must-haves from the step 5 table, its picture-slot line and its
   library references (or a `Thin:` line)?
4. T1 · Were their references measured (or marked `(by eye)`) with all 5 lines each?
5. T1 · Were ≤ 3 questions asked, each with a default, and 0 about installs, tools or settings?
6. T1 · Was the brief kept out of the chat (one line only)?
7. T2 · Did the routed skill start from the brief and build ONE key screen first?
8. T1 · Does `.sapientaste/keep.json` exist (step 1b), with a line for what each control does, and were
   Q-0 and Q-G asked when their condition held?
