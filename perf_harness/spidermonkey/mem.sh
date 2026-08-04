#!/bin/sh

JS=/home/cru/thesis/perf_harness/spidermonkey/firefox/obj-x86_64-pc-linux-gnu/dist/bin/js

for wasm in ../progs/*.wasm; do
    rss=$(
        /usr/bin/time -v \
            "$JS" mem.js "$wasm" \
            --wasm-gc \
            --wasm-compiler=ion \
            --no-wasm-baseline \
            2>&1 >/dev/null |
        awk -F': *' '/Maximum resident set size/ { print $2 }'
    )

    printf "%s: %s\n" "$(basename "$wasm")" "$rss"
done