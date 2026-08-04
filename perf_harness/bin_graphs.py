#!/usr/bin/env python3

import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")


def savefig(path):
    plt.tight_layout()
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()


def plot_sizes(csv_file):
    df = pd.read_csv(csv_file)

    runtimes = list(df.columns[1:])

    data = df.set_index("Program")
    normalized = data.div(data.min(axis=1), axis=0)

    colors = dict(
        zip(
            sorted(runtimes),
            sns.color_palette("tab10", len(runtimes))
        )
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    group_height = 0.8
    bar_height = group_height / len(runtimes)

    legend_handles = {}

    for i, program in enumerate(normalized.index):
        values = normalized.loc[program].sort_values()

        start = i - group_height / 2

        for j, (runtime, value) in enumerate(values.items()):
            y = start + j * bar_height

            bar = ax.barh(
                y,
                value,
                height=bar_height,
                color=colors[runtime],
                label=runtime,
            )

            legend_handles[runtime] = bar[0]

            ax.text(
                value,
                y,
                f" {value:.2f}×",
                va="center",
                ha="left",
                fontsize=8,
            )

    ax.set_yticks(range(len(normalized.index)))
    ax.set_yticklabels(normalized.index)
    # ax.set_xlabel("Relative binary size")
    ax.set_xlabel("Relative Maximum Resident Set Size")
    ax.set_ylabel("Benchmark Program")

    ax.invert_yaxis()

    ax.legend(
        handles=[legend_handles[r] for r in sorted(runtimes)],
        labels=sorted(runtimes),
        title="MicroHs Backend",
    )

    savefig(csv_file.with_suffix(".png"))


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 plot_sizes.py sizes.csv")
        sys.exit(1)

    csv_file = Path(sys.argv[1])

    if not csv_file.exists():
        print(f"File not found: {csv_file}")
        sys.exit(1)

    plot_sizes(csv_file)

    print(f"Saved {csv_file.with_suffix('.png')}")


if __name__ == "__main__":
    main()