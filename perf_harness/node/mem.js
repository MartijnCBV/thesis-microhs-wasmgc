#!/usr/bin/env node

"use strict";

const fs = require("fs");

const imports = {
    env: {
        print(value) {
            // print("wasm print:", value | 0);
        }
    }
};

const wasmPath = process.argv[2]
const bytes = fs.readFileSync(wasmPath);
const mod = new WebAssembly.Module(bytes);
const instance = new WebAssembly.Instance(mod, imports);
const runs = 50

for (let i = 0; i < runs; ++i) {
    instance.exports.main();
}
