#!/bin/sh

timestamp=$(date +%s)
outfile="emscripten.json"

(
  echo "{"
  echo "  \"timestamp\": $timestamp,"
  echo "  \"warmup_runs\": 10,"
  echo "  \"measured_runs\": 50,"
  echo "  \"benchmarks\": ["

  first=true

  for file in ./progs-js/*; do
    [ -f "$file" ] || continue

    tmp=$(mktemp)

    node --expose-gc "$file" >"$tmp" 2>&1

    if ! $first; then
      echo ","
    fi
    first=false

    sed -n '/===BEGIN_JSON_REPORT===/,/===END_JSON_REPORT===/p' "$tmp" \
      | sed '1d;$d'

    echo "Report extracted from $file" >&2

    rm -f "$tmp"
  done

  echo
  echo "  ]"
  echo "}"
) >"$outfile"

echo "Report written to $outfile"