#!/bin/sh
# sim-shot.sh [UDID] — screenshot what is on screen right now: the given iOS Simulator (or $SIM_UDID), else the ONLY
# booted one, else a connected Android emulator. With 2+ booted simulators and no UDID it stops and lists them (a shot
# of the wrong device passes every check). Prints the PNG path (in the temp folder, never in the project).
d="${TMPDIR:-/tmp}/sapientaste-shots"; mkdir -p "$d"; f="$d/screen-$(date +%H%M%S).png"
u="${1:-${SIM_UDID:-}}"
if [ -z "$u" ]; then
  n=$(xcrun simctl list devices booted 2>/dev/null | grep -c Booted)
  if [ "$n" -gt 1 ]; then
    echo "$n simulators are booted; pass the one your app runs on: sim-shot.sh <UDID> (or set SIM_UDID)" >&2
    xcrun simctl list devices booted | grep Booted | sed 's/^ */  /' >&2; exit 2
  fi
  [ "$n" = 1 ] && u=booted
fi
if [ -n "$u" ]; then
  xcrun simctl io "$u" screenshot "$f" >/dev/null 2>&1 && { echo "$f"; xcrun simctl list devices | grep -F "${u#booted}" | grep Booted | head -1 | sed 's/^ *//'; exit 0; }
fi
if command -v adb >/dev/null 2>&1 && adb get-state >/dev/null 2>&1; then adb exec-out screencap -p > "$f" && { echo "$f"; echo "Android emulator"; exit 0; }; fi
echo "No booted iOS Simulator or Android emulator found. Run the app first." >&2; exit 1
