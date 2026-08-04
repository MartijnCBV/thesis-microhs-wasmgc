#!/usr/bin/env python3

import json
import sys
from pathlib import Path
import statistics

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, FixedLocator
import seaborn as sns


sns.set_theme(style="whitegrid")


def calc_stats(runtime_name ,benchmark):
    times = benchmark["times_ms"]
    median = statistics.median(times)
    filtered_times = [t for t in times if t > median / 4]
    return {
        "runtime": runtime_name,
        "program": benchmark["program"],
        "mean": statistics.mean(filtered_times),
        "median": statistics.median(filtered_times),
        "stddev": statistics.stdev(filtered_times) if len(filtered_times) > 1 else 0.0,
        "min": min(filtered_times),
        "max": max(filtered_times),
        "times": filtered_times,
    }

def load_reports(result_dir):
    reports = []

    for path in sorted(Path(result_dir).glob("*.json")):
        with open(path) as f:
            data = json.load(f)

        runtime_name = path.stem

        for benchmark in data.get("benchmarks", []):
            if benchmark.get("error") is not None:
                continue

            if not benchmark.get("times_ms"):
                continue

            # if "opt" not in benchmark.get("program") :
            #     continue

            reports.append(calc_stats(runtime_name, benchmark))

    return pd.DataFrame(reports)


def savefig(path):
    plt.tight_layout()
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()


def normalize_per_benchmark(pivot):
    return pivot.div(pivot.min(axis=1), axis=0)


def plot_sorted_grouped_bars(data, errors, out, filename, ylabel, title, annotate=False):
    programs = data.index
    runtimes = sorted(data.columns)

    colors = dict(
        zip(
            runtimes,
            sns.color_palette("tab10", len(runtimes))
        )
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    group_height = 0.8
    bar_height = group_height / len(runtimes)

    legend_handles = {}

    for i, program in enumerate(programs):
        values = data.loc[program].dropna().sort_values()

        if values.empty:
            continue

        n = len(values)
        bar_height = group_height / n
        start = i - group_height / 2

        for j, (runtime, value) in enumerate(values.items()):
            y = start + j * bar_height

            err = None
            if errors is not None:
                err = errors.loc[program, runtime]
                if pd.isna(err):
                    err = None

            bar = ax.barh(
                y,
                value,
                height=bar_height,
                color=colors[runtime],
                label=runtime,
                xerr=err,
                capsize=4,
                ecolor="black",
                error_kw={"elinewidth": 1},
            )

            legend_handles[runtime] = bar[0]

            if annotate:
                ax.text(
                    value,
                    y,
                    f" {value:.2f}x",
                    va="center",
                    ha="left",
                    fontsize=8,
                )


    ax.set_yticks(range(len(programs)))
    ax.set_yticklabels(programs)
    ax.set_xlabel(ylabel)
    ax.set_ylabel("Benchmark")

    ax.set_xscale("log")
    # ax.set_xticks([1, 2, 4, 8, 16, 32, 64, 128, 256, 512])
    ax.set_xticks([1, 2, 4, 8, 16, 32])
    ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())

    ax.invert_yaxis()

    ax.legend(
        handles=[legend_handles[r] for r in runtimes],
        labels=runtimes,
        # title="MicroHs Backend",
        title="Runtime",
    )

    savefig(out / filename)

