#!/bin/sh

set -e

mkdir -p ./progs

cd ./progs-hs

for hs in ./*.hs; do
    # [ -e "$hs" ] || continue

    name=$(basename "$hs" .hs)
    mhs "$name.hs" "-o$name.wat"
    mhs "$name.hs" "-o$name"
    # mhs "-temscripten" "$name.hs" "-o$name.js"
    mv "$name" "../progs-native/"
    # mv "$name.js" "../progs-js/"
    cd ../
    wasm -d "./progs-hs/$name.wat" -o "./progs/$name.wasm" -j
    cd ./progs-hs
done