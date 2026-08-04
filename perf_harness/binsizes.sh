#!/bin/sh

BASE=$(pwd)

DIRS="
./progs
./progs-native
./progs-js
"

TMP=$(mktemp)

for dir in $DIRS; do
    (
        cd "$dir" || exit 1
        stat -c "%n,%s" * |
        while IFS=, read -r file size; do
            name=${file%.*}
            echo "$name,$(basename "$dir"),$size"
        done
    )
done > "$TMP"

{
    echo "Program,WASM,Emscripten,Native"

    cut -d, -f1 "$TMP" | sort -u | while read -r program; do
        wasm=$(awk -F, -v p="$program" '$1==p && $2=="progs" {print $3}' "$TMP")
        emscripten=$(awk -F, -v p="$program" '$1==p && $2=="progs-js" {print $3}' "$TMP")
        native=$(awk -F, -v p="$program" '$1==p && $2=="progs-native" {print $3}' "$TMP")
        echo "$program,$wasm,$emscripten,$native"
    done
} > sizes.csv

rm "$TMP"

echo "Created sizes.csv"