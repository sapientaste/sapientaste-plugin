# What home, list and detail mean per category, and the architecture of a whole app

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

### Step 2 — Write each screen's job.
One line per screen: what the person opens it for in THIS app, and the question it answers.
For every flow, call `get_craft states-and-flows` once and write under the flow: its peak screen and its ending (§1),
step-1 progress > 0 (§2), its break-it states (§5); add §4 (limit reached) for capped actions, §6 (show work vs 0.4 s)
for waits, §7 (cost known before the tap) for buy / add / pay screens, §31–§35 (trial days with the exact charge date, real price as clear as any free wording and never a trial switch, optional renewal reminder, paywall continues onboarding, plans say who they are for) for paywalls, §36 (leaving a screen closes the keyboard, the draft stays) for text fields, §37 (every retry answers) for retries, §38 (a slip never overwrites saved progress, the earlier value one tap away) for saved places, drafts and done marks. This guide is UX only (what a flow contains): it
never decides layout, order, components, placement, sizes or type; those come from the anchors and the screen's own
components.
Example: a money app's list = its transactions; an empty state = the main list before the first item, full screen.
References decide style and details. They never decide which screen it is.

WHEN a screen is named only by its type ("home", "list", "detail") or you must decide which screens the app needs →
DO read the row for the profile's `Category` in this table. The person's brief wins over the table. IF the category
is not listed or you are unsure → use the `default` row.
CHECK: every screen line written in this step names the row's meaning (for example "Detail = product page"), and every
screen in the row's "Also key" column exists in the plan or has one line saying why it is not needed.

| Category | Home = | List = | Detail = | Also key |
|---|---|---|---|---|
| shopping-commerce (shop, grocery, marketplace, food delivery) | categories + featured products + the live basket bar | the product grid of one category or search | the product page: big product picture, name, size, price, quantity stepper, add to basket | basket / cart with total, delivery gap and the next step; empty basket |
| finance | balance + the latest transactions | transactions | one transaction: amount, merchant, date, category, note | add / transfer; budget; empty transactions |
| health-fitness | today: plan, rings or totals | the history log (workouts, meals, runs) | one workout or session with its numbers | the live session / tracking screen |
| wellness-mindfulness | today's session + streak | the session library | the session page with its play button | the player; the check-in (mood, sleep) |
| social-dating | the feed or the match deck | matches, followers or likes | a person's profile | compose; chat |
| messaging | the conversation list | the conversation list | the conversation thread | compose; contact info |
| productivity (tasks, notes, habits) | today's items | all items of one project or list | one item, editable in place | quick add; empty list |
| ai-assistant | a new chat: prompt field + 3–4 suggestions | past conversations | one conversation | voice; attachments |
| music-audio | listen now | the tracks of a playlist or album | the album or artist page | the now-playing player |
| video-streaming | rows of titles | a category grid or search results | the title page: play, episodes, details | the player |
| photo-camera | the camera or the photo grid | an album grid | one photo, full screen, with edit | capture; edit |
| travel-maps | the map or my trips | places or search results | the place or trip page | booking; directions |
| education-learning | today's lesson + progress | the course path or units | one lesson or exercise | the result screen |
| news-reading | the story feed | a section or saved stories | the article reader | listen / audio |
| games-entertainment | play + level select | levels or leaderboard | the game screen | the result screen |
| lifestyle-home (recipes, plants, pets, home) | my items + what is due today | the item collection | the item page (recipe steps, plant care, pet profile) | add item; cook / care mode |
| utilities-tools | the tool itself, ready to use | history or saved results | one result | the settings it needs |
| default | the core job's main action + the latest items | all items of the app's main noun | one item | add / edit; empty state |

Example: a recipe-box app (lifestyle-home) → Home = what to cook tonight + saved recipes; Detail = the recipe page
with ingredients and steps, not an "info" page; Also key = cook mode, one step per screen.

### Step 2b — Architecture before pixels (new apps and whole flows; skip for a single screen).
WHEN the job is a new app or a whole flow → DO, before any visual choice:
1. Write the stock iOS version in 3 lines: the navigation (`TabView` or one `NavigationStack`), plain `List` screens,
   system sheets. This is the baseline.
2. Test every tab with one question: "peer of the core job, or support?" Peer = something the person opens the app for
   on its own. Support = it helps a peer (profile, settings, help chat, search, account). Support moves to a header
   button, an inline field on the peer screen, or a sheet. IF fewer than 2 tabs are peers → no tab bar: one screen +
   sheets. IF unsure → support.
3. Every change from the baseline gets one line: what changed and why the core job needs it. A change with no line is
   reverted to the baseline.
4. Write it into the profile: `Architecture: <tabs, each marked peer> · <support items and where they live>`.
CHECK: the profile has the `Architecture:` line; 0 tabs marked support; every change from the baseline has its reason.
EXAMPLE: good (recipe box) = tabs Tonight · Recipes (both peers); account → avatar button in the header; "ask about a
recipe" → a field on the recipe page that opens a sheet. Bad = tabs Home · Chat · Profile where Chat only answers
questions about the recipe on screen.
