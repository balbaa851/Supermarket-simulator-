#!/usr/bin/env bash
# Downloads three.js r128 into www/lib so the game works fully offline.
set -e
cd "$(dirname "$0")"
mkdir -p www/lib
[ -s www/lib/three.min.js ] || curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js -o www/lib/three.min.js
echo "three.js ready"
