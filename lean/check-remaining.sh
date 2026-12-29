#!/bin/sh
# This check includes the later reduction to one permutation of order 3.
# Keep the sources and check.sh as distributed in which-way-round.zip.
set -eu
cd "$(dirname "$0")"
export LEAN_NUM_THREADS=1
lean --version
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export LEAN_PATH="$work"
for m in Rows SixTotals OddParts PartEnds Repeated Pairs TwoParts Conclusion Single Remaining
do
    echo "Checking $m"
    lean -j1 -o "$work/$m.olean" "$m.lean" >"$work/$m.log" || {
        cat "$work/$m.log"
        exit 1
    }
    cat "$work/$m.log"
    if grep -Eq 'sorryAx|warning:|error:' "$work/$m.log"
    then
        exit 1
    fi
    leanchecker -v "$m"
done
echo "All checks passed."
