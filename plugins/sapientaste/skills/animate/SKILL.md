---
name: animate
description: Add or fix animation and interaction so an app feels native — press feedback, toggles, checkmarks, sheets, transitions, loading, pull-to-refresh, swipes, drags, haptics, onboarding motion — using timings and springs that feel right on a phone. Helps whenever a screen has something the person taps, drags or waits for, when animation, transition, spring, gesture or haptics come up, and for every interaction built by the design or deslop skills. Command /animate (also /animation or /motion).
---

# Sapientaste · animate

Uses the `sapientaste` MCP tools. Do the steps in order for every interaction on the screen.
IF the person asked to make or improve an app or screen and `.sapientaste/brief.md` does not exist → run
`sapientaste:brief` first; then read the brief's `## Motion moments` for this screen before step 1.

## Words
- **interaction** = one thing that moves because the person did something (tap, drag, wait) or because the screen changed.
- **pick** = one of the hand-picked, frame-by-frame measured animations in `get_craft motion-picks` (ids `MP-001` …).
- **Motion dial** = the number 1–5 in `.sapientaste/profile.md` (1 = almost none, 5 = expressive). If the profile has no
  dial: use 3.

## Gate (every model, every gesture, T1)
1. Every drag / swipe / flick: build it from `get_craft gestures` section "Drag to commit" (finger 1:1, release spring
   seeded with the finger's speed, commit on 0.5 of travel or a > 450 pt/s flick, grab mid-glide with no jump), then run
   its 3-touch feel test in the Simulator: half-drag release glides back (≤ 12 pt per frame), short flick commits, re-grab
   doesn't jump. Never position a draggable from @GestureState.
2. Nothing shifts after it stops. Whatever carries words, an icon or a picture to a new place (a label, a card, a row,
   a sheet, the rows an opening card pushes) gets a spring with NO bounce: `.spring(duration: 0.3–0.4, bounce: 0)` or
   `.smooth` (at most bounce 0.08). Never `.snappy`, `.bouncy`, `.spring()` without numbers or a dampingFraction of
   0.8–0.95 there: damping 0.86 on a 118 pt way goes 0.59 pt past its place and creeps back for 250 ms, which the eye
   reads as a shift, not as a bounce. A spring from `find_motion` keeps its response and gets damping 1. A bounce is
   only for a thing that grows about its own middle (a check, a badge, a dot). Then record the interaction and run
   `python3 $S/rest_check.py --video <clip>.mp4 --from <tap s> --to <rest s>` → `RESULT: PASS`.

## Procedure

### Step 1 — Read the Motion dial.
| Dial | Bounce | What moves | Idle motion (sway, float, breathe) |
|---|---|---|---|
| 1 | none: every spring uses damping 1.0 | press feedback and cross-fades only | none |
| 2 | none: damping 1.0 | press feedback, plus one hero motion on first-run screens (welcome, onboarding, success) | none |
| 3 | only on confirmations (check off, success); use the spring `find_motion` returns | one hero motion per key screen | on hero screens only |
| 4 | on entrances and confirmations; use the measured spring | one hero motion per screen | on hero and empty screens |
| 5 | the pick's full choreography | one hero motion per screen plus staggered entrances (≤ 3 items) | wherever there is art |

Spring values always come from `find_motion` or from the pick (steps 3–4). Never invent a spring.

### Step 2 — List the interactions (find the moments first).
1. `find_moments` with the screen in one plain sentence, its state included ("AI chat while the answer is streaming"),
   plus `app` and `motion_dial`. Do this for EVERY screen you build or change, even when nobody asked for animation:
   it returns the moments a designer would animate on that screen type, each with what good looks like, 2 measured
   clips and any pattern cards. Moments marked `skip` are above this app's dial; leave them.
2. For a moment with a pattern card → `get_pattern` `id`, rebuild it in THIS app's colours, shapes and words (the card
   says how), and keep its timing rules. Never take the source app's hue or art.
