---
name: mode
description: Switch Sapientaste between auto (it runs on design tasks by itself) and on-demand (it runs only when the person calls Sapientaste by name or with a Sapientaste command), or show which mode is on. Command /sapientaste:mode on-demand · /sapientaste:mode auto (in Codex $mode on-demand).
---

# Sapientaste mode

Two modes, the person's choice:
- **auto** (recommended for app builders): Sapientaste runs on every design task by itself.
- **on-demand**: Sapientaste runs only when the person calls it by name or with a Sapientaste command. Nothing is
  added to other chats.

## Steps
1. Read what the person asked for: `on-demand`, `auto`, or nothing (then only show the mode).
2. **Claude Code with the plugin option** (Claude Code 2.1.271 or newer): the setting lives in the plugin. Tell the
   person, in one line, to run `/plugin configure sapientaste@sapientaste` (or open `/config`) and pick the mode, then
   start a new session. Their Sapientaste sign-in stays as it is. Also run step 3, so Codex and other agents on this
   Mac follow the same choice.
3. Run `sh "${CLAUDE_PLUGIN_ROOT}/scripts/set-mode.sh" <mode>` (no mode = show it; in Codex and other agents use this
   plugin's own folder in place of `${CLAUDE_PLUGIN_ROOT}`). It saves the choice
   in `~/.sapientaste/mode`, which the hooks and the server connection read, and prints what each agent needs.
4. **Codex**: if the script says the server does not get the mode yet, ask ONE question: "Codex also needs one line in
   its settings so the Sapientaste server knows the mode. Add it now?" On yes run the same script with `--codex`
   (it keeps a backup of `~/.codex/config.toml`). Then tell the person to quit Codex and open it again.
5. Say the result in one line: the mode now, and that it applies from the next session.

CHECK: running the script again with no mode prints the mode the person asked for.
