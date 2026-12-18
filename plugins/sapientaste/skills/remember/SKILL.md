---
name: remember
description: Turn the design corrections from this session into house rules for this project, so the next session does not repeat the mistake — what the person said ("no shadow, a hairline"), values they changed themselves in the code, things they nudged more than once, things they undid or rejected, and unusual choices they kept. Checks each against Sapientaste's own rules (their word wins, recorded as an override), writes approved rules with their reason into .sapientaste/profile.md, and turns code-findable ones into house checks that /check runs every time. Use when someone says "remember this", "stop doing that", "you keep doing X", at the end of a design session that had corrections, or after /calm, /deslop or /design when the person changed your work.
---

# Sapientaste · remember

Uses the `sapientaste` MCP tools. The method is served as `get_craft remember`; this skill is the order to apply it.
It writes rules only: app code stays untouched, and every rule comes from something the person actually said or did.

## Procedure

### Step 1 — Collect.
1. `get_craft remember` (once per session).
2. Read this session from the first message. For each of the five signals in `get_craft remember` Step 1 (said it ·
   changed it themselves · nudged more than once · undid or picked another · kept an unusual choice), write:
   their words or the code diff · your version · their version · their reason (if any).
3. Edits they made themselves: diff every file you wrote this session against your last version of it.
4. IF they name earlier sessions → read those transcripts too.
Done when every message has been read and every correction has a quote or a diff.

### Step 2 — Sort against the house rules AND Sapientaste.
1. Read `.sapientaste/profile.md` → `## House rules`, `### Overrides`, `## House checks`, `## Decisions`.
2. `get_rules core` (and `get_rules taste` only for a topic `core` does not settle).
3. Run each correction through the tree in `get_craft remember` Step 2 → one of: skip · stricter rewrite · conflict
   with a house rule · already a Sapientaste rule (report as an engine miss) · override of a Sapientaste rule · new rule.
4. Can a break be found in code? → also a house check.

### Step 3 — Write each kept rule for a stranger.
Kind-of-element level, the project's own values and token names, "always" / "never"; their reason in their words or
marked `(guess)`; before → after with numbers where there are numbers. Run the stranger test from `get_craft remember`.

### Step 4 — Report and stop.
Use the report order in `get_craft remember` (rules · overrides · checks · needs your answer · skipped).
Ask at most 3 questions, each with a default; use the client's question tool if it has one.
End with: "Say `save all` or `save 1, 3`."

### Step 5 — Save only what they approve.
1. Write rules under `## House rules` (headings: Surfaces · Colour · Type · Spacing & layout · Motion · Interaction ·
   Images · Copy), overrides under `### Overrides` naming the Sapientaste rule they replace, checks as rows in
   `## House checks` (`pattern · files · message · fail|warn`). Each rule ends with
   `<!-- <date> · <signal> · "<their words>" -->`.
2. Run every new house check once (`rg -n '<pattern>' <files>`) and report the hit count; ask fix-now or warn-only.
3. Show the profile diff.
4. IF they said a rule applies to all their apps → offer to add it to their global rules file (Claude Code:
   `~/.claude/CLAUDE.md`); write it only on their yes.

## How the rest of Sapientaste uses what you saved
- Every skill reads `.sapientaste/profile.md` first, so house rules apply from the next step on.
- `### Overrides` beats the matching Sapientaste rule in design, deslop, color, assets and check (order of authority).
- `sapientaste:check` runs every `## House checks` row and lists hits as FAIL (or WARN).

## Checks (all must be yes)
1. T1 · Every saved rule has their words or a diff behind it and was approved.
2. T1 · Every reason is theirs or was confirmed; no `(guess)` was saved unconfirmed.
3. T1 · Every conflict with a Sapientaste rule is saved as an override naming that rule.
4. T2 · Every code-findable rule has a house check, run once, with its hit count reported.
5. T2 · Nothing outside `.sapientaste/profile.md` (and a global rules file, only on their yes) was changed.
