#!/bin/sh

for js in ../progs-js/*.js; do
    rss=$(
        /usr/bin/time -v \
            node --expose-gc $js \
            2>&1 >/dev/null |
        awk -F': *' '/Maximum resident set size/ { print $2 }'
    )

    printf "%s: %s\n" "$(basename "$js")" "$rss"
done