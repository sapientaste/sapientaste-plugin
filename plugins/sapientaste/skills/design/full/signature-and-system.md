# The signature interaction and the token file (whole apps and flows)

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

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
