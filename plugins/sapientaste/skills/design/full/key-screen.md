# The key screen in full detail: teardown, visual move, calm budget, cards, copy

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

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
   Its art: a picture that must be made comes from the person's answer (ChatGPT, Higgsfield, or code: `sapientaste:assets` §0);
   3D, charts and maps are built in code. IF no move fits → write the screen's one bold idea yourself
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
6. Picture slots (T1): `find_pictures` with this screen (the brief's `## Picture slots` already lists them) says where a picture goes,
   what it shows, its size, or that none belongs. Make each through `sapientaste:assets`: the app's own content first; a picture that
   must be made → the one question (1 ChatGPT, 2 Higgsfield, 3 code; `sapientaste:assets` §0 / brief Q-F). No answer → stand-ins, said in
   one line. Never empty, never an icon or emoji in a picture slot.
6b. Copy: for every headline, button, helper line and empty-state text, take its length, tone and rhythm from the
   anchors' `copy_pattern` (returned by `study_screens` / the anchor: word count, structure and tone per block, e.g.
   «3 words · Sentence · ends ?»; the MCP serves patterns, never real words), and write it in your own words for THIS
   app (a 2–3 word button, a one-line helper, a short headline). Never paste a line.
   CHECK: every text on the screen is within ± 30 % of the matching pattern's word count; 0 lines copied.
7. Build it with the build rules below.
7b. App Store (T1 only for these screens: login, paywall, permission, AI that sends what people write, posting or chat):
   `python3 $S/store_check.py --rules <login|paywall|permission|ai|feed>` → DRAW the missing part in (Restore, Terms, Privacy, price and
   period, Sign in with Apple, Delete account, Report and Block), quiet and in the app's style. Then, under the finished screen, ONE
   line in all: "Apple may reject this: <what, plain words> (<rule number>). I added it." Say each once per app; "leave it" → write it in
   `.sapientaste/app-store.json` and don't repeat it. Any other screen, an idea or a sketch → 0 words about Apple.
8. Every interaction on it → `sapientaste:animate` (it starts with `find_moments` for the screen, so the moments nobody
   asked for still get designed).
9. Run `python3 $S/judge_probe.py <capture.png>` (our judgement, measured) and `sapientaste:check` on it. Fix every FAIL
   and T1 miss — and every later correction from the person — with the STRICT FIX
   PROTOCOL (`get_craft fix-protocol` Part A): from the current code, smallest change first (delete words → merge → space
   → restyle → move → restructure only if asked), composition fingerprint unchanged, template test passes.
10. Show it (in the app's one mode; both only when they asked for both) framed in the iPhone shape (`python3 $S/frame_shot.py in.png out.png`: 55 pt corners +
   Dynamic Island, no bezel) and the signature recording. Ask: "Keep this for the rest, or change colour / layout / density?" IF they say it doesn't look good → ask Q6 first: "Fix the details, or try a different look?" (default: fix; a different look = 2–3 variants on another layout or style axis as ONE picture, same brand and content; never a rejected one).
