# Sapientaste plugin

Design taste for AI-built mobile apps, inside your coding agent. Sapientaste stops the "AI look": every screen is
built from the 10–15 real apps that fit yours (231 real iOS apps, 6,555 screens), checked with numbers before you see
it (contrast in light and dark, spacing, tap size, large text), and its interactions use timings measured from 1,203
real ones.

This repo is the plugin: the skills, the automatic checks and the scripts. The design data it reads lives on
sapientaste.com behind sign-in, so you need a Sapientaste plan: [sapientaste.com](https://sapientaste.com).

## Set up

Needs Claude Code 2.1.271 or newer (September 2026; `claude --version`, update with `claude update`). Older versions
do not load the plugin at all.

**Claude Code**
```
claude plugin marketplace add sapientaste/sapientaste-plugin
claude plugin install sapientaste@sapientaste
```
Then in Claude Code type `/mcp`, pick sapientaste and sign in with your email. No key, no password.
To get new versions by themselves: `/plugin` → Marketplaces → sapientaste → turn on auto-update (it is off by
default for plugins outside Anthropic's own store).

**Codex**
```
codex plugin marketplace add sapientaste/sapientaste-plugin
codex plugin add sapientaste@sapientaste
codex mcp add sapientaste --url https://sapientaste.com/mcp
```
Your browser opens to sign in. Then quit Codex and open it again so it loads Sapientaste. To have it run only when you
call it, type `$mode on-demand` in Codex once (it asks before adding one line to Codex's settings). In the terminal, Codex asks once to trust Sapientaste's 3 hooks: choose **Trust all**. They
run the brief and the checks for you (session start, each design request, after each edit).

Have other design skills in Codex? Run this once, so Codex starts with Sapientaste (it adds one line, nothing is replaced):
```
printf '\n%s\n' 'For any app screen, flow, animation or colour work, start with the sapientaste:brief skill and follow Sapientaste. Use another design skill only if I name it.' >> ~/.codex/AGENTS.md
```

**Grok Build (the new name of Cursor)**, in the app: Customize › Plugins › Add Marketplace › Import GitHub Repo, paste
`https://github.com/sapientaste/sapientaste-plugin` and add Sapientaste. Then sign in to it in Customize › MCPs and start a new chat. In the terminal:
```
grok plugin marketplace add sapientaste/sapientaste-plugin
grok plugin install sapientaste --trust
grok mcp login sapientaste
```
You get the same commands, checks and scripts as in Claude Code and Codex. The app and the terminal keep their plugins
apart, so install it where you work. Added only our server before? Remove it in Customize › MCPs: the plugin brings its
own. On-demand is partial there: `/sapientaste:mode on-demand` quiets the plugin's own nudges, but the app does not pass
the mode to the Sapientaste server, so the server's guidance stays as in auto.

**Any other agent**: add the MCP server `https://sapientaste.com/mcp` (HTTP) and sign in when asked. It gets the design data.

## What you get

| Command | Use it for |
|---|---|
| `/sapientaste:brief` | Runs by itself first: turns your sentence (and 1–3 reference images) into a saved brief |
| `/sapientaste:design` | A new screen, flow or app from one sentence |
| `/sapientaste:deslop` | Improve an existing screen, with a before → after table |
| `/sapientaste:animate` | Animation and interaction that feels native |
| `/sapientaste:color` | Palette, accent, button colour, gradients |
| `/sapientaste:assets` | Finds where a picture belongs and gets it made: ChatGPT, then Higgsfield, then code |
| `/sapientaste:check` | Review a screen before you call it done |
| `/sapientaste:ready` | Is the app ready for the App Store? What Apple may reject, with fixes and review notes |
| `/sapientaste:screen` | Fix what is on screen in the running app |
| `/sapientaste:stage` · `calm` · `steady` | Group motion, less motion, no layout jumps |
| `/sapientaste:remember` | Turn your corrections into house rules for the project |
| `/sapientaste:mode` | Switch between auto and on-demand, or show the mode |

## Auto or on demand

**Claude Code**: when you install the plugin from `/plugin`, it asks **When should Sapientaste run?**
- **auto** (recommended): Sapientaste runs on every design task by itself. You rarely type the commands: the plugin's
  hooks make the agent write the brief first and check every screen before showing it.
- **on-demand**: for people who use their agent for much more than app design. Nothing runs and no hooks add text
  until you call Sapientaste by name or with a command such as `/sapientaste:design`. Once called, it runs its full
  method, including its own follow-up steps.

Change it any time in `/plugin configure sapientaste@sapientaste` or `/config`, then start a new session. Your
Sapientaste sign-in stays as it is.

**Codex, Grok Build and other agents** have no plugin settings, so the choice is a command: `/sapientaste:mode
on-demand` or `/sapientaste:mode auto` (Codex: `$mode on-demand`). It is saved in `~/.sapientaste/mode` on your Mac
and the agents there follow it (Grok Build only partly, see above); in Claude Code the plugin setting wins when you have
saved one.

## Update
Claude Code: `claude plugin marketplace update sapientaste && claude plugin update sapientaste@sapientaste`
· Codex: `codex plugin marketplace upgrade sapientaste`
· Grok Build: in the app uninstall it in Customize › Plugins and add it again; in the terminal `grok plugin marketplace update && grok plugin update sapientaste`

## Optional design kit (Mac)
`sh scripts/setup-kit.sh --commands` inside the plugin prints the commands that add the free tools used for detailed
SVG art, colour checks and recordings (xcodegen, ffmpeg, resvg, potrace, svgo, a small Python kit). You run them yourself.

## What this plugin runs and sends

- **Hooks** (Claude Code, Codex and Grok Build): three plain shell scripts in `hooks/`, run at session start, on each message you
  send and after each file edit. They only read your message or the edited file on your computer and add a short note
  for the agent. In on-demand mode only the session-start one runs, and it adds one line.
- **Network**: the plugin contacts only sapientaste.com: the MCP server (`https://sapientaste.com/mcp`, your sign-in,
  the tool calls and the mode you picked) and, at most once a day at session start, `https://sapientaste.com/plugin/version`
  to tell you when a new version is out.
- **Stays on your computer**: your project code, screenshots, recordings and files. The scripts in `scripts/` run
  locally; `scripts/ocr.swift` is compiled on your Mac the first time it is needed (`vision_mask.swift` when you run
  the design-kit commands).
- **Installs nothing**: `scripts/setup-kit.sh --commands` only prints the commands for the optional design kit; you run
  them yourself.

Privacy: https://sapientaste.com/privacy · Questions: contact@sapientaste.com
