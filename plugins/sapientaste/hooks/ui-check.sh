#!/bin/sh
# Sapientaste quick check: after a UI file is written, flag the mistakes that make apps look AI-made.
# Reads the hook JSON on stdin, prints findings for the agent (line numbers + rule ids only). Never blocks.
# Mode: the Claude Code option (userConfig "mode", exported as CLAUDE_PLUGIN_OPTION_MODE) when saved; otherwise the choice
# made with /sapientaste:mode (Codex, Grok Build, any agent), kept in ~/.sapientaste/mode; otherwise auto.
mode=${CLAUDE_PLUGIN_OPTION_MODE:-$(head -1 "$HOME/.sapientaste/mode" 2>/dev/null)}
mode=$(printf '%s' "${mode:-auto}" | tr -d ' \r' | tr 'A-Z' 'a-z')
[ "$mode" = "on-demand" ] && { cat >/dev/null; exit 0; }  # on-demand: no nudges
input=$(cat)
files=$(printf '%s' "$input" | grep -o '"file_path" *: *"[^"]*"' | sed 's/.*: *"//; s/"$//')
[ -z "$files" ] && files=$(printf '%s' "$input" | grep -o '\*\*\* \(Add\|Update\) File: [^\\"]*' | sed 's/.*File: //')
[ -z "$files" ] && exit 0
out=''
IFS='
'  # one path per line: a folder name may hold spaces ("My App")
for f in $files; do
  [ -f "$f" ] || continue
  case "$f" in
    *Theme*|*theme*|*Tokens*|*tokens*|*Colors*|*colors*|*Assets.xcassets*) tok=1 ;; *) tok=0 ;;
  esac
  hits=''
  # Keep list (T1): the theme file of an existing app must still hold the app's own page and main colour.
  keep="${CLAUDE_PROJECT_DIR:-$PWD}/.sapientaste/keep.json"
  if [ $tok = 1 ] && [ -f "$keep" ] && ! grep -q '"kind": *"new"' "$keep" && grep -qiE '(#|0x)[0-9a-f]{6}' "$f"; then
    for role in page primary; do
      own=$(sed -n '/"colour/,/}/p' "$keep" | sed -n "s/.*\"$role\": *\"#\([0-9A-Fa-f]\{6\}\)\".*/\1/p" | head -1)
      [ -z "$own" ] && continue
      grep -q "\"colour.$role\"" "$keep" && continue   # the person said yes to changing it
      grep -qi "$own" "$f" || hits="$hits\\n  - T1 BRAND: the app's own $role colour #$own is gone from its theme file. Put it back, or ask the person first (keep is the default) and record the yes with keep_check.py allow"
    done
  fi
  add() { n=$(grep -n -E "$1" "$f" 2>/dev/null | cut -d: -f1 | head -6 | tr '\n' ',' | sed 's/,$//'); [ -n "$n" ] && hits="$hits\\n  - $2 (lines $n)"; }
  # an empty action = a button that does nothing. An alert's Cancel / OK closes by itself; previews are never tapped.
  dead() { n=$(sed '/^#Preview/,$d' "$f" 2>/dev/null | grep -n -E "$1" | grep -v -E 'role: *\.cancel|"(OK|Cancel)"|^[0-9]+: *//' | cut -d: -f1 | head -6 | tr '\n' ',' | sed 's/,$//'); [ -n "$n" ] && hits="$hits\\n  - T1 dead button: its action is empty. Wire it, or ask the person what it should do (lines $n)"; }
  # an icon slides: a button that shrinks (or swells) while pressed pulls every sign that is not in its exact middle (2027-01-01)
  slide() { n=$(awk -v bad="$1" '{ l = tolower($0) } l ~ /lone sign|signs? (on it |in it |inside )?stay|size[.]width/ { ok = NR } $0 ~ bad && $0 !~ /^ *(\/\/|[*])/ && !(ok && NR - ok < 9) { s = s (s ? "," : "") NR } END { print s }' "$f" 2>/dev/null); [ -n "$n" ] && hits="$hits\\n  - T1 icon slides on press: $2 (lines $n). A lone sign in the middle of a round button may scale: say so in a comment (lone sign). Then run press_check.py on the running app"; }
  case "$f" in
    *.swift)
      slide 'scaleEffect[(](.*[^a-zA-Z])?(down|isDown|.*[pP]ressed)[^a-zA-Z].*[?]' 'keep the size, use .opacity(configuration.isPressed ? 0.75 : 1)'
      slide '[.]interactive[(][^f]*[)], *in: *([.]capsule|[.]rect|Capsule|Rounded|shape)|[.]interactive[(][)][)] *$' 'interactive glass swells and carries its icons: plain .glassEffect for anything with more than one sign'
      add '\.(foregroundStyle|foregroundColor)\(\.(secondary|tertiary|quaternary)\)|\.(foregroundStyle|foregroundColor)\(Color\.(secondary|gray)\)' 'T1 grey text: iOS .secondary/.tertiary fail contrast; use the ink tokens'
      add '\.font\(\.system\(size: *[0-9]' 'T1 fixed font size: breaks Dynamic Type; use text styles or a scaled token'
      [ $tok = 0 ] && add 'Color\(red:|Color\(hex|UIColor\(red:|#colorLiteral|Color\(\.sRGB' 'off-token colour: move it into the theme tokens'
      add '\.cornerRadius\(' 'old cornerRadius: use .clipShape(.rect(cornerRadius:style: .continuous)), concentric with its parent'
      add 'scaleEffect\(0(\.0)?\)|\.scale\(scale: *0(\.0)?\)' 'entrance from scale 0: start at 0.9+ with opacity'
      dead 'Button( *\([^{}]*\))? *\{ *\}|action: *\{ *\}'
      add '\.animation\(\.(linear|easeIn)\b|withAnimation\(\.linear' 'linear/easeIn UI motion: use a spring (sapientaste:animate)'
      add '\.padding\(-[0-9]' 'L4 drawn outside its frame (negative padding): that drawn edge counts in the nested size; if it sits in a padded bar or card it eats the padding and breaks concentric corners: draw it inside (Circle().inset(by: w/2).stroke) and run layout_probe.py (a selection outline outside a tile is fine when its radius = tile radius + gap)'
      add '\.toolbar\(\.hidden, *for: *\.navigationBar\)|\.toolbarVisibility\(\.hidden, *for: *\.navigationBar\)|\.navigationBarHidden\(true\)' 'N7 hidden nav bar: if this stack pushes, the bar must show on both sides; for a root title use .toolbarTitleDisplayMode(.inlineLarge) instead (L11)'
      ;;
    *.tsx|*.jsx|*.ts|*.js)
      grep -q -E "react-native|expo" "$f" 2>/dev/null || continue
      [ $tok = 0 ] && add "['\"]#[0-9a-fA-F]{3,8}['\"]" 'off-token colour: move it into the theme tokens'
      add 'allowFontScaling=\{false\}|maxFontSizeMultiplier=\{1(\.0)?\}' 'T1 text scaling turned off: breaks large text'
      dead 'on(Long)?Press=\{(\(\) *=> *(\{ *\}|undefined|null)|undefined|null)\}'
      slide 'scale: *[(]?[a-z.]*[pP]ressed.*[?]|[pP]ressed *&& *.*transform.*scale|onPressIn.*scale' 'keep the size, use opacity 0.75 while pressed'
      add 'Easing\.linear' 'linear UI motion: use a spring (sapientaste:animate)'
      add 'scale: *0[,} ]|toValue: *0\b.*scale' 'entrance from scale 0: start at 0.9+ with opacity'
      ;;
    *) continue ;;
  esac
  # a picture must be made and nobody was asked who makes it (2026-12-27)
  own="${CLAUDE_PROJECT_DIR:-$PWD}/.sapientaste"
  if [ -f "$own/brief.md" ] && grep -qiE '^.*art: .*made' "$own/brief.md" && ! grep -qi 'pictures by:' "$own/profile.md" 2>/dev/null; then
    hits="$hits\\n  - T1 ASK NOW: this app needs made pictures and nobody was asked who makes them. Stop and ask one question: 1 ChatGPT (recommended), 2 Higgsfield, your own image tool if you have one, 3 code (plain). Write the answer in .sapientaste/profile.md as Pictures by: (answer)"
  fi
  # a picture drawn as curves in code, and the person never picked code for the pictures (2026-12-27)
  curves=$(grep -o -E 'add(Quad)?Curve\(|quadraticCurveTo|bezierCurveTo|[^a-z]d="M[^"]*[CcQqSs]' "$f" 2>/dev/null | wc -l | tr -d ' ')
  if [ "${curves:-0}" -ge 8 ] && ! grep -qiE '^[-* ]*(\*\*)?Pictures by:(\*\*)? *code' "${CLAUDE_PROJECT_DIR:-$PWD}/.sapientaste/profile.md" 2>/dev/null; then
    hits="$hits\\n  - T1 PICTURE DRAWN IN CODE ($curves curves): a plant, person, animal, food, object or scene is made by an image tool. Ask once (1 ChatGPT, 2 Higgsfield, 3 code); nobody answers = your own image tool. Then replace this drawing with the picture. A chart, ring, route or plain shape is fine: leave it"
  fi
  [ -n "$hits" ] && out="$out\\n$(basename "$f"):$hits"
done
[ -z "$out" ] && exit 0
msg="Sapientaste quick check found:$out\\nFix the T1 items now (they fail the first-try checks); fix the others unless the design profile says otherwise."
printf '{"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":"%s"}}\n' "$(printf '%s' "$msg" | sed 's/"/\\"/g')"
