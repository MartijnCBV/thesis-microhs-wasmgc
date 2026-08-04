#!/bin/sh
set -e

export RUSTFLAGS="-C target-cpu=native"

cargo build --release

exec ./target/release/wasmtime_host