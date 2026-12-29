#!/bin/bash
# Puts the files of the game into the app. Xcode runs this at every build, so the app always holds the game as it is in this repository.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="$TARGET_BUILD_DIR/$UNLOCALIZED_RESOURCES_FOLDER_PATH/game"
rm -rf "$OUT"
mkdir -p "$OUT/assets/tex" "$OUT/assets/clips"
cp -R index.html css js fonts vendor "$OUT/"
cp -R assets/mesh assets/ui "$OUT/assets/"
cp assets/clips/*.webp "$OUT/assets/clips/" # the films themselves stay on the web site
cp -R assets/tex/s assets/tex/l "$OUT/assets/tex/"
cd "$OUT"
rm -f css/pad.css js/pad.js js/props.js vendor/rapier.es.js assets/ui/cover.jpg # only the web site needs these
find . -name .DS_Store -delete
if command -v xattr >/dev/null; then xattr -cr .; fi # notes of the Finder and of iCloud, the signing refuses them
