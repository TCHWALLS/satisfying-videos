#!/bin/sh
# Runs every suite, in parallel. Needs `lune` on PATH. Run from the castaway folder.
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d); rc=0
lune run tests/physics.luau water > "$T/0" 2>&1 || rc=1
go() { n=$1; shift; "$@" > "$T/$n" 2>&1 || echo "$n" >> "$T/failed"; }
go 1 lune run tests/physics.luau sand &
go 2 lune run tests/physics.luau beach &
go 3 lune run tests/play.luau pickup knapping &
go 4 lune run tests/play.luau felling death &
go 5 lune run tests/play.luau fire digging &
go 6 lune run tests/play.luau coconut swimming &
go 7 lune run tests/physics.luau erosion &
wait
cat "$T"/[0-9]*
[ -f "$T/failed" ] && rc=1
rm -rf "$T"; [ $rc = 0 ] && echo "EVERYTHING PASSED" || echo "SOMETHING FAILED"; exit $rc
