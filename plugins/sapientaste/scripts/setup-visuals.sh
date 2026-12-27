#!/bin/sh
# Sapientaste · visuals toolchain — check what's missing and print the exact commands to add it. It installs NOTHING.
#   sh setup-visuals.sh --check      → one line per missing / broken tool: name · why it's needed · how it installs
#                                      (exit 1 if any). Ends with a real smoke trace, so "all set" means it works.
#   sh setup-visuals.sh --commands   → the exact Terminal commands for everything missing (exit 1 if any), for the
#                                      person to run themselves (--install is an old name for the same thing):
#        · Python venv in ~/.sapientaste/venv on Python 3.12 or 3.13 (the first found; Homebrew python@3.13 if neither)
#          with pillow, numpy, scipy, vtracer, resvg-py. vtracer segfaults on Python 3.14+/3.15, so a venv on any
#          other Python is rebuilt.
#        · potrace, svgo, resvg (Homebrew when available; svgo falls back to npm into ~/.sapientaste/node)
#        · vision_mask (the bundled Swift file, compiled on-device for cut-outs)
#   add --detail (with --check or --commands) → also the detail kit for code-drawn illustrations with cel shadows and
#        highlights (a "ChatGPT feel" in pure code): skia-pathops + shapely in the venv (boolean cuts of shadow /
#        highlight shapes out of each body). Offered only when the person picked Code for detailed art (assets §0b).
# Everything lands in ~/.sapientaste; nothing system-wide except Homebrew formulas.
# The skill asks the person first: list the missing tools and why, ONE question, and on yes show these commands for
# the person to run in their Terminal (or run them for the person, in their session, if they ask).
# colour_check.py and visual_check.py do NOT need any of this (they fall back to a stdlib PNG reader).
HOME_DIR="$HOME/.sapientaste"; VENV="$HOME_DIR/venv"; NODE_DIR="$HOME_DIR/node"; BIN="$HOME_DIR/bin"
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="${SAPIENTASTE_PY:-$VENV/bin/python}"
PKGS="pillow numpy scipy 'vtracer<1' resvg-py"   # vtracer 1.x dropped convert_image_to_svg_py (2026-12-25); quoted, the line is printed for a shell
DETAIL=0; for a in "$@"; do [ "$a" = "--detail" ] && DETAIL=1; done
DPKGS="skia-pathops shapely"
missing=""
need() { missing="$missing$1 · $2 · $3
"; }

# the Python to build the venv on: 3.12 or 3.13, first found
pick_python() {
  for c in python3.12 python3.13 \
           /opt/homebrew/opt/python@3.12/bin/python3.12 /opt/homebrew/opt/python@3.13/bin/python3.13 \
           /usr/local/opt/python@3.12/bin/python3.12 /usr/local/opt/python@3.13/bin/python3.13 \
           /Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 \
           /Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13; do
    p=$(command -v "$c" 2>/dev/null) || continue
    [ -x "$p" ] && "$p" -c 'import sys; sys.exit(0 if sys.version_info[:2] in ((3,12),(3,13)) else 1)' 2>/dev/null && { echo "$p"; return 0; }
  done
  return 1
}
venv_ver() { [ -x "$PY" ] && "$PY" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null; }
svgo_bin() { [ -x "$NODE_DIR/node_modules/.bin/svgo" ] && { echo "$NODE_DIR/node_modules/.bin/svgo"; return 0; }; command -v svgo 2>/dev/null; }

# smoke trace: draw a tiny PNG and trace it with vtracer in a child process (a segfault = exit 139, caught here)
smoke() {
  t=$(mktemp -d "${TMPDIR:-/tmp}/sapientaste-smoke.XXXXXX") || return 1
  cat > "$t/smoke.py" <<'PY'
import sys, os
from PIL import Image, ImageDraw
d = sys.argv[1]; im = Image.new("RGBA", (64, 64), (255, 255, 255, 0)); g = ImageDraw.Draw(im)
g.ellipse((12, 12, 52, 52), outline=(17, 17, 17, 255), width=5); im.save(os.path.join(d, "s.png"))
import vtracer, resvg_py
vtracer.convert_image_to_svg_py(os.path.join(d, "s.png"), os.path.join(d, "s.svg"), colormode="color")
svg = open(os.path.join(d, "s.svg")).read(); assert "<path" in svg
assert len(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=64, height=64))) > 50
PY
  # run in a child shell so a segfault is reported (silently) there, not printed by this one
  sh -c '"$1" "$2/smoke.py" "$2" >/dev/null 2>&1; rc=$?; exit $rc' _ "$PY" "$t" 2>/dev/null
  rc=$?; rm -rf "$t"; return $rc
}

command -v python3 >/dev/null 2>&1 || need "python3" "runs the tracer and the checks" "Xcode command line tools: xcode-select --install"
pick_python >/dev/null || need "Python 3.12 or 3.13" "vtracer crashes on Python 3.14+ — the venv must sit on 3.12/3.13" "brew install python@3.13"
vv=$(venv_ver)
if [ -z "$vv" ]; then
  need "python venv ($PKGS)" "trace generated art to SVG and prove it matches" "venv in ~/.sapientaste/venv on Python 3.12/3.13 + pip install"
