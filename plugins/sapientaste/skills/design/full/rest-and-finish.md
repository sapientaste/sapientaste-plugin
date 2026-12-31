# The other screens, complex pieces, the final reply, installs, build rules, final checks

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

### Step 0 — Brief first.
IF `.sapientaste/brief.md` does not exist → run `sapientaste:brief` now (it writes the brief silently and asks at most
3 questions). IF it exists → read it. Every step below starts from the brief and never asks a question the brief
already answers. When the person later changes a decision, add a `[user]` line under the brief's `## Changes`.

### Step 1 — Read. No question.
Read the brief, the person's sentence, everything attached (images, links, a named app or brand) and the project's code.
Read the profile. IF it does not exist → create it with `sapientaste:profile` after step 2.

### Step 8c — Offer installs only now (after the key screen is shown).
WHEN the key screen has been shown once AND a tool in `sapientaste:setup` §"After the first design" is missing → DO
add ONE line under Next: "To make it better I can set up: <tool> — <the exact reason for THIS app>" (at most 3 tools,
one reason each, from that table). Never before the first design. IF the person says no or does not answer → go on
without it and do not ask again in this project.
EXAMPLE: good = "Xcode's simulator — so I can tap the basket animation and see it move." Bad = asking to
install Xcode, a simulator and Bold Text before any screen exists.

### Step 8d — Dark mode too? (T1, once per new app, before step 9)
WHEN the first screen is approved AND the profile's `Appearance` is one mode AND their words never said which modes → DO ask the
question in SKILL.md step 8, then write the answer: no / no answer → keep the mode it has (`Appearance: light`, or `dark` for a dark app) and lock it; yes → `Appearance: light + dark
("<their words>", <date>)`, remove the lock, paste the other `palette.py` column, and every screen from here on has both.
CHECK: asked once; 0 files, captures or pictures of a second mode before the yes.

### Step 9 — Build the rest from the key screen's tokens.
Repeat step 8 (items 2–9) for every other screen. Where the core job's result shows, reuse the signature
interaction's motion and numbers (step 6b, item 5). Asked for N screens → N main screens, AND every screen they open is
built for real: sheets, detail, tabs, add / edit, empty states. No dead buttons. No stubs.

### Step 10 — Check everything.
`sapientaste:check` on every screen, in each mode the app has. Say what was wrong, why, the fix and the reference that proves it.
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
   navigation, 0 features gone, every control tapped and doing its job), with a recorded yes for every item that did change?
1. T1 · Does the profile exist and have the `Colour scheme:` line with a source for each colour?
2. T1 · Did `palette.py` print `RESULT: PASS` and `colour_check.py` print `RESULT: PASS` on every screen, in each mode the app has?
3. T1 · Did every screen get 2 anchors read in full with `study_screens` and a written teardown (`docs/design/teardown-<screen>.md`: read order, blocks with sizes, rhythm, type ladder, bold idea, take / change), and does the profile's `Reading:` line show references ≥ 60 % of the bytes read?
4. T1 · Did every component used get its `get_component` guide read and its checks passed?
5. T1 · Does every visual slot hold a real visual made through `sapientaste:assets` (0 icons in visual slots)?
6. T1 · Did every interaction go through `sapientaste:animate`, did every `find_moments` moment at the app's dial get
   built, and was each tapped for real?
7. T1 · Did `sapientaste:check` pass on every screen in each mode the app has (a second mode only with the person's words in `Appearance:`), and was the accessibility pass asked once at the
   end (run, or pending by the person's choice)?
8. T1 · Does every button and row do something (0 dead controls, 0 stub screens)? `python3 $S/keep_check.py dead <project>` → `RESULT: PASS`.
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
23. T1 · Does every slot `find_pictures` names hold its picture (0 empty, 0 icons, 0 emoji), and was the picture question (1 ChatGPT,
    2 Higgsfield, 3 code) asked once and answered by the person, or the stand-ins named as stand-ins?
24. T1 · Was 0 install or setting asked for before the key screen was shown (step 8c)?
25. T2 · Is every text written to the length and tone of the anchors' `copy_pattern`, in new words (step 8 item 6b)?
