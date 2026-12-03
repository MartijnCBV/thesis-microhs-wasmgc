#!/bin/sh

for file in ./progs/*; do
  [ -f "$file" ] || continue
  wasm-opt "$file" -o "./progs-opt/$(basename "$file")" -O3 --enable-gc --enable-reference-types --enable-multivalue
done