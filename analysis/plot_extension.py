"""Publication-oriented plots generated only from aggregate external-check results."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.switch_backend("Agg")

ROOT = Path(__file__).resolve().parents[1]


def draw():
    x = json.loads((ROOT/"analysis/epic-extension-results.json").read_text(encoding="utf-8"))
    y = json.loads((ROOT/"analysis/enkavi-extension-results.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 6.9), layout="constrained")
    fig.suptitle("Trimming does not uniformly improve retest performance", fontweight="bold")
    a, b = axes
    task = ["flanker", "stroop"]
    u = x["within_person_repeat_variation"]
    pos = np.arange(2)
    a.barh(pos-.16, [u[t]["median_arithmetic_rms_ms"] for t in task], .29,
           label="Arithmetic mean", color="#6b8190")
    a.barh(pos+.16, [u[t]["median_trimmed_rms_ms"] for t in task], .29,
           label="10% each-tail trim", color="#08756c")
    a.set_yticks(pos, ["Flanker", "Stroop"])
    a.invert_yaxis()
    a.set_xlabel("Median participant RMS of two repeat differences (ms)")
    a.set_title("A   Independent EPIC: within-person repeat variation (n = 9)", loc="left")
    a.legend(frameon=False, loc="lower right")
    entries = [("Enkavi holdout (n=60)", y["paired"]),
               ("EPIC sessions 2/3 (n=9)", x["paired_interaction"]["ordinals_2_3"]),
               ("EPIC sessions 4/5 (same n=9)", x["paired_interaction"]["ordinals_4_5"])]
    for i, (_, r) in enumerate(entries):
        d = r["interaction"]
        lo, hi = r["ci95"]
        b.errorbar(d, i, xerr=[[d-lo], [hi-d]], fmt="o", capsize=4,
                   color="#08756c" if i==0 else "#795688")
    b.set_yticks(range(3), [name for name, _ in entries])
    b.invert_yaxis()
    b.axvline(0, color="#53696a", linestyle="--", linewidth=1)
    b.set_xlabel("Flanker gain − Stroop gain (ICC units; nominal 95% intervals)")
    b.set_title("B   Task contrast can change direction across sessions", loc="left")
    for ax in axes:
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="x", alpha=.13)
        ax.set_axisbelow(True)
    out = ROOT/"figures/review"
    for ext, meta in (("png",{"Software":"matplotlib"}),("svg",{"Date":None}),
                      ("pdf",{"CreationDate":None,"ModDate":None})):
        fig.savefig(out/f"external-check.{ext}", dpi=190, metadata=meta)
    plt.close(fig)


if __name__ == "__main__":
    draw()
