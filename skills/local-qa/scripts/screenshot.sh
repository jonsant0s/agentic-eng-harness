#!/bin/bash
# Usage: screenshot.sh <html_file> <png_file> [width,height]
# Renders a local HTML file with headless Chrome. Set CHROME to your Chrome/Chromium binary
# (default: the macOS app path). Chrome can hang after writing the file, so it is killed once
# the PNG appears (or after 25s).
set -u
html="$1"; png="$2"; size="${3:-720,1100}"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
profile="$(mktemp -d)"
rm -f "$png"
"$chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$profile" \
  --window-size="$size" --screenshot="$png" "file://$(cd "$(dirname "$html")" && pwd)/$(basename "$html")" >/dev/null 2>&1 &
pid=$!
for _ in $(seq 1 50); do
  [ -s "$png" ] && sleep 1 && break
  kill -0 "$pid" 2>/dev/null || break
  sleep 0.5
done
pkill -f "$profile" 2>/dev/null
wait "$pid" 2>/dev/null
rm -rf "$profile"
[ -s "$png" ] && echo "$png" || { echo "screenshot failed" >&2; exit 1; }
