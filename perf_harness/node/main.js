#!/usr/bin/env node

"use strict";

const fs = require("fs");
const path = require("path");
const { performance } = require("perf_hooks");

const imports = {
    env: {
        print(value) {
            // console.log("wasm print:", value | 0);
        }
    }
};

const PROGRAM_DIR = path.join(__dirname, "../progs");
const WARMUP_RUNS = 10;
const MEASURED_RUNS = 50;

function stats(values) {
    const sorted = values.slice().sort((a, b) => a - b);

    const sum = values.reduce((a, b) => a + b, 0);
    const avg = sum / values.length;

    const variance =
        values.reduce((a, x) => a + (x - avg) * (x - avg), 0) /
        values.length;

    const median =
        sorted.length & 1
            ? sorted[(sorted.length - 1) / 2]
            : (sorted[sorted.length / 2 - 1] +
               sorted[sorted.length / 2]) / 2;

    return {
        min: sorted[0],
        max: sorted[sorted.length - 1],
        mean: avg,
        median,
        stddev: Math.sqrt(variance),
        runs: values.length,
        times_ms: values
    };
}

const timestamp = Date.now();

const report = {
    timestamp,
    warmup_runs: WARMUP_RUNS,
    measured_runs: MEASURED_RUNS,
    benchmarks: []
};

const files = fs.readdirSync(PROGRAM_DIR);

for (const file of files) {
    if (!file.endsWith(".wasm")) {
        continue;
    }

    const wasmPath = path.join(PROGRAM_DIR, file);

    try {
        const bytes = fs.readFileSync(wasmPath);

        const module = new WebAssembly.Module(bytes);
        const instance = new WebAssembly.Instance(module, imports);

        console.log(`Starting ${file}:`);

        for (let i = 0; i < WARMUP_RUNS; ++i) {
            instance.exports.main();

            if ((i + 1) % 10 === 0 || i + 1 === WARMUP_RUNS) {
                console.log(
                    `  ${i + 1}/${WARMUP_RUNS} warmup runs completed`
                );
            }
        }

        const times = [];

        for (let i = 0; i < MEASURED_RUNS; ++i) {
            if (typeof global.gc === "function") {
                global.gc();
            }

            const start = performance.now();
            instance.exports.main();
            const end = performance.now();

            times.push(end - start);

            if ((i + 1) % 10 === 0 || i + 1 === MEASURED_RUNS) {
                console.log(
                    `  ${i + 1}/${MEASURED_RUNS} measured runs completed`
                );
            }
        }

        const result = {
            program: file,
            ...stats(times)
        };

        report.benchmarks.push(result);

        console.log(
            `Finished ${file}: ` +
            `mean=${result.mean.toFixed(3)} ms ` +
            `median=${result.median.toFixed(3)} ms`
        );
    } catch (e) {
        report.benchmarks.push({
            program: file,
            error: String(e)
        });
    }
}

console.log("===BEGIN_JSON_REPORT===");
console.log(JSON.stringify(report, null, 2));
console.log("===END_JSON_REPORT===");