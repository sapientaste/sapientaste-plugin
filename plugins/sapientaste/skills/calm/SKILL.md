---
name: calm
description: Take motion away from an app that feels slow, busy, floaty or over-animated — fades and springs on every row, tabs that slide, numbers that count up on load, endless pulses and shimmers, staggered lists on screens opened all day. Puts every animation on trial against the app's Motion dial and Sapientaste's moment map, deletes or shrinks the ones that fail, handles what breaks when motion is removed, and cleans up. Only subtracts. Use automatically during /deslop when motion is part of the problem, when someone says "too much animation", "it feels slow", "calm it down", and before shipping a screen people open many times a day.
---

# Sapientaste · calm

Uses the `sapientaste` MCP tools. The trial, the shrink table and the hazards are served as `get_craft calm`; this
skill is the order to apply them. It never adds motion and never retunes a curve — that is `sapientaste:animate`.

## Procedure

### Step 1 — Know the app's intended amount of motion.
1. `.sapientaste/profile.md` → Motion dial (default 3), Feel dial, `Signature interaction`. The signature interaction is
   protected: it is never removed, only shrunk if the person asks.
2. `get_craft calm` (once per session).

### Step 2 — Inventory.
1. Search the code (patterns listed in `get_craft calm` → "Where it hides"). One row per animation:
   `file:line · what moves · trigger · how often a person sees it (many/day · tens/day · rare)`.
2. For each screen in scope: `find_moments` with the screen sentence + `app` + `motion_dial`. Mark each inventory row
   `in map ≤ dial` · `in map > dial` · `not in map`.

### Step 3 — Put each row on trial.
Walk the trial tree in `get_craft calm` and write the deciding line next to the row. Engine cross-check:
- `in map ≤ dial` → KEEP, unless trial lines 1–3 (keyboard · many/day · replaying data) say DELETE.
- `in map > dial` → SHRINK to the dial's row in `sapientaste:animate` Step 1, or DELETE if shrinking leaves no job.
- `not in map` → DELETE unless it explains a change that would otherwise teleport, or the person asked for it.
IF a row is the signature interaction or has a code comment / profile line explaining it → KEEP, note why.

### Step 4 — Remove and shrink, safely.
1. Before each delete, walk the hazard table in `get_craft calm` (hidden start state, code waiting on it, exit-held
   removal, motion hiding a jump, delayed focus, tests).
2. Shrinks follow the shrink table: the same motion made smaller, using a Sapientaste token, never a new effect.
3. A removed animation that reveals a jump → put it back, list it, and fix the jump with `sapientaste:steady`.
4. Clean up what the removals left (`get_craft calm` → Clean-up). Propose — never run — removing a motion package.

### Step 5 — Verify on the running app.
1. Build and run. Walk the main path: switch every tab 10 times, open the main list 5 times, type in search, open and
   close each sheet. Record with `tap_record.py` for one tab switch and one list open.
2. `python3 $S/shift_check.py --video <clip>.mp4 --tap <x> <y>` on each recording → 0 shifts.
3. Nothing pops in invisible-then-visible, nothing teleports that used to travel for a reason.

### Step 6 — Record the decision.
Add one line under `## Decisions` in the profile: `<date> calm pass: removed N, shrank M, kept K (<screen list>)`.
IF the person corrected any keep/delete call → run `sapientaste:remember` at the end of the session.

## Report (short)
Done · Removed (`file:line` · what · trial line) · Shrunk (before → after) · Kept on purpose (≤ 5, with job) ·
Hazards handled · Decide: one question only if something needs their call (for example a package to remove) · Next.

## Checks (all must be yes)
1. T1 · Every animation in scope has a trial line; 0 added, 0 curves retuned.
2. T1 · The signature interaction and documented animations are kept.
3. T1 · Every delete passed the hazard table; nothing left invisible; no new jump (`shift_check.py` PASS).
4. T2 · Every `find_moments` moment at or below the dial is kept unless trial lines 1–3 removed it.
5. T2 · Orphaned state, tokens, wrappers and assets are cleaned up; packages only proposed.