3. IF `find_moments` or `get_pattern` is not in your tool list (the session opened before they shipped) → use `run`
   with `{tool, args}`, or `get_craft` name `moments` / `patterns` (same answers).
4. Add anything the person asked for that the map did not list.
One line each in your list: what moves · what triggers it · what it confirms. Example: "tapping a habit checks it off
for today".
IF the profile has a `Signature interaction:` line → list it FIRST, mark it "signature", and make it the key screen's
one hero motion. Build and record it before the other interactions (`sapientaste:design` step 6b). It uses the clip or
pick id written in that line; the same motion and numbers repeat wherever the core job's result shows.

### Step 3 — Look for a pick first.
1. `get_craft motion-picks` → the when-to-use table (screen · moment → pick).
2. IF the moment is in the table → read that pick: `get_craft` with `name=motion-picks-<category>` and
   `section=<its id, for example MP-005>`. Use its timings, choreography, guidelines and recipe. Each pick also says
   when NOT to use it and its limit for frequent actions.
3. ELSE continue with step 4.

### Step 4 — Find measured motion for the rest.
1. `find_motion` with the line from step 2 → measured clips with trigger, timing, curve and the matching SwiftUI spring.
   (`find_motion` with no query returns the motion guidelines.)
2. `find_by_category` with `motion=<type>` → 10–15 interactions that fit this kind of app.
3. `get_craft` `motion`. IF anything is dragged, swiped or flicked → also `get_craft` `gestures`.
4. IF `find_motion` returns fewer than 3 close clips → build from the closest clips, the motion picks and the motion
   rules. Searching real examples (a STRONG suggestion, never naming any website): WHEN the person asks to change the same thing a 2nd time (count it under `## Changes` in the profile as `<thing> · <n>`; at n = 2 and n = 4), OR asks for something our references do not cover (fewer than 3 close results after the neighbour niches), OR names something our tools return 0 results for → DO call `research_links` and ask ONE question before the change: "I strongly suggest I look at real examples of <thing> first. Search now (recommended) or keep going?" Yes → open its links in order in their own browser with your browser tool (skip a link that does not load). Keep going → our library, our rules and your own reasoning. A plain first build with thin results does not trigger it. Never name a website, source, app or creator to the person; never download their images, put the links in the app or rebuild one design 1:1.

### Step 5 — Write the haptic map into the profile (before building).
One row per event. Outcomes only.

| Outcome | Haptic (SwiftUI `.sensoryFeedback`) |
|---|---|
| A choice changes (chip, segment, picker, page) | `.selection` |
| Something is picked up (long-press lift) | `.impact(flexibility: .soft, intensity: 0.7)` |
| A dragged item passes a slot or crosses a threshold | `.selection`, once per slot |
| Something lands somewhere new (drop, snap, dismiss) | `.impact(flexibility: .solid, intensity: 0.6)` |
| A task completes (saved, checked off, sent) | `.success` |
| A risky action is about to happen | `.warning` |
| An action fails | `.error` |
| Plain navigation (push, back, open a sheet), or a cancel that changed nothing | none |

Never put a haptic inside a shared button style (it fires on every tap and doubles up). One haptic per event.

### Step 6 — Build with these rules.
1. Press feedback on every tappable thing, and NO ICON MOVES (T1). A lone sign in the middle of a round button < 65 pt scales
   0.97. Everything else (row, card, tab, chip, pill, wide button, an icon beside words) keeps its size and pales to 75 %: a
   shrink pulls its icons inwards and lets them slide back. Paste `PressLook` from `get_craft steady-layout`, one style for all.
2. While a finger is down, the element follows it 1:1. On release, a spring seeded with the finger's velocity finishes
   the move. Commit on distance OR velocity.
3. Every animation can be interrupted by a new touch.
4. Never animate in from scale 0. Start at 0.9 or more, with opacity.
5. Exits are shorter than entrances.
6. Every move decelerates into its stop. No linear or ease-in curves for UI motion; use the measured spring.
7. A container and its contents move as one. A new surface grows from the thing that was tapped (about 0.3 s, no
   bounce on frequent actions).