def plot_violin_distribution(df, out):
    rows = []

    for _, row in df.iterrows():
        if not row["times"]:
            continue

        for t in row["times"]:
            rows.append({
                "runtime": row["runtime"],
                "program": row["program"],
                "time_ms": t,
            })

    if not rows:
        return

    expanded = pd.DataFrame(rows)

    # plt.figure(figsize=(max(10, len(expanded["program"].unique()) * 0.8), 8))
    n_programs = expanded["program"].nunique()
    height_per_program = 2

    plt.figure(figsize=(
        10,
        max(6, n_programs * height_per_program),
    ))

    ax = sns.violinplot(
        data=expanded,
        x="program",
        y="time_ms",
        hue="runtime",
        inner="box",
        cut=0,
        density_norm="width",
        alpha=0.3,
        zorder=1,
    )

    sns.stripplot(
        data=expanded,
        x="program",
        y="time_ms",
        hue="runtime",
        dodge=True,
        jitter=0.3,
        size=3,
        # alpha=0.7,
        edgecolor="black",
        linewidth=0.3,
        ax=ax,
        zorder=0,
    )

    handles, labels = ax.get_legend_handles_labels()
    n = expanded["runtime"].nunique()
    ax.legend(handles[:n], labels[:n], title="MicroHs Backend")

    ax.set_yscale("log", base=2)

    min_exp = int(np.floor(np.log2(expanded["time_ms"].min())))
    max_exp = int(np.ceil(np.log2(expanded["time_ms"].max())))
    ticks = 2.0 ** np.arange(min_exp, max_exp + 1)

    ax.yaxis.set_major_locator(FixedLocator(ticks))

    def log2_formatter(y, pos):
        if y <= 0:
            return ""

        exp = np.log2(y)
        if np.isclose(exp, round(exp)):
            exp = int(round(exp))
            return rf"$2^{{{exp}}}$ ({y:g})"

        return ""

    ax.yaxis.set_major_formatter(FuncFormatter(log2_formatter))

    plt.xticks(rotation=45, ha="right")
    ax.set_xlabel("")
    ax.set_ylabel("Execution time (ms)")
    ax.set_title("Execution time distribution (log₂ scale)")

    savefig(out / "runtime_violin.png")

def plot_normalized_mean(df, out):
    mean_pivot = df.pivot(
        index="program",
        columns="runtime",
        values="mean",
    )

    stddev_pivot = df.pivot(
        index="program",
        columns="runtime",
        values="stddev",
    )

    baseline = mean_pivot.min(axis=1, skipna=True)

    normalized_mean = mean_pivot.div(baseline, axis=0)
    normalized_stddev = stddev_pivot.div(baseline, axis=0)

    plot_sorted_grouped_bars(
        normalized_mean,
        normalized_stddev,
        out,
        "normalized_mean.png",
        "Relative execution time (logarithmic)",
        "Normalized mean execution time\n(lower is better)",
        annotate=True,
    )


def plot_median(df, out):
    pivot = df.pivot(
        index="program",
        columns="runtime",
        values="median"
    )

    normalized = normalize_per_benchmark(pivot)

    plot_sorted_grouped_bars(
        normalized,
        None,
        out,
        "normalized_median.png",
        "Relative execution time",
        "Normalized median runtime\n(lower is better)",
        annotate=True
    )


def plot_distribution(df, out):
    rows = []

    for _, row in df.iterrows():
        if not row["times"]:
            continue

        for t in row["times"]:
            rows.append({
                "runtime": row["runtime"],
                "program": row["program"],
                "time_ms": t,
            })

    if not rows:
        return

    expanded = pd.DataFrame(rows)

    n_programs = expanded["program"].nunique()
    height_per_program = 2

    plt.figure(figsize=(
        10,
        max(6, n_programs * height_per_program),
    ))

    ax = sns.boxplot(
        data=expanded,
        x="program",
        y="time_ms",
        hue="runtime",
    )

    ax.set_yscale("log", base=2)

    min_exp = int(np.floor(np.log2(expanded["time_ms"].min())))
    max_exp = int(np.ceil(np.log2(expanded["time_ms"].max())))
    ticks = 2.0 ** np.arange(min_exp, max_exp + 1)

    ax.yaxis.set_major_locator(FixedLocator(ticks))

    def log2_formatter(y, pos):
        if y <= 0:
            return ""

        exp = np.log2(y)
        if np.isclose(exp, round(exp)):
            exp = int(round(exp))
            return rf"$2^{{{exp}}}$ ({y:g})"

        return ""

    ax.yaxis.set_major_formatter(FuncFormatter(log2_formatter))

    ax.set_title("Execution time distribution")
    ax.set_ylabel("Time (ms)")
    ax.set_xlabel("")

    savefig(out / "runtime_distribution.png")


def main():
    if len(sys.argv) != 2:
        print(
            "Usage: python3 generate_graphs.py RESULT_DIR"
        )
        sys.exit(1)

    result_dir = Path(sys.argv[1])

    if not result_dir.exists():
        print(f"Directory does not exist: {result_dir}")
        sys.exit(1)

    df = load_reports(result_dir)

    if df.empty:
        print("No benchmark data found")
        sys.exit(1)

    out = result_dir / "graphs"
    out.mkdir(exist_ok=True)

    plot_normalized_mean(df, out)
    plot_median(df, out)
    plot_distribution(df, out)
    plot_violin_distribution(df, out)

    print(f"Generated graphs in {out}")


if __name__ == "__main__":
    main()