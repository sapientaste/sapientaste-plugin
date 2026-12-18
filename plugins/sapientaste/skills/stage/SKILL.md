---
name: stage
description: Time a group of things that move together so it reads as one move — a screen or sheet arriving with its content, onboarding steps, a list loading, a card leaving while its neighbours close up, a view swapping, a success moment with accents. Decides the one hero, who follows, who only fades and who stays still; picks the gaps from Sapientaste's measured clip library; writes the timeline before code; tests re-triggering. Use automatically whenever 2+ elements animate on one event, when items "come in one after another", or when an entrance feels slow, busy or mechanical.
---

# Sapientaste · stage

Uses the `sapientaste` MCP tools. The rules are served as `get_craft staging`; this skill is the order to apply them.
Single-element motion (one spring, one entrance) is `sapientaste:animate`; taking motion away is `sapientaste:calm`.

## Words
- **moment** = one event and everything that moves because of it (the onboarding page arrives; a row is deleted).
- **part** = hero (the one thing the moment is about) · follower · accent (fade only) · still.
- **relation** = as one · cascade · hand-off · ride along (`get_craft staging`, Step 2).

## Procedure

### Step 1 — Read what the engine already knows.
1. `.sapientaste/profile.md` → the Motion dial (default 3) and the haptic map. `.sapientaste/brief.md` → this
   screen's `## Motion moments`.
2. `find_moments` with the screen in one sentence + `app` + `motion_dial`. Keep only the moments where 2+ elements move.
   A moment marked `skip` stays unstaged.
3. `get_craft staging` (read it once per session).

### Step 2 — Find measured gaps for THIS moment.
1. `find_motion "<what moves, in plain words>"` (for example "onboarding page: illustration lands then title and
   button"). Read each close clip's `timing.stagger_ms`, `total_ms`, `main_move_ms` and its sequence lines.
2. `find_by_category motion=<type>` with the app's category → more clips that fit this kind of app.
3. Take the closest clip's numbers. No close clip (fewer than 3) → the library table in `get_craft staging`
   (in-app 40–80 ms gaps, done ≤ 430 ms; first-run 100–200 ms, ≈ 1.3 s) (search real examples only on a trigger — 2nd change to the same thing, or an ask not covered: `research_links`).
   Write the clip id or "library table" next to every number.

### Step 3 — Cast and relate (in writing, before code).
1. List every element that moves, with `file:line`, and give each a part. Exactly one hero. Remove motion from every
   accent that travels and from every still.
2. One entrance per container: if a parent enters, its children become still (ride along).
3. For each pair, pick the relation with the tree in `get_craft staging` Step 2 and write why in five words.
4. Dial check: dial 1–2 → no cascade at all (as one); dial 3 → cascades only on first-run moments; dial 4–5 →
   cascades allowed, ≤ 3 beats on daily screens.

### Step 4 — Write the timeline.
Use the table format at the end of `get_craft staging`. Every start is tied to the hero's start, landing or settle
(computed from its spring), never a guessed delay. Then list up to 5 things you chose not to move, each with a reason.
IF the file already has a storyboard header (`get_craft motion-storyboard`) → write the timeline into it; the header
times must equal the timing values in code.

### Step 5 — Build.
1. Tokens only (`Motion.feedback/change/arrival/emphasis`, step 0.04 s) unless a clip number says otherwise
   (then name the clip in a comment).
2. Uneven beats: shrinking gaps, smaller moves for later items (code in `get_craft staging`).
3. Everything tappable as soon as it is visible; state-driven animations only (no `asyncAfter` chains).
4. Exits together, faster, back the way they came. Reduce Motion: the group appears together.

### Step 6 — Verify on the running app.
1. `python3 $S/tap_record.py --bundle <id> --x <pt> --y <pt> --name <moment>`; open `<moment>-sheet.png` and the
   timings JSON: the measured start of each element matches the timeline (± 1 frame).
2. Interruption: re-trigger mid-way, leave mid-way, switch fast — record each; nothing restarts, doubles or stays half-shown.
3. `python3 $S/shift_check.py --video <moment>.mp4 --tap <x> <y> --allow <the region this moment changes>`: elements
   outside the moment do not move (`sapientaste:steady`).
4. Daily screen? Watch the recording at full speed three times in a row; if you catch yourself waiting for the
   cascade, make it as one.

## Report (short)
Done · the timeline table · what stays still and why · clip ids used · Decide: one question only if a choice is open
(for example "cascade or as one for the result list?") · Next.

## Checks (all must be yes)
1. T1 · Exactly one hero per moment; no container AND its children both enter.
2. T1 · Every gap and token has a source written next to it (clip id, library table or token).
3. T1 · Daily screens: ≤ 3 beats and the whole group done ≤ 430 ms (or the followed clip's number).
4. T1 · Nothing is untappable while visible; the four interruption tests pass on a recording.
5. T2 · Beats are uneven; later items move less; accents only fade.
6. T2 · Exits leave together; Reduce Motion collapses the group.
7. T1 · `shift_check.py` shows 0 shifts outside the moment's region.
