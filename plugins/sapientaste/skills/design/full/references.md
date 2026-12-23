# Pulling references, and the neighbour niches when there are few

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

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
