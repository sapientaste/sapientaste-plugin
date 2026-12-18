#!/bin/sh
# WCAG contrast ratio of two hex colours:  contrast.sh 1C1C1E F2F2F7   → 15.43 pass body
# (AA: body text ≥ 4.5, large text and glyphs ≥ 3). Accepts #RGB, RGB, #RRGGBB or RRGGBB. Pure POSIX awk, same on
# macOS and Linux.
# Both colours may also come as one string ("111111 FFFFFF"), which is how zsh passes an unsplit variable.
[ $# -eq 1 ] && set -- $1
[ $# -eq 2 ] || { echo "usage: contrast.sh <hex> <hex>" >&2; exit 2; }
awk -v A="$1" -v B="$2" '
function hx(s,   i, n, c) { n = 0; for (i = 1; i <= length(s); i++) { c = index("0123456789abcdef", substr(s, i, 1)); if (c == 0) return -1; n = n * 16 + c - 1 } return n }
function lum(h,   r, g, b, i, v, c) {
  h = tolower(h); gsub(/#/, "", h)
  if (length(h) == 3) h = substr(h,1,1) substr(h,1,1) substr(h,2,1) substr(h,2,1) substr(h,3,1) substr(h,3,1)
  if (length(h) != 6) return -1
  v[1] = hx(substr(h,1,2)); v[2] = hx(substr(h,3,2)); v[3] = hx(substr(h,5,2))
  for (i = 1; i <= 3; i++) { if (v[i] < 0) return -1; c = v[i] / 255; v[i] = (c <= 0.04045) ? c / 12.92 : ((c + 0.055) / 1.055) ^ 2.4 }
  return 0.2126 * v[1] + 0.7152 * v[2] + 0.0722 * v[3]
}
BEGIN {
  a = lum(A); b = lum(B)
  if (a < 0 || b < 0) { print "not a hex colour: " A " " B > "/dev/stderr"; exit 2 }
  hi = (a > b) ? a : b; lo = (a > b) ? b : a; r = (hi + 0.05) / (lo + 0.05)
  printf "%.2f %s\n", r, (r >= 4.5 ? "pass body" : (r >= 3 ? "large text / glyphs only" : "FAIL"))
}'
