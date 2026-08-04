use std::fs;
use std::env;
use wasmtime::*;

const RUNS: usize = 50;

fn main() -> anyhow::Result<()> {
    let args: Vec<String> = env::args().collect();
    dbg!(args);
    
    let path = env::args()
        .nth(1)
        .expect("Usage: benchmark <path-to-wasm>");

    let mut config = Config::default();

    config.cranelift_opt_level(OptLevel::Speed);
    config.wasm_gc(true);

    let engine = Engine::new(&config)?;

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


    for i in 0..RUNS {
        run.call(&mut store, ())?;
    }

    Ok(())
}
