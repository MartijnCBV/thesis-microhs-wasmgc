const imports = {
    env: {
        print(value) {
            // print("wasm print:", value | 0);
        }
    }
};

const PROGRAM_DIR = "../progs";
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

for (const file of os.file.listDir(PROGRAM_DIR)) {
    if (!file.endsWith(".wasm"))
        continue;

    const path = PROGRAM_DIR + "/" + file;

    try {
        const bytes = os.file.readFile(path, "binary");
        const module = new WebAssembly.Module(bytes);
        const instance = new WebAssembly.Instance(module, imports);

        print(`Starting ${file}:`)

        for (let i = 0; i < WARMUP_RUNS; ++i) {
            instance.exports.main();
        
            if ((i + 1) % 10 === 0 || i + 1 === WARMUP_RUNS) {
                print(
                    `  ${i + 1}/${WARMUP_RUNS} warmup runs completed`
                );
            }
        }

        const times = [];

        for (let i = 0; i < MEASURED_RUNS; ++i) {
            gc();

            const start = performance.now();
            instance.exports.main();
            const end = performance.now();

            times.push(end - start);

            if ((i + 1) % 10 === 0 || i + 1 === MEASURED_RUNS) {
                print(
                    `  ${i + 1}/${MEASURED_RUNS} measured runs completed`
                );
            }
        }

        const result = {
            program: file,
            ...stats(times)
        };

        report.benchmarks.push(result);

        print(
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

print("===BEGIN_JSON_REPORT===");
print(JSON.stringify(report, null, 2));
print("===END_JSON_REPORT===");