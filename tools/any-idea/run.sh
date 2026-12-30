#!/usr/bin/env bash
# Run the any-idea skill's shoot.py / render.py in the cloud container.
#   tools/any-idea/run.sh shoot  films/one-honest-step "15.8:0"
#   tools/any-idea/run.sh render films/one-honest-step --seconds 18
# The page loads three.js from a CDN that is blocked here, so this works on a temporary copy that uses a local
# three.js (THREE_DIR, the unpacked npm package three@0.187.0). It runs as an ordinary user, because the browser
# keeps its sandbox only when it is not root. Pictures and video are copied back into the project.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SKILL="${ANY_IDEA_SKILL:-$ROOT/any-idea-repo/skills/any-idea}"
: "${THREE_DIR:?set THREE_DIR to the unpacked three@0.187.0 npm package}"
what=$1; project=$(cd "$2" && pwd); shift 2
tmp=$(mktemp -d /tmp/anyidea-XXXXXX); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/p/vendor" "$tmp/tmp"
sed 's#https://cdn.jsdelivr.net/npm/three@0.187.0/#./vendor/#g' "$project/index.html" > "$tmp/p/index.html"
[ -d "$project/art" ] && cp -r "$project/art" "$tmp/p/art"
cp -r "$THREE_DIR/build" "$tmp/p/vendor/build"; mkdir -p "$tmp/p/vendor/examples"; cp -r "$THREE_DIR/examples/jsm" "$tmp/p/vendor/examples/jsm"
# no graphics card here: ask the browser for software WebGL (its sandbox stays on)
printf '#!/bin/sh\nexec "%s" --use-angle=swiftshader --enable-unsafe-swiftshader "$@"\n' \
  "$(readlink -f /opt/pw-browsers/chromium_headless_shell)" > "$tmp/headless-shell-software"
chmod 755 "$tmp/headless-shell-software"
chown -R nobody "$tmp"
code=0
TMPDIR="$tmp/tmp" HOME=/nonexistent PYTHONDONTWRITEBYTECODE=1 \
ANY_IDEA_BROWSER="$tmp/headless-shell-software" \
  runuser -u nobody -- python3 "$SKILL/scripts/$what.py" "$tmp/p" "$@" | sed "s#$tmp/p#$project#g" || code=$?
mkdir -p "$project/shots"; cp "$tmp"/p/shots/*.png "$project/shots/" 2>/dev/null || true
cp "$tmp"/p/*.mp4 "$project/" 2>/dev/null || true
exit $code
