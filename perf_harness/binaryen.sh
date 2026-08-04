#!/bin/sh

for file in ./progs/*; do
  [ -f "$file" ] || continue
  wasm-opt "$file" -o "./progs-opt/$(basename "$file")" -O4 --enable-gc --enable-reference-types --enable-multivalue
done