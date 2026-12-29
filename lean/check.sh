#!/bin/sh
# Run from anywhere with the pinned Lean release on PATH.
# Keep the toolchain selection in the source directory for elan.
set -eu
cd "$(dirname "$0")"
lean=$(command -v lean)
checker=$(command -v leanchecker)
"$lean" --version
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export LEAN_NUM_THREADS=1 LEAN_PATH="$work"
for m in Rows SixTotals OddParts PartEnds Repeated Pairs TwoParts Conclusion Single
do
    echo "Checking $m"
    "$lean" -j1 -o "$work/$m.olean" "$m.lean" >"$work/$m.log" || {
        cat "$work/$m.log"
        exit 1
    }
    cat "$work/$m.log"
    if grep -Eq 'sorryAx|warning:|error:' "$work/$m.log"
    then
        exit 1
    fi
done
# Replay the declarations of these nine named modules. Do not scan
# the current project or invoke a dependency downloader.
for m in Rows SixTotals OddParts PartEnds Repeated Pairs TwoParts Conclusion Single
do
    "$checker" -v "$m"
done
echo "All checks passed."
