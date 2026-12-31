---
name: profile
description: Create, show or change this project's Sapientaste design profile (.sapientaste/profile.md) — the app's category, style family, feel / motion / density dials, tokens and chosen references that every screen follows. Use when a project has no profile and design work starts, when the person says "make it calmer / more playful / less motion / denser", changes the brand or style, or asks what design rules this app follows.
---

# Sapientaste · profile

The profile is the project's design memory. Every Sapientaste skill reads it first, so the app stays consistent and
the person is never asked the same question twice. It lives at `.sapientaste/profile.md` in the project root. Commit
it with the code.

## Create it (when the file is missing)
1. Fill every line of the template below from the brief and the code.
2. Ask only what you cannot infer: ONE question at a time, each with a default. IF no answer → take the default.
3. Defaults when nothing tells you otherwise: Appearance: ONE mode, the brief's `Modes:` line, `light` when unsure (an existing app: the themes it has) · Feel `2` · Motion `3` · Density `3` ·
   Spacing grid `4 / 8 / 16 / 24`.
   `light + dark` needs its reason in brackets: `light + dark ("<their words>", <date>)` or `light + dark (the app had both)`.
   Without it `proof.py verify` fails: a second mode is built only when the person asks or says yes.
4. Leave `Colour scheme` and `Art swatches` to `sapientaste:color`; leave `Visual style` (and `Product style` for a
   shopping, grocery, food or catalogue app) to `sapientaste:assets`; leave `Signature interaction` and `Structure` to
   `sapientaste:design` (steps 6 and 6b). Fill `Core job` from the brief.

```markdown
# Design profile — <App name>
- App: <what it is, one line>            - Audience: <who, one line>
- Category: <one of: finance, health-fitness, wellness-mindfulness, social-dating, messaging, productivity, ai-assistant, music-audio, video-streaming, photo-camera, shopping-commerce, travel-maps, education-learning, news-reading, games-entertainment, lifestyle-home, utilities-tools>
- Style family: <one of: quiet-minimal, pro-data, warm-illustrated, playful-gamified, editorial-photo, marketplace-dense, premium-dark, cinematic-content, atmospheric-gradient>
- Mood: <1–2 of: calm, minimal, premium, pro-tool, clinical, editorial, friendly, playful, cozy, bold, sporty>
- Platform: SwiftUI | Expo / React Native            - Appearance: light | dark | light + dark ("<their words>", <date>)
## Keep (an app that already exists; the full list is `.sapientaste/keep.json`)
- Status: existing | new
- Look: <theme> · page <hex> · main colour <hex> · <other colours> · font <name>
- Navigation: <tabs, special buttons>
- Features per screen: <screen: every control, number and tool>
- Agreed changes: <item → new value ("their words", date)> | none
## Dials (1–5)
- Feel: 2   (1 calm, quiet · 5 playful, loud)
- Motion: 3 (1 almost none · 5 expressive)
- Density: 3 (1 airy · 5 packed)
## Tokens
- File: <path to Theme.swift / theme.ts>  - Radii: <values, concentric>
- Colour scheme: A neutral only | B neutral + one primary | C primary + secondary · primary <hex> (source: asked | their reference | <app>) · secondary <hex> (source: complement | measured pair | <reference>) (+ `monochrome on purpose: <reason>` only when every screen has 0 % coloured area)
- Art swatches: <the line printed by palette.py> (+ content-true colour: <hex, what it is> or none)
- Type: <text styles>  - Spacing grid: <for example 4 / 8 / 16 / 24>
## Core job and signature
- Core job: <the ONE thing the app exists for, in the person's words>
- Signature interaction: <trigger → what moves → what it shows about the core job> (motion: <clip / pick id>) (written by sapientaste:design step 6b)
- Structure: <layout · navigation · where the core job's result lives · reveal gesture> (the picked direction's 4 axes)
## Haptic map
- <outcome> → <haptic>   (written by sapientaste:animate)
## References used (closest first)
- <App — screen — what we took — what we changed>
## Decisions
- <date> <decision> — <why, in the person's words>
## House rules
(written by sapientaste:remember, only what the person approved; headings Surfaces · Colour · Type · Spacing & layout · Motion · Interaction · Images · Copy)
### Overrides
(a house rule that replaces a named Sapientaste rule — their word wins)
## House checks
| Pattern (ripgrep) | Files | Message | fail / warn |
|---|---|---|---|
```

## Use it
1. Every Sapientaste skill reads the profile first and passes its `app`, `project` and `prefer_style` (the style
   family) on every `find_by_category` call.
2. What each dial changes:

| Dial | 1–2 | 3 | 4–5 |
|---|---|---|---|
| Feel | art only in the visual slots that need it; no mascot; plain copy | one illustration style in every visual slot | illustrated or mascot art in every visual slot; friendlier copy. (The colour scheme is NOT set by this dial: `sapientaste:color` sets it.) |
| Motion | press feedback and fades only | one hero motion per key screen | one hero motion per screen, staggered entrances, idle motion |
| Density | fewer items per screen, larger gaps | the family's default spacing | more items per screen, smaller gaps, shorter rows (never under a 44 pt tap area) |

3. A dial change is a design change: update the tokens first, then re-check every screen with `sapientaste:check`.

## Change it
WHEN the person corrects your work during a session → at the end of the session offer `sapientaste:remember` (one line:
"Save these corrections as house rules?"), so the next session does not repeat them.
WHEN the person changes a decision (colour, style, a dial, a reference) → update the profile in the same turn and add
one line under `Decisions` with the date and their words.

## Checks (all must be yes)
0. T1 · Does the `Keep` block match `.sapientaste/keep.json`, with an "Agreed changes" line for every item that changed?
1. T1 · Does `.sapientaste/profile.md` exist with every template line filled (no `<…>` left)?
2. T1 · Is `Category` one of the 17 listed values and `Style family` one of the 9 listed values?
3. T1 · Does the `Colour scheme:` line name a source for the primary (and the secondary, if any)?
4. T2 · Does every decision the person made in this session have a dated line under `Decisions`?
5. T2 · Does `References used` name each app, the screen, what was taken and what was changed?
6. T1 · For a new app or a whole flow: are `Core job`, `Signature interaction` (with a clip / pick id or "no measured
   clip") and `Structure` filled?
7. T1 · IF `Colour scheme` is A and the screens show 0 % coloured area → does the line carry `monochrome on purpose:
   <reason>`?
