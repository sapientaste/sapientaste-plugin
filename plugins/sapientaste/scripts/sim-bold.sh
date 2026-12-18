#!/bin/sh
# sim-bold.sh [on|off|status] [UDID] — Bold Text in the given iOS Simulator (or $SIM_UDID, else the only booted one) (Settings → Accessibility → Display & Text Size).
# Many people (and most designers' own phones) run with Bold Text on: text renders ~30 % heavier than in a default
# simulator, so check screens both ways. Changing it reboots the simulator once.
set -eu
U="${2:-${SIM_UDID:-}}"
if [ -z "$U" ]; then
  B=$(xcrun simctl list devices booted | sed -n 's/.*(\([0-9A-F-]\{36\}\)) (Booted).*/\1/p')
  [ -n "$B" ] || { echo "No booted simulator." >&2; exit 1; }
  [ "$(printf '%s\n' "$B" | wc -l | tr -d ' ')" = 1 ] || { echo "2+ simulators are booted; pass the UDID: sim-bold.sh ${1:-status} <UDID>" >&2; exit 2; }
  U=$B
fi
cur=$(xcrun simctl spawn "$U" defaults read com.apple.Accessibility EnhancedTextLegibilityEnabled 2>/dev/null || echo 0)
case "${1:-status}" in
  status) [ "$cur" = 1 ] && echo "Bold Text: on" || echo "Bold Text: off" ;;
  on|off)
    want=$([ "$1" = on ] && echo true || echo false); wantn=$([ "$1" = on ] && echo 1 || echo 0)
    [ "$cur" = "$wantn" ] && { echo "Bold Text already $1"; exit 0; }
    xcrun simctl spawn "$U" defaults write com.apple.Accessibility EnhancedTextLegibilityEnabled -bool "$want"
    xcrun simctl shutdown "$U"; xcrun simctl boot "$U"; xcrun simctl bootstatus "$U" -b >/dev/null
    echo "Bold Text $1 (simulator restarted — relaunch the app)" ;;
  *) echo "usage: sim-bold.sh [on|off|status]" >&2; exit 2 ;;
esac
