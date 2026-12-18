#!/bin/sh
# Sapientaste · design kit — everything a new Mac needs so Claude Code / Codex design with real taste:
# detailed SVG art (cel shadows, clean paths), colour checks, simulator captures, recordings.
#   sh setup-kit.sh --check     → one line per missing piece: name · what it unlocks · how it installs (exit 1 if any)
#   sh setup-kit.sh --install   → installs everything it can in one go, then re-checks
# What it covers:
#   · Xcode + an iOS Simulator runtime (App Store: the person installs it; this script only checks)
#   · Homebrew (the person runs the one-line installer from https://brew.sh; this script only checks)
#   · Homebrew formulas: xcodegen (SwiftUI projects), ffmpeg (recordings), resvg (render SVG to check it),
#     potrace (one-colour tracing), node (svgo)
#   · the visuals venv in ~/.sapientaste: setup-visuals.sh --install --detail
#     (Pillow, numpy, scipy, vtracer, resvg-py, skia-pathops, shapely, svgo, vision_mask)
# Optional, never installed here: Inkscape (heavy stroke-to-path), a ChatGPT account (backup art).
HERE="$(cd "$(dirname "$0")" && pwd)"
missing=""
need() { missing="$missing$1 · $2 · $3
"; }
xcode-select -p >/dev/null 2>&1 || need "Xcode" "run and check your screens in the iOS Simulator" "install Xcode from the App Store, open it once"
if xcode-select -p >/dev/null 2>&1 && ! xcrun simctl list runtimes 2>/dev/null | grep -q iOS; then
  need "iOS Simulator runtime" "run your app on a simulated iPhone" "Xcode → Settings → Components → iOS"
fi
HAVE_BREW=0; command -v brew >/dev/null 2>&1 && HAVE_BREW=1
[ $HAVE_BREW = 1 ] || need "Homebrew" "installs the tools below" "paste the one line from https://brew.sh into Terminal"
for f in xcodegen ffmpeg resvg potrace node; do
  case $f in node) bin=npm;; *) bin=$f;; esac
  case $f in # kept out of $( ): macOS /bin/sh cannot parse a case pattern inside it
    xcodegen) why="creates SwiftUI projects";;
    ffmpeg) why="records and trims screen videos";;
    resvg) why="renders SVG art back to PNG to check it";;
    potrace) why="traces one-colour line art";;
    node) why="runs svgo, which cleans SVG paths";;
  esac
  command -v $bin >/dev/null 2>&1 || need "$f" "$why" "brew install $f"
done
vis=$(sh "$HERE/setup-visuals.sh" --check --detail 2>/dev/null) || need "visuals kit" "detailed SVG art with cel shadows, clean traces, colour checks" "sh setup-visuals.sh --install --detail"

if [ "$1" = "--check" ] || [ -z "$1" ]; then
  if [ -z "$missing" ]; then echo "Sapientaste design kit: all set"; exit 0; fi
  printf "missing:\n%s" "$missing"; exit 1
fi
if [ "$1" = "--install" ]; then
  if [ $HAVE_BREW = 1 ]; then
    for f in xcodegen ffmpeg resvg potrace node; do
      case $f in node) bin=npm;; *) bin=$f;; esac
      command -v $bin >/dev/null 2>&1 || brew install $f
    done
  else
    echo "Homebrew is missing: install it from https://brew.sh (one line in Terminal), then run this again. Doing the rest now."
  fi
  sh "$HERE/setup-visuals.sh" --install --detail >/dev/null 2>&1 || true
  exec sh "$0" --check
fi
echo "usage: setup-kit.sh --check | --install"; exit 2
