"""Render aggregate-only plots of the exploratory methods extension."""

import argparse
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PCTS = [0, 5, 10, 15, 20]
LABELS = {
    "hedge1": "Hedge 2018 S1",
    "hedge2": "Hedge 2018 S2",
    "btsrw_standard": "Hedge 2019",
    "enkavi_holdout": "Enkavi holdout",
}


def render(data, out):
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    for name, q in data["full"].items():
        rows = q["rows"]
        (line,) = ax.plot(
            PCTS, [r["contrast_a"] for r in rows], marker="o", label=f"{LABELS[name]} (n={q['n']})"
        )
        low, high = np.asarray([r["simultaneous_a"] for r in rows]).T
        ax.fill_between(PCTS, low, high, color=line.get_color(), alpha=0.09)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set(
        xticks=PCTS,
        xlabel="Trim per tail (%)",
        ylabel="Flanker minus Stroop ICC(A,1) gain",
        title="Exploratory full-cell sensitivity",
    )
    ax.legend(loc="upper left", fontsize=9)
    fig.savefig(out / "trim-grid.png", dpi=180)
    plt.close(fig)
    for mode in ("available", "fixed80"):
        fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
        for ax, (name, q) in zip(axes.flat, data["budget"].items()):
            rows = q[mode]
            vals = []
            for row in rows:
                if row["budget"] == "full":
                    vals.append(row["contrasts_a"] or [np.nan] * 5)
                else:
                    vals.append([(row["trims"].get(str(p)) or {}).get("median", np.nan) for p in PCTS])
            a = np.asarray(vals, float)
            cmap = plt.get_cmap("RdBu_r").copy()
            cmap.set_bad("#eeeeee")
            image = ax.imshow(np.ma.masked_invalid(a), cmap=cmap, vmin=-0.2, vmax=0.2, aspect="auto")
            ax.set(
                xticks=range(5),
                xticklabels=PCTS,
                yticks=range(len(rows)),
                yticklabels=[f"{r['budget']} (n={r['n']})" for r in rows],
                title=LABELS[name],
                xlabel="Trim per tail (%)",
            )
            for i, j in np.ndindex(a.shape):
                ax.text(
                    j,
                    i,
                    f"{a[i, j]:+.2f}" if np.isfinite(a[i, j]) else "NA",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="white" if np.isfinite(a[i, j]) and abs(a[i, j]) > 0.13 else "black",
                )
        fig.colorbar(image, ax=axes.ravel().tolist(), label="Median contrast (full row: unthinned estimate)")
        fig.suptitle("Nested trial-budget subsampling | " + mode + " | 100 draws; descriptive, not CIs")
        fig.savefig(out / f"budget-{mode}.png", dpi=180)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    rows = [(LABELS[n], q["rows"][2]["contrast_a"], q["rows"][2]["ci95_a"]) for n, q in data["full"].items()]
    m = data["meta"]["random"]
    rows.append(("REML + modified HK (independence assumed)", m["mean"], m["ci95"]))
    for i, (_, v, ci) in enumerate(rows):
        ax.errorbar(
            v,
            i,
            xerr=[[v - ci[0]], [ci[1] - v]],
            fmt="D" if i == 4 else "o",
            capsize=3,
            color="#263c62" if i == 4 else "#497d91",
        )
    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set(
        yticks=range(len(rows)),
        yticklabels=[r[0] for r in rows],
        xlabel="ICC(A,1) gain contrast",
        title="Descriptive pooling, not independent confirmation",
    )
    ax.invert_yaxis()
    fig.savefig(out / "descriptive-pooling.png", dpi=180)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    render(json.loads(a.input.read_text(encoding="utf-8")), a.out)


if __name__ == "__main__":
    main()
