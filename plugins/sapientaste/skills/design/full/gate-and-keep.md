# The gate before showing a screen, and the Keep list of an existing app

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

## Gate (every model, every screen, T1 — do this even if you skim the rest)
1. Before showing ANY screen: call the MCP tool `check_screen` with every visible string in reading order (`texts`),
   the tappable labels (`buttons`), the hex colours (`colours`), the `anchor` you studied and built from, the `sketch`
   you showed first, the `palette_primary` you ran palette.py with, and `gaps` in pt (`headline_to_subtitle`,
   `subtitle_to_next`). Missing anchor / sketch / palette = FAIL.
2. FAIL → fix in the current code (delete words first), call it again. Never show a screen until it says PASS.
3. iOS app: capture the running screen in the Simulator, then run `python3 $S/capture_check.py <capture.png> --type <screen|success|empty|onboarding>`
   (ghost shapes left at low opacity, dead space over 140 pt / 240 pt on success, clipped edges, a tab bar's line touching or
   squeezing an icon or the round middle button). Run it on EVERY tab, in each mode the app has. FAIL → fix, capture again.
4. The method, every time: sketch the direction first (one picture; asked for ideas = every idea drawn in it) → build → run in the Simulator with real taps and
   drags (XcodeBuildMCP in Codex, the simulator tool in Claude) → check_screen + capture_check → only then show.
5. Every drag / swipe / flick: build it from `get_craft gestures` section "Drag to commit" (finger 1:1, release spring
   seeded with the finger's speed, commit on 0.5 of travel or a > 450 pt/s flick, grab mid-glide with no jump), then run
   its 3-touch feel test in the Simulator: half-drag release glides back (≤ 12 pt per frame), short flick commits, re-grab
   doesn't jump. Never position a draggable from @GestureState.

6. An app that already exists keeps its brand and its features. Pass `app_status: "existing"` and `keep` (theme, page,
   primary, colours, features, does) and `works` to `check_screen`, and run `python3 $S/keep_check.py check --screen <name> --has "<every
   feature=where it is on the capture>" --capture <capture.png> --label "<name>=#TEXT on #FILL"` in each mode the app has, with
   `--tried "<control>=<before.png>><after.png>"` for each control: tap it in the running app, one capture before, one after. FAIL → put it back, or ask the question it prints. Never explain it away.

## The Keep list (T1, every step; the brief's step 1b writes it)
WHEN the app already exists (`.sapientaste/keep.json` says `existing`) → DO:
1. Keep its theme (light or dark), page, surfaces, main colour, meaning colours (buy / sell, up / down, status), font, logo
   and navigation exactly. Every number in this skill about white pages, pure neutrals, one primary or the never-list is
   for NEW apps and for things you add; it never changes a colour the app already has.
2. Keep every feature of the screen. The calm budget (step 8) orders and groups features: a tool may move into a sheet,
   a menu or a second row only after the person says yes to that move. It never deletes one.
   Every control still DOES its line on the list: the button that hid a row still hides it, the button
   that opened a sheet still opens it. A button drawn with an empty action, or one that only changes its own icon, is a removed feature. No line says what
   it does → ask (Q-G), never draw it dead.
3. WANT to change an item on the list? ASK FIRST, one item, with their value and yours: "Your page is dark navy #171A26.
   Keep it (recommended), or change it to white?" No answer = keep. A yes → `keep_check.py allow <item> --to … --words "…"`.
4. What you DO improve without asking: hierarchy, spacing, alignment, type sizes, contrast of text, tap areas, states,
   motion, and how the features are grouped inside the screen.
CHECK (T1): `keep_check.py check` prints `RESULT: PASS` on every screen of the job.
