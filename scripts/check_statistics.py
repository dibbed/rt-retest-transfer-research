"""Check archived Phase 3 summaries using a two-wave covariance identity.

No participant data are read. This is a consistency check, not a replication.
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def from_moments(var1, var2, difference_variance, mean_shift, n):
    """ICC(A,1) from sample moments (ddof=1), for two complete waves."""
    if n < 3 or min(var1, var2, difference_variance) < 0:
        raise ValueError("Invalid sample moments")
    covariance_twice = var1 + var2 - difference_variance
    denominator = var1 + var2 + mean_shift**2 - difference_variance / n
    return covariance_twice / denominator if denominator > 0 else math.nan


def from_scores(scores):
    """Independent scalar implementation for complete, finite, paired scores."""
    x = np.asarray(scores, dtype=float)
    if x.ndim != 2 or x.shape[1] != 2 or len(x) < 3 or not np.isfinite(x).all():
        raise ValueError("Expected a finite n-by-two score matrix")
    # Normalize scale before taking moments, avoiding arbitrary unit dependence.
    scale = np.max(np.abs(x))
    if scale == 0:
        return math.nan
    x = x / scale
    d = x[:, 1] - x[:, 0]
    v1, v2 = x.var(axis=0, ddof=1)
    return from_moments(v1, v2, d.var(ddof=1), d.mean(), len(x))


def require_close(actual, expected, label):
    if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-12):
        raise ValueError(f"{label}: {actual} != {expected}")


def check(root=ROOT):
    folder = root / "phase3/results"
    panels = json.loads((folder / "paired.json").read_text(encoding="utf-8"))
    with (folder / "task_contrast.csv").open(encoding="utf-8", newline="") as stream:
        table = list(csv.DictReader(stream))
    if len(table) != len(panels) or {r["cohort"] for r in table} != set(panels):
        raise ValueError("Cohort table mismatch")
    checked = []
    for row in table:
        name = row["cohort"]
        panel = panels[name]
        n = panel["n"]
        require_close(int(row["n"]), n, name)
        for task in ("flanker", "stroop"):
            for method, field in (("mean", "ref"), ("trim", "trim")):
                c = panel[task][f"{method}_components"]
                v1, v2 = c["within_wave_person_variances_ms2"]
                estimate = from_moments(
                    v1, v2, c["wave_difference_sd_ms"]**2,
                    c["mean_wave_shift_ms"], n,
                )
                stored = panel[f"{task}_{field}"]
                require_close(estimate, stored, f"{name}/{task}/{method}")
                checked.append(abs(estimate - stored))
            delta = panel[f"{task}_trim"] - panel[f"{task}_ref"]
            require_close(delta, panel[f"{task}_delta"], name)
            require_close(delta, float(row[f"{task}_delta"]), name)
        interaction = panel["flanker_delta"] - panel["stroop_delta"]
        require_close(interaction, panel["interaction"], name)
        require_close(interaction, float(row["interaction"]), name)
        lo, hi = panel["ci95"]
        if not (math.isfinite(lo) and math.isfinite(hi) and lo <= hi):
            raise ValueError(f"Invalid interval: {name}")
        require_close(lo, float(row["low95"]), name)
        require_close(hi, float(row["high95"]), name)
    dmcc = json.loads((folder / "dmcc.json").read_text(encoding="utf-8"))
    require_close(dmcc["trim_icc_a1"] - dmcc["arithmetic_icc_a1"], dmcc["delta"], "DMCC")
    return {
        "cohorts": len(table),
        "reconstructed_iccs": len(checked),
        "maximum_absolute_difference": max(checked),
        "dmcc_delta_arithmetic_checked": True,
        "scope": "archived aggregate consistency only; no independent raw-data replay",
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
