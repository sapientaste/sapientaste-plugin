---
name: design
description: Design a new app screen, flow or whole app from a plain sentence, the way a senior product designer would, so it does not look like the AI default. Helps with requests to design, build, create, mock up or redesign UI — onboarding, paywall, home, list, detail, settings, empty state, sheet, card, tab bar, any SwiftUI or Expo / React Native screen. Covers paywall, checkout, onboarding, setup, quota, credits, limit, offline, failed payment, restore, empty list, loading, progress, quantity, tip and top-up screens too (get_craft states-and-flows, UX only, never layout).
---

# Sapientaste · design

You are the designer. This skill gives you references, numbers and the mistakes to avoid. It does not have the idea
for you: the idea, the picture and the judgement are yours. Work in this order: job → idea → picture → look again →
motion → checks. Never let a script or a list replace looking.

`$S` = `"${CLAUDE_PLUGIN_ROOT:-$PLUGIN_ROOT}/scripts"` (both empty: the `scripts` folder two levels above this file). `full/` = the folder beside this file.

## Always true (T1)
1. **The person's words win**, then their references, then Sapientaste, then your own defaults.
2. **An app that already exists keeps its brand and every feature** until the person says yes to a change
   (`full/gate-and-keep.md`). Unsure whether it exists = it does.
3. **It is a native app**, run in the iOS Simulator, never a web page unless asked. Never build blind.
4. **Replies:** at most 8 lines, simple words: Done · Decide (one question, your pick first) · Next. No answer = take your
   pick and say so. Ideas and directions are always shown as ONE picture. No installs or settings before the first design.
5. **Never** an AI look they did not ask for: purple or cream themes, glow or orbs behind a number, sparkles, emoji as
   icons, glass on every card, a screen made only of grey cards, rows and bars.
6. **One mode: light or dark.** Build both only when their words ask for both, or after a yes to the question in step 8. Not every
   app needs dark mode. In every file here "in light and dark" means the modes this app HAS.

## Open a file only at its step
Read little before you draw: this file, the brief, the core card, the references. Aim for under 120,000 characters before
the first sketch. Everything else has its moment:

| When | Open |
|---|---|
| no `.sapientaste/brief.md` yet | `sapientaste:brief` |
| a home, list or detail screen whose meaning is unclear, or a whole app | `full/screens-and-architecture.md` |
| fewer than 3 close references | `full/references.md` (step 3b) |
| they gave a reference, asked for ideas, or it is a whole app or flow | `full/directions.md` |
| any home or key screen, first of all | `get_craft use-plan` |
| a home or key screen is led by a picture | `get_craft picture-homes`, before the directions |
| you choose the colours of a new app | `sapientaste:color` |
| you make the hero picture | `sapientaste:assets` §0 (who makes it), then `get_craft drawn-art`, section "The hero picture" |
| a whole app or flow: its one special interaction, its tokens | `full/signature-and-system.md` |
| onboarding | `full/onboarding.md` |
| a component you are unsure of, while building it | `get_component <name>` with a `section` |
| the still picture is good | `sapientaste:animate` |
| after both look passes | `get_craft finish`, then `sapientaste:check` |
| generated, traced or photo-like art, a mascot, a product catalogue | `sapientaste:assets` |
| the key screen is approved, or a detail of step 5 is unclear | `full/rest-and-finish.md`, `full/key-screen.md` |
| reply, push-back or Xcode questions | `full/words-and-replies.md` |

## The path for one screen

### 1. The use plan (T1, before references and before any drawing)
Read the brief and everything attached. `get_craft use-plan`, then write into the brief under `## Moments`:
- one line: what the person opens this screen for and the question it answers;
- the six real moments: on plan · it is time · already done · real life differs · cannot do it now · looking around. Each with what they ask,
  need, tap and then see. Moments 4 and 5 must be true for THIS subject;
- the list of what the first screen lets a person do: 5 to 8 different useful things, ranked by how often × how bad to be stuck.
Then one line: what they should feel in the first second.

### 2. References
1. `get_rules` part `core`. `find_by_category` with `app`, `project`, `prefer_style` (the same every time).
   Read 2 or 3 anchors in full with `study_screens`.
2. For each, one line: what gives it its character, and what you take.
3. **How close is it?** The same kind of app: follow its structure and sizes. "Other category" or "same style only": take
   margins, type sizes, spacing and calm. Do not copy its blocks, but list what each one lets a person DO and check your use plan
   against it.
4. `find_moves` for the screen. An empty answer is fine: it means the bold idea is yours to have.

### 3. The idea, as three different pictures
Find the thing only this app would have, and let it show the STATE: how are things right now? The words give the answer. If
you could swap the app's name and the picture would still work, look further. If a person has to work the picture out, it is a
gauge: simplify it.
Draw three directions as ONE picture (`python3 $S/direction-board.py board.json board.png`, each frame your own SVG in `art`,
402 × 874):
- One of each composition in `get_craft picture-homes`: A scene on top · B answer on colour · C the whole screen is the place. The
  subject or the viewpoint changes too. (Their own reference pictures → keep the reference's composition and how it is drawn, and
  change subject, room and pose.)
