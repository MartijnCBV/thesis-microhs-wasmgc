package com.martijnvoorwinden.chicorytest;

// import com.dylibso.chicory.runtime.ExportFunction;
// import com.dylibso.chicory.wasm.types.Value;
// import com.dylibso.chicory.wasm.Parser;
// import com.dylibso.chicory.runtime.Instance;
// import com.dylibso.chicory.runtime.HostFunction;
// import com.dylibso.chicory.wasm.types.ValType;
// import com.dylibso.chicory.wasm.types.FunctionType;
// import com.dylibso.chicory.runtime.ImportValues;
// import com.dylibso.chicory.runtime.Store;
// import com.dylibso.chicory.compiler.MachineFactoryCompiler;
// import java.io.File;
// import java.util.List;

// public class App {
//     public static void main(String[] args) {
//         var module = Parser.parse(new File("./Fibss.wasm"));

//         var print = new HostFunction(
//             "env", 
//             "print", 
//             FunctionType.of(List.of(ValType.I32), List.of()),
//             (Instance instance, long... as) -> {
//                 System.out.println(as[0]);
//                 return null;
//             }
//         );
//         var store = new Store();
//         store.addFunction(print);

//         var imports = ImportValues.builder()
//             .addFunction(print)
//             .build();

//         Instance instance = Instance.builder(module)
//             .withMachineFactory(MachineFactoryCompiler::compile)
//             .withImportValues(imports)
//             .build();
//         // store.instantiate("fib", module);
//         ExportFunction wasmMain = instance.export("main");
//         var result = wasmMain.apply();
//     }
// }


import com.dylibso.chicory.runtime.ExportFunction;
import com.dylibso.chicory.runtime.HostFunction;
import com.dylibso.chicory.runtime.Instance;
import com.dylibso.chicory.runtime.ImportValues;
import com.dylibso.chicory.wasm.Parser;
import com.dylibso.chicory.wasm.types.FunctionType;
import com.dylibso.chicory.wasm.types.ValType;
import com.dylibso.chicory.compiler.MachineFactoryCompiler;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

public class App {
    static final String PROGRAM_DIR = "../progs";
    static final int WARMUP_RUNS = 10;
    static final int MEASURED_RUNS = 50;

    static class Benchmark {
        public String program;
        public double min;
        public double max;
        public double mean;
        public double median;
        public double stddev;
        public int runs;
        public List<Double> times_ms;
        public String error;
    }

    static class Report {
        public long timestamp;
        public int warmup_runs;
        public int measured_runs;
        public List<Benchmark> benchmarks = new ArrayList<>();
    }

    static void stats(Benchmark b, List<Double> values) {
        List<Double> sorted = new ArrayList<>(values);
        Collections.sort(sorted);

        double mean = values.stream()
                .mapToDouble(x -> x)
                .average()
                .orElse(0);

        double variance = values.stream()
                .mapToDouble(x -> {
                    double d = x - mean;
                    return d * d;
                })
                .average()
                .orElse(0);

        double median;

        if (sorted.size() % 2 == 0) {
            median = (sorted.get(sorted.size() / 2 - 1)
                    + sorted.get(sorted.size() / 2)) / 2;
        } else {
            median = sorted.get(sorted.size() / 2);
        }

        b.min = sorted.get(0);
        b.max = sorted.get(sorted.size() - 1);
        b.mean = mean;
        b.median = median;
        b.stddev = Math.sqrt(variance);
        b.runs = values.size();
        b.times_ms = values;
    }

    static Instance createInstance(File file) {
        var module = Parser.parse(file);

        var print = new HostFunction(
                "env",
                "print",
                FunctionType.of(
                        List.of(ValType.I32),
                        List.of()
                ),
                (Instance instance, long... args) -> {
                    // disabled during benchmarking
                    return null;
                }
        );

        var imports = ImportValues.builder()
            .addFunction(print)
            .build();

        Instance instance = Instance.builder(module)
            .withMachineFactory(MachineFactoryCompiler::compile)
            .withImportValues(imports)
            .build();

        return instance;
    }

    public static void main(String[] args) throws Exception {

        Report report = new Report();
        report.timestamp = System.currentTimeMillis() / 1000;
        report.warmup_runs = WARMUP_RUNS;
        report.measured_runs = MEASURED_RUNS;


        File dir = new File(PROGRAM_DIR);

        for (File file : Objects.requireNonNull(dir.listFiles())) {

            if (!file.getName().endsWith(".wasm"))
                continue;

            System.out.println("Starting " + file.getName());

            Benchmark benchmark = new Benchmark();
            benchmark.program = file.getName();

            try {
                Instance instance = createInstance(file);

                ExportFunction main =
                        instance.export("main");


                for (int i = 0; i < WARMUP_RUNS; i++) {
                    main.apply();

                    if ((i + 1) % 10 == 0 ||
                        i + 1 == WARMUP_RUNS) {

                        System.out.println(
                            "  " + file.getName()
                            + ": "
                            + (i + 1)
                            + "/"
                            + WARMUP_RUNS
                            + " warmup runs completed"
                        );
                    }
                }


                List<Double> times =
                        new ArrayList<>();

                for (int i = 0; i < MEASURED_RUNS; i++) {

                    long start = System.nanoTime();

                    main.apply();

                    long end = System.nanoTime();
                    double ms = (end - start) / 1_000_000.0;

                    times.add(ms);

                    if ((i + 1) % 10 == 0 ||
                        i + 1 == MEASURED_RUNS) {

                        System.out.println(
                            "  " + file.getName()
                            + ": "
                            + (i + 1)
                            + "/"
                            + MEASURED_RUNS
                            + " measured runs completed"
                        );
                    }
                }

                stats(benchmark, times);

                System.out.printf(
                        "Finished %s: mean=%.3f ms median=%.3f ms%n",
                        file.getName(),
                        benchmark.mean,
                        benchmark.median
                );

            } catch (Exception e) {
                benchmark.error = e.toString();
            }

            report.benchmarks.add(benchmark);
        }


        ObjectMapper mapper = new ObjectMapper();
        mapper.enable(SerializationFeature.INDENT_OUTPUT);

        String json = mapper.writeValueAsString(report);

        String output =
                "report-" + report.timestamp + ".json";

        Files.writeString(
                Path.of(output),
                json
        );

        System.out.println(
                "\nBenchmark report written to "
                + output
        );
    }
}
