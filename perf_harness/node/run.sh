#!/bin/sh

timestamp=$(date +%s)
outfile="report-${timestamp}.json"

tmp=$(mktemp)

node --expose-gc main.js | tee "$tmp"

sed -n '/===BEGIN_JSON_REPORT===/,/===END_JSON_REPORT===/p' "$tmp" \
    | sed '1d;$d' > "$outfile"

echo "Report written to $outfile"

rm "$tmp"