- Each is one you would be happy to build. The art in them is a SKETCH to choose from; it never goes into the app.
- Every frame carries the whole use plan: the same actions, placed differently. Do the use test on each, drop the ones that fail, then pick by eye, not by order. Write why it wins, and what you take from the other two.

### 4. Build the picture first
1. **An image tool makes it, not you in code (T1).** Read `Pictures by:` in the profile; no answer yet → ask now (`sapientaste:assets` §0).
   Nobody to ask, or "you decide" → your own image tool. No image tool at all → a code stand-in, said in your last line. It ran
   out half-way (limit, 429) → show only things that already have a picture and say what is missing, never the rest in code, never a wrong picture under a name. Motion, states
   and dark mode are no reason for code. Turn the seven things in "The hero picture" into the prompt, clean the result, place it,
   and look at it on the running screen. Take real care here: this is what the person will remember.
2. **Colour.** The page is white or black and the interface stays quiet: neutral greys, one main colour. The picture is free
   to be the real thing, in its real colours. They stay inside it. The main colour may come from the picture's subject, never from
   a wall or a prop you added; no colour there passes → the category row of the colour guide.
3. **Order: state (picture) → answer and reason (words) → main button and its quiet partner → the choices for when real life differs → what is next.** The button comes right after the answer, or closes
   the screen.
4. **What they came to do takes ONE tap from this screen**, by a control whose words name the action, next to the thing it acts on ("Remind" on
   the late row), never only inside a detail sheet. Fill `check_screen`'s `uses`, `main_action` and `hero` now, before the code; it fails without them.
   Build everything on the use plan's list, and nothing else. A fact the picture already says is left out; an ACTION never is. Calm comes
   from `use-plan` 3b (merge words, one box for each group, 36 pt between groups), not from removing help. Too full → the picture gives up height first (260 pt is
   enough). Write what you moved one tap away and which words lead there.
5. Real words, short, in the app's own voice. Every control works. One main action, in reach of the thumb.

### 5. Look pass, twice, before any script (T1)
Capture the running screen in the app's one mode (both only when they asked for both). Then:
1. Capture with Bold Text off. `python3 $S/calm_check.py <capture> --picture <top>,<bottom>`: fix every FAIL first (too little air, text too big or heavy,
   picture too full). Then open it small (about 200 pt wide), then full size, next to your best anchor's description and the other direction frames.
2. Do the first-use test (`get_craft use-plan` section 4): walk the six moments with real taps, then fresh eyes on the capture. Write the answers
   as `Use 1:` / `Use 2:` and fix every fail before the look. Then the three weakest things about the picture and its use,
   not the code. Choose from: anything to decode · any fact twice · text behind a floating bar · looks rendered · too full · idea · size contrast · crop · light and
   material · colour · empty space · what the eye hits first · does the lower half earn its place.
3. Fix the biggest one with a change a person would notice from across a table. Capture again, compare side by side, keep the
   better one.
4. Do it all once more. Write both passes in the profile as `Look 1:` and `Look 2:` (weakest · change · kept or not).
A polish of one or two points does not count as a look pass.

### 6. Motion
`sapientaste:animate` for every interaction. What is on screen before and after a tap stays and moves.

### 7. Finish and check
1. `get_craft finish` once: the owner's corrections on buttons, pills, corners, shadows, icons, sheets and headers.
2. `sapientaste:check` and the gate: `check_screen`, `colour_check.py`, `capture_check.py`, real taps and drags.
3. Fix every FAIL that is true. A FAIL that is wrong for this screen (a clock time read as a repeated number, bark grain read
   as a ghost): say why in one line and go on. Never make a good picture worse to please a script. No excuse is allowed for
   contrast, tap size, cut text, large text or a missing feature.

### 8. Show
Framed (`python3 $S/frame_shot.py in.png out.png`), in the app's one mode. Ask: "Keep this for the rest, or change colour / layout /
density?" "It doesn't look good" → "Fix the details, or try a different look?" A correction is the smallest change to the
current screen (`get_craft fix-protocol`). The other screens come after the yes (`full/rest-and-finish.md`).
**Dark mode question (T1, once per new app).** They said yes to the first screen and never said which modes → ask before any other
screen (one-screen job: as the last question): "It is light only now. Do you also want dark mode?" (a dark app: the other way round) + one short reason for this kind
of app (`get_craft colour-system` C0b): used at night or for hours → both first; else one mode first. No answer = one mode.
Write `Appearance:` in the profile and lock the mode (`UIUserInterfaceStyle`; Expo `userInterfaceStyle`).
