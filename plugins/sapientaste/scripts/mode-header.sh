#!/bin/sh
# Sapientaste · MCP headersHelper: tells the server which mode the person picked (auto | on-demand).
# Prints one JSON object of headers, e.g. {"x-sapientaste-mode":"on-demand"}. Reads only this plugin's own saved
# option (pluginConfigs["sapientaste@<marketplace>"].options.mode in Claude Code's settings.json, else ~/.sapientaste/mode);
# sends nothing itself.
# Why a helper and not "${user_config.mode}" in .mcp.json: Claude Code stores the MCP sign-in per server config, so a
# mode value inside the config made every mode switch ask for a new sign-in (measured 2026-12-20). The helper's
# command never changes, so the sign-in survives a switch. Anything unknown or unreadable = auto.
cfg="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"
mode=""
if [ -f "$cfg" ] && [ -n "${CLAUDE_PLUGIN_ROOT:-}" ]; then  # only as a Claude Code plugin (Codex runs a copy: file only)
  # which install is this? an installed plugin lives in .../plugins/cache/<marketplace>/sapientaste/<version>
  mkt=$(printf '%s' "$CLAUDE_PLUGIN_ROOT" | sed -n 's#.*/plugins/cache/\([^/]*\)/sapientaste/.*#\1#p')
  if [ -n "$mkt" ]; then id="sapientaste@$mkt"
  else  # not from a cache (a local folder): use the one saved Sapientaste config, if there is exactly one
    ids=$(sed -n '/"pluginConfigs"/,$p' "$cfg" | grep -o '"sapientaste@[^"]*"' | tr -d '"' | sort -u)
    [ "$(printf '%s\n' "$ids" | grep -c .)" = 1 ] && id=$ids
  fi
  if [ -n "${id:-}" ]; then
    if command -v plutil >/dev/null 2>&1; then
      mode=$(plutil -extract "pluginConfigs.$id.options.mode" raw -o - "$cfg" 2>/dev/null)
    else  # no plutil (Linux): the first "mode" after this id inside pluginConfigs
      mode=$(sed -n '/"pluginConfigs"/,$p' "$cfg" | awk -v id="\"$id\"" 'index($0, id) {f=1} f && /"mode"/ {print; exit}' |
             sed -n 's/.*"mode"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
    fi
  fi
fi
# not saved in Claude Code (or another agent): the choice made with /sapientaste:mode, kept in ~/.sapientaste/mode
[ -z "$mode" ] && mode=$(head -1 "$HOME/.sapientaste/mode" 2>/dev/null | tr -d ' \r')
case "$mode" in on-demand) ;; *) mode=auto ;; esac
printf '{"x-sapientaste-mode":"%s"}\n' "$mode"
