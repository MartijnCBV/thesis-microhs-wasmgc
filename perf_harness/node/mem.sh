#!/bin/sh

for wasm in ../progs/*.wasm; do
    rss=$(
        /usr/bin/time -v \
            node --expose-gc mem.js "$wasm" \
            2>&1 >/dev/null |
        awk -F': *' '/Maximum resident set size/ { print $2 }'
    )

    printf "%s: %s\n" "$(basename "$wasm")" "$rss"
done