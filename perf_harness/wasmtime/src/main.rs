use serde::Serialize;
use std::fs;
use std::time::{Instant, SystemTime, UNIX_EPOCH};
use wasmtime::*;

const PROGRAM_DIR: &str = "../progs";
const WARMUP_RUNS: usize = 10;
const MEASURED_RUNS: usize = 50;

#[derive(Serialize)]
struct Stats {
    min: f64,
    max: f64,
    mean: f64,
    median: f64,
    stddev: f64,
    runs: usize,
    times_ms: Vec<f64>,
}

#[derive(Serialize)]
struct BenchmarkResult {
    program: String,

    #[serde(flatten)]
    stats: Option<Stats>,

    #[serde(skip_serializing_if = "Option::is_none")]
    error: Option<String>,
}

#[derive(Serialize)]
struct Report {
    timestamp: u64,
    warmup_runs: usize,
    measured_runs: usize,
    benchmarks: Vec<BenchmarkResult>,
}

fn calculate_stats(mut values: Vec<f64>) -> Stats {
    values.sort_by(|a, b| a.partial_cmp(b).unwrap());

    let mean = values.iter().sum::<f64>() / values.len() as f64;

    let variance = values
        .iter()
        .map(|v| {
            let diff = v - mean;
            diff * diff
        })
        .sum::<f64>()
        / values.len() as f64;

    let median = if values.len() % 2 == 0 {
        (values[values.len() / 2 - 1] +
         values[values.len() / 2]) / 2.0
    } else {
        values[values.len() / 2]
    };

    Stats {
        min: values[0],
        max: values[values.len() - 1],
        mean,
        median,
        stddev: variance.sqrt(),
        runs: values.len(),
        times_ms: values,
    }
}

fn main() -> anyhow::Result<()> {
    let mut config = Config::default();

    config.cranelift_opt_level(OptLevel::Speed);
    config.wasm_gc(true);

    let engine = Engine::new(&config)?;

    let timestamp = SystemTime::now()
        .duration_since(UNIX_EPOCH)?
        .as_secs();

    let mut benchmarks = Vec::new();

    for entry in fs::read_dir(PROGRAM_DIR)? {
        let entry = entry?;
        let path = entry.path();

        if path.extension().and_then(|e| e.to_str()) != Some("wasm") {
            continue;
        }

        let filename = path.file_name()
            .unwrap()
            .to_string_lossy()
            .to_string();

        println!("Starting {}", filename);

        let result: anyhow::Result<Stats> = (|| {
            let module = Module::from_file(&engine, &path)?;

            let mut store = Store::new(&engine, ());

            let mut linker = Linker::new(&engine);

            linker.func_wrap(
                "env",
                "print",
                |_x: i32| {
                    // disabled during benchmarking
                },
            )?;

            let instance = linker.instantiate(
                &mut store,
                &module,
            )?;

            let run =
                instance.get_typed_func::<(), ()>(
                    &mut store,
                    "main",
                )?;

            for i in 0..WARMUP_RUNS {
                run.call(&mut store, ())?;

                if (i + 1) % 10 == 0 ||
                   i + 1 == WARMUP_RUNS {
                    println!(
                        "  {}: {}/{} warmup runs completed",
                        filename,
                        i + 1,
                        WARMUP_RUNS
                    );
                }
            }

            let mut times = Vec::with_capacity(MEASURED_RUNS);

            for i in 0..MEASURED_RUNS {
                let start = Instant::now();

                run.call(&mut store, ())?;

                let elapsed =
                    start.elapsed()
                        .as_secs_f64() * 1000.0;

                times.push(elapsed);

                if (i + 1) % 10 == 0 ||
                   i + 1 == MEASURED_RUNS {
                    println!(
                        "  {}: {}/{} measured runs completed",
                        filename,
                        i + 1,
                        MEASURED_RUNS
                    );
                }
            }

            Ok(calculate_stats(times))
        })();

        match result {
            Ok(stats) => {
                println!(
                    "Finished {}: mean={:.3} ms median={:.3} ms",
                    filename,
                    stats.mean,
                    stats.median
                );

                benchmarks.push(BenchmarkResult {
                    program: filename,
                    stats: Some(stats),
                    error: None,
                });
            }

            Err(e) => {
                benchmarks.push(BenchmarkResult {
                    program: filename,
                    stats: None,
                    error: Some(e.to_string()),
                });
            }
        }
    }

    let report = Report {
        timestamp,
        warmup_runs: WARMUP_RUNS,
        measured_runs: MEASURED_RUNS,
        benchmarks,
    };

    let output = format!("report-{}.json", timestamp);

    fs::write(
        &output,
        serde_json::to_string_pretty(&report)?,
    )?;

    println!(
        "\nBenchmark report written to {}",
        output
    );

    Ok(())
}