elif [ -z "${SAPIENTASTE_PY:-}" ] && [ "$vv" != 3.12 ] && [ "$vv" != 3.13 ]; then
  need "python venv on Python $vv" "vtracer segfaults on this Python; the venv must be 3.12 or 3.13" "rebuild ~/.sapientaste/venv on Python 3.12/3.13"
elif ! "$PY" -c "import PIL, numpy, scipy, vtracer, resvg_py" 2>/dev/null; then
  need "python packages ($PKGS)" "trace generated art to SVG and prove it matches" "pip install into ~/.sapientaste/venv"
elif ! smoke; then
  need "vtracer smoke trace (FAILED)" "the venv imports but a real trace crashes" "rebuild ~/.sapientaste/venv on Python 3.12/3.13"
fi
svgo_bin >/dev/null || need "svgo" "cleans traced SVG without losing animatable ids" "brew install svgo (or npm into ~/.sapientaste/node)"
[ -x "$BIN/vision_mask" ] || need "vision_mask" "lifts the subject off its background on-device (Apple Vision)" "compile the bundled Swift file with swiftc"
command -v potrace >/dev/null 2>&1 || need "potrace" "crisp one-colour line art; the fallback when vtracer fails" "brew install potrace"
if [ $DETAIL = 1 ] && [ -x "$PY" ] && ! "$PY" -c "import pathops, shapely" 2>/dev/null; then
  need "detail kit ($DPKGS)" "cuts shadow and highlight shapes out of each body for detailed code-drawn art" "pip install into ~/.sapientaste/venv"
fi
optional=""; command -v resvg >/dev/null 2>&1 || optional="resvg · renders SVG back to PNG when resvg-py is missing · brew install resvg"

if [ "$1" = "--check" ] || [ -z "$1" ]; then
  [ -n "$optional" ] && echo "optional: $optional"
  if [ -z "$missing" ]; then echo "visuals toolchain: all set (venv Python $vv, smoke trace passed)"; exit 0; fi
  printf "missing:\n%s" "$missing"; exit 1
fi

if [ "$1" = "--commands" ] || [ "$1" = "--install" ]; then
  [ -z "$missing" ] && { echo "visuals toolchain: all set"; exit 0; }
  cmds=""; add() { cmds="$cmds  $1
"; }
  HAVE_BREW=0; command -v brew >/dev/null 2>&1 && HAVE_BREW=1
  pkgs=""
  command -v potrace >/dev/null 2>&1 || pkgs="$pkgs potrace"
  command -v resvg >/dev/null 2>&1 || pkgs="$pkgs resvg"
  if ! svgo_bin >/dev/null; then { [ $HAVE_BREW = 0 ] && command -v npm >/dev/null 2>&1; } || pkgs="$pkgs svgo"; fi
  BASE_PY=$(pick_python) || { pkgs="$pkgs python@3.13"; BASE_PY=/opt/homebrew/opt/python@3.13/bin/python3.13; }
  if [ -n "$pkgs" ]; then
    if [ $HAVE_BREW = 1 ]; then add "brew install$pkgs"
    else add "# first install Homebrew: paste the one line from https://brew.sh, then:"; add "brew install$pkgs"; fi
  fi
  if ! svgo_bin >/dev/null && [ $HAVE_BREW = 0 ] && command -v npm >/dev/null 2>&1; then
    add "mkdir -p ~/.sapientaste/node && cd ~/.sapientaste/node && npm install svgo@3 && cd -"
  fi
  if [ -z "${SAPIENTASTE_PY:-}" ]; then
    vv=$(venv_ver); rebuild=0
    if [ -n "$vv" ] && [ "$vv" != 3.12 ] && [ "$vv" != 3.13 ]; then rebuild=1
    elif [ -n "$vv" ] && "$PY" -c "import PIL, numpy, scipy, vtracer, resvg_py" 2>/dev/null && ! smoke; then rebuild=1; fi
    [ $rebuild = 1 ] && add "rm -rf ~/.sapientaste/venv"
    { [ -z "$vv" ] || [ $rebuild = 1 ]; } && add "\"$BASE_PY\" -m venv ~/.sapientaste/venv"
    if [ -z "$vv" ] || [ $rebuild = 1 ] || ! "$PY" -c "import PIL, numpy, scipy, vtracer, resvg_py" 2>/dev/null; then
      add "~/.sapientaste/venv/bin/pip install --upgrade pip && ~/.sapientaste/venv/bin/pip install $PKGS"
    fi
    if [ $DETAIL = 1 ] && ! "$PY" -c "import pathops, shapely" 2>/dev/null; then add "~/.sapientaste/venv/bin/pip install $DPKGS"; fi
  fi
  [ -x "$BIN/vision_mask" ] || add "mkdir -p ~/.sapientaste/bin && xcrun swiftc -O \"$HERE/vision_mask.swift\" -o ~/.sapientaste/bin/vision_mask"
  printf "Sapientaste installs nothing itself. To add what is missing, run these in Terminal, then: sh \"%s/setup-visuals.sh\" --check\n%s" "$HERE" "$cmds"
  exit 1
fi
echo "usage: setup-visuals.sh --check | --commands [--detail]"; exit 2
