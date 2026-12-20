#!/bin/sh
# Sapientaste · switch between auto and on-demand in any agent (Codex, Grok Build, Claude Code without the plugin option).
#   sh set-mode.sh                  → shows the mode now and where it comes from
#   sh set-mode.sh on-demand|auto   → saves it in ~/.sapientaste/mode (read by the hooks and the MCP headers helper)
#   sh set-mode.sh --codex          → also adds the headers helper line to ~/.codex/config.toml [mcp_servers.sapientaste],
#                                     so Codex tells the server the mode (run only after the person said yes)
# auto: Sapientaste runs on every design task by itself. on-demand: only when the person calls it by name or a command.
# In Claude Code the plugin option (/plugin configure, /config) wins when it is saved.
set -u
D="$HOME/.sapientaste"; F="$D/mode"; H="$D/mode-header.sh"
HERE=$(cd "$(dirname "$0")" && pwd)
CODEX_CFG="${CODEX_HOME:-$HOME/.codex}/config.toml"
want=""; codex=0
for a in "$@"; do
  case "$a" in
    auto|on-demand) want=$a ;;
    ondemand|on_demand|demand) want=on-demand ;;
    --codex) codex=1 ;;
    *) echo "usage: set-mode.sh [auto|on-demand] [--codex]"; exit 2 ;;
  esac
done
mkdir -p "$D"
if [ -n "$want" ]; then printf '%s\n' "$want" > "$F"; fi
# a stable copy of the headers helper for agents that keep MCP settings outside the plugin (Codex): the plugin's own
# folder changes with every version, this path does not
cp "$HERE/mode-header.sh" "$H" 2>/dev/null && chmod 755 "$H"
now=$(head -1 "$F" 2>/dev/null | tr -d ' \r'); [ "$now" = on-demand ] || now=auto
echo "Sapientaste mode: $now (saved in $F)"

# Codex: does its sapientaste server send the mode?
if [ -f "$CODEX_CFG" ] && grep -q '^\[mcp_servers\.sapientaste\]' "$CODEX_CFG"; then
  if sed -n '/^\[mcp_servers\.sapientaste\]/,/^\[/p' "$CODEX_CFG" | grep -q 'http_headers_helper'; then
    echo "Codex: the server gets the mode (http_headers_helper is set)."
  elif [ $codex = 1 ]; then
    cp "$CODEX_CFG" "$CODEX_CFG.before-sapientaste-mode"
    awk '{print} /^\[mcp_servers\.sapientaste\]$/ {print "http_headers_helper = \"sh ~/.sapientaste/mode-header.sh\""}' \
      "$CODEX_CFG.before-sapientaste-mode" > "$CODEX_CFG"
    echo "Codex: added http_headers_helper to [mcp_servers.sapientaste] (backup: $CODEX_CFG.before-sapientaste-mode)."
  else
    echo "Codex: the server does not get the mode yet. With the person's yes, run: sh \"$HERE/set-mode.sh\" --codex"
  fi
fi
# Claude Code: a saved plugin option wins over this file
CC="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"
if [ -f "$CC" ] && command -v plutil >/dev/null 2>&1; then
  for id in $(sed -n '/"pluginConfigs"/,$p' "$CC" | grep -o '"sapientaste@[^"]*"' | tr -d '"' | sort -u); do
    cm=$(plutil -extract "pluginConfigs.$id.options.mode" raw -o - "$CC" 2>/dev/null) || continue
    [ -n "$cm" ] && [ "$cm" != "$now" ] && echo "Claude Code: $id is set to $cm in its own settings, which win there. Change it with /plugin configure $id."
  done
fi
echo "Start a new session (Codex: quit and reopen) for the change to apply."