8. Everything starts on the tap: new text and buttons come in as one block while the art is still moving (about
   60–130 ms after it starts), never after it lands. Waiting for a landing is only for story moments (logo film, splash,
   a reward's last beat). What exists before and after stays ONE view and moves (`get_craft motion-picks`, section Smooth
   flow). At most 3 staggered items move in one frame. WHEN 2+ elements move on
   one event (screen or sheet arrives with content, a list loads, an item leaves and neighbours close up) → run
   `sapientaste:stage` for that moment (one hero, uneven gaps from measured clips, one entrance per container).
9. One hero motion per screen. Everything else on that screen: short fades, no bounce.
10. No playful motion on destructive or error paths (delete, failed payment).
11. Reduce Motion: replace movement with a cross-fade; idle motion stops.
12. Steps of one flow change with a cross-fade in place. Elements that exist on both steps do not move (same y, same
    size). Never animate layout height with a spring during a step change.
14. Text enters as ONE block: opacity 0 → 1 with a rise of ≤ 6 pt, 0.25–0.35 s ease-out. No per-line, per-word or
    per-letter motion, no stacked-line unfold, no blur roll, unless the person asks for that effect by name.
13. No frame may show overlapping or ghost text (text stacked on text, or text at under 20 % opacity for more than
    0.1 s).

#### Things that travel or idle
15. Travel on an arc. WHEN an element moves to a new place on screen (flies into a basket, card to a stack, sticker to
    a slot) → X moves on one track and Y lifts on its own track (`keyframeAnimator`, one `KeyframeTrack` per axis), so
    the path curves up and lands. Scale up slightly and grow the shadow (level 1 → level 2) at the peak, back down on
    landing. Arc height, peak position and peak scale: take them from the `find_motion` clip; value: measure in our
    library (TODO). IF unsure → a straight move with the measured spring (no invented arc).
16. Idle loops come from a sine of time, not keyframes. Float, breathe, sway and custom loaders: `TimelineView(.animation)`
    → `t = date.timeIntervalSinceReferenceDate` → `sin(2π · t / period + phase)` mapped onto offset, scale or opacity.
    Rows of dots or bars: phase offset by index. Layer 2–3 floats with different periods (never whole multiples of each
    other, so the sum does not visibly repeat). Periods and amplitudes: from `find_motion`; value: measure in our
    library (TODO). The step 1 dial table still decides IF there is idle motion; loops stop off screen and with Reduce Motion.
17. Trace path (DEBUG only). For anything that travels or idles, draw the last 60 positions of its centre as a thin
    line in a `#if DEBUG` overlay and screenshot it: one frame shows the whole path. PASS = 0 sharp corners except at a
    planned contact (a landing, a bounce). Remove nothing by hand: the `#if DEBUG` gate keeps it out of Release.

#### Fades and cross-fades
18. Cross-fades never dip. WHEN two images or views swap in place (photo carousel, album art, onboarding hero) → put
    both in one `ZStack` with `.compositingGroup()` and give the incoming one `.blendMode(.plusLighter)`, OR keep the
    outgoing one at opacity 1 until the incoming one reaches 1. CHECK: record it; the mean brightness of a backdrop area
    at the midpoint frame is not lower than at both end frames (dip limit: value: measure in our library (TODO)).
19. Scrims and fades use eased stops, never a 2-stop linear gradient. Stop opacity = `smoothstep(t) = t² · (3 − 2t)`
    across the scrim. IF unsure about the count → 9 stops (t = 0, 0.125 … 1); our default until measured (TODO: the
    smallest count with no visible band at 3× zoom). An animated scrim (sheet backdrop) fades with the measured spring or
    ease-out, never `.linear` (rule 6).

#### Storyboards and controls
20. Storyboard header = timing values (T1). WHEN a file has a storyboard header comment (`craft/motion-storyboard.md`) →
    before showing, read every time in the header and the matching value in the timing struct; 0 mismatches allowed.
    Fix the header from the values (the values are what runs).
