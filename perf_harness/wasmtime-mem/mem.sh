#!/bin/sh
set -e

export RUSTFLAGS="-C target-cpu=native"

cargo build --release

for wasm in ../progs/*.wasm; do
    rss=$(
      /usr/bin/time -v \
          ./target/release/wasmtime_host "$wasm" \
              2>&1 >/dev/null |
          awk -F': *' '/Maximum resident set size/ { print $2 }'
    )

    printf "%s: %s\n" "$(basename "$wasm")" "$rss"
done