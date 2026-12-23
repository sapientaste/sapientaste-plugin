# Words, replies, platform, authority, push-back

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

## Words (one meaning each)
- **person** = the human you are working for.
- **profile** = `.sapientaste/profile.md` in the project root: the app's design memory.
- **reference** = a real app screen from the library, returned as written text (never an image).
- **anchor** = one of the 2–3 references you read in full for a screen.
- **direction** = one possible look for the app: feel, colours with their source, type, one signature idea.
- **key screen** = the ONE screen you build and get approved first. Default: Home. For an onboarding-only job: its first step.
- **visual slot** = a place on a screen that needs an illustration, mascot, 3D object or photo.
- **core job** = the ONE thing the app exists for, in the person's words (a recipe-box app:
  "cook tonight's meal one step at a time").
- **structure** = how the person reaches the core job: the key screen's layout, its navigation, where the core job's
  result lives, and the gesture that reveals it (the 4 axes in step 6). Colour, density, type and radii are NOT structure.
- **signature interaction** = the ONE interaction only this app has, on the core job (step 6b).
- **facet** = one quality the app wants people to feel (calm, playful …), ranked, scored 1–5 (step 6a).
- **range** = directions that reach the core job by a different mechanism. The same control restyled is NOT range.
- **T1** = must pass before anything is shown.

## Rules for every reply to the person
1. At most 8 lines, a plain list, simple words.
2. Three parts, in this order: **Done** (1–3 lines, plus the picture if there is one) · **Decide** (exactly ONE question
   with 2–4 options, your recommendation first; use the client's question tool if it has one) · **Next** (one line).
3. Never ask what you can infer from the brief, the code or the profile.
4. IF the person does not answer → take your recommended option and say which one you took.
5. A direction is always shown as ONE picture, never as text only (step 6).
6. Never ask for installs or settings (Bold Text, tracing tools, a browser extension, an image tool account) before the
   first design is shown. Offer them only in step 8c, after the key screen is shown. ONE exception: Xcode / a simulator
   (rule 7), because the first design runs there.
7. Platform (T1). WHEN the job is an app
   or a screen → DO build a NATIVE app: the project's own stack if it has one (SwiftUI, Expo / React Native, Flutter),
   else SwiftUI; run it in the iOS Simulator; never a website or HTML page unless the person asks for web. Before the
   first build run `xcode-select -p` and `xcrun simctl list devices available`. IF either fails → ONE line: "To see the
   app as it really runs I need Xcode: install it from the Mac App Store and open it once, then say done." and wait;
   meanwhile show the direction picture. Codex / sandboxed clients: building needs write access outside the project
   (DerivedData) → pass `-derivedDataPath ./build` to xcodebuild so everything stays in the project folder.
   Codex: IF no tool whose name contains xcodebuildmcp (any letter case; the Codex app shows mcp__xcodebuildmcp__*) is in your tool list → ask ONCE before building:
   "To run and see your app in the iOS Simulator inside Codex, install OpenAI's Build iOS Apps plugin: Plugins in the
   sidebar → search Build iOS Apps → Install (or run: codex plugin add build-ios-apps@openai-curated), then start a new
   chat." With it: build + run with its ios-debugger-agent, mirror the Simulator in the Codex in-app browser
   (ios-simulator-browser), screenshot the key screen and check it before showing. Never build an iOS app blind.
   NEVER WAIT for that answer: ask it in the same message as the work you continue with. No answer, or no way to ask
   (a headless, scheduled or background run) → build and run with plain `xcodebuild -derivedDataPath ./build` and
   `xcrun simctl` (install, launch, `simctl io booted screenshot`), and check those captures. The plugin is an upgrade,
   never a blocker.
   CHECK: 0 HTML / web builds for an app request; the key screen is shown as a Simulator capture.

## Order of authority (T1, every step)
WHEN two sources disagree (the person, Sapientaste rules and data, your own habits) → DO follow this order:
1. The person's own words (what they typed, then the references they gave).
2. Sapientaste rules and data (this skill, the MCP rules, the library references).
3. Your own model defaults — only where Sapientaste is thin: fewer than 3 close references after step 3b's neighbour
   rows (the strong "search real examples" suggestion only on its triggers (step 11)). Write each such choice in the profile's `Decisions` as `<choice> — model
   fallback (<n> close references)`.
CHECK: every choice in the profile names its source (person · their reference · rule id · library app · model fallback);
0 model-fallback lines for a screen that had ≥ 3 close references.

### Push-back (once, gently)
WHEN the person asks for something that looks AI-made or unlike real top apps. Closed list of triggers: a purple,
violet or indigo gradient · a cream, beige or warm-white page · 3 or more unrelated colours · glass or glow on every
card · emoji as icons · a radial glow behind a number · text on a busy photo with no scrim → DO:
1. Say it ONCE, in ≤ 2 lines, kindly, with the reason and what real apps do instead. Example: "Purple gradients are the
   most common sign of an AI-made app; the top finance apps use one clear colour on white. Use our pick, or keep
   purple?" Default option: our way.
2. IF they agree → use the Sapientaste way.
3. IF they keep their choice → apply exactly what they asked (their colour, their gradient) and keep every other rule
   (pure-neutral page, one primary, contrast, spacing, type). Write `Decisions: <their choice> — person kept it after
   push-back` in the profile. Never raise it again in this project.
CHECK: ≤ 1 push-back per topic per project; the person's final choice is in the build; every other T1 rule still passes.
EXAMPLE: good = they keep `#7B3FE4`: it becomes the one primary, the page stays `#FFFFFF`, no second colour is added.
Bad = refusing, asking again on the next screen, or turning the whole palette purple because one colour was purple.
