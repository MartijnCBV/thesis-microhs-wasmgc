#!/bin/sh

JS=/home/cru/thesis/perf_harness/spidermonkey/firefox/obj-x86_64-pc-linux-gnu/dist/bin/js

timestamp=$(date +%s)
outfile="report-${timestamp}.json"

tmp=$(mktemp)

"$JS" "main.js" "--wasm-gc" "--wasm-compiler=ion" "--no-wasm-baseline" | tee "$tmp"

sed -n '/===BEGIN_JSON_REPORT===/,/===END_JSON_REPORT===/p' "$tmp" \
    | sed '1d;$d' > "$outfile"

echo "Report written to $outfile"

rm "$tmp"