21. A pressed state clears when the touch is cancelled. Pressed scale or highlight comes from `ButtonStyle`'s
    `configuration.isPressed` or a `@GestureState` (both reset on cancel), never a `@State` set in `onChanged`. CHECK:
    press a row or card, drag to scroll, release → the next capture shows the rest state.
22. Controls behave by input type (sliders, scrubbers, dials, custom pickers): a tap jumps to the nearest step with the
    measured spring · a drag follows the finger 1:1 with no animation · past either end the control rubber-bands
    (resistance grows with distance) only after a dead zone · fine affordances (handle, ticks, exact-value field)
    appear only while pressed. Dead zone and resistance: from our slider / rubber-band clips; value: measure in our
    library (TODO). Haptic on each snapped step (`.selection`).

### Step 7 — Verify on the running app.
1. Tap each interaction for real. Record it, or step through its frames.
2. Tap every toggle 5–6 times fast.
3. Haptics: check on a real phone (the simulator has none). IF no phone is available → report "haptics not verified".
4. No icon slides inside a held button: `python3 $S/press_check.py --bundle <id>` on every screen with something to tap
   → `RESULT: PASS`. No simulator → `press_check.py --code <source folder>` and say "read from the code, not measured".
   Layout holds still: run `python3 $S/shift_check.py --video <clip>.mp4 --tap <x> <y>` on each recording; 0 elements
   outside the interaction may move (`sapientaste:steady`). Too much moving overall → `sapientaste:calm`.
5. What arrives stays: `python3 $S/rest_check.py --video <clip>.mp4 --from <tap s> --to <rest s>` on each recording →
   `RESULT: PASS`. `SHIFT past` = a small bounce on something that is read: set damping to 1. `SHIFT snap` = a spring cut
   short or a size that is not whole pixels. No recording → read every spring in the code against Gate 2 and say
   "read from the code, not measured".



## Pattern cards with a `suggest` line (e.g. `wave-carry`)
WHEN find_moments or get_pattern returns a card that has a `suggest` field → DO follow it: offer it ONCE as a
suggestion in plain words ("We can carry the confirm into the done state with a colour wave from the button. Want
it?"), or use it automatically only where the card says (e.g. a reward moment at Motion dial 4–5). Paste its
`build_swiftui` code as given, colours from palette.py. If the person doesn't like it, use the card's `remove` line.
CHECK: never on frequent or destructive actions; Reduce Motion path kept.

## Checks before reporting (all must be yes)
1. T1 · Does every tappable thing give press feedback, and did `press_check.py` print `RESULT: PASS` (0 icons move inside a held button)?
2. T1 · Does every interaction work with Reduce Motion on (cross-fade, no travel)?
3. T1 · Is there 0 entrance from scale 0 and 0 linear / ease-in UI animation?
4. T1 · Was every interaction tapped for real and its frames stepped (no jump at the end, nothing clipped)?
4b. T1 · Did `rest_check.py` print `RESULT: PASS` on every recording (0 words, icons or pictures leave their place after arriving), and is there 0 bounce on anything that carries them?
5. T2 · Is the haptic map written in the profile, with one haptic per outcome and none on plain navigation?
6. T2 · Is there at most one hero motion per screen?
7. T2 · Do the number of moving parts and the bounce match the Motion dial row?
8. T2 · For each pick used: are its timings copied and its "when not to use" respected?
9. T2 · Do toggles survive 5–6 fast taps?
10. T1 · IF the profile names a signature interaction: was it built first, recorded, and is it the key screen's hero
    motion?
11. T1 · Does every storyboard header match its timing values (rule 20), and does every pressed state clear when a
    scroll cancels the touch (rule 21)?
12. T2 · Does everything that travels follow an arc taken from a measured clip, and does a trace-path screenshot show
    0 unplanned corners (rules 15, 17)?
13. T2 · Are idle loops sine-driven with layered periods, and do cross-fades show no midpoint dip (rules 16, 18)?
14. T2 · Do scrims use eased stops, and do tap / drag / end-of-range behave by input type (rules 19, 22)?
