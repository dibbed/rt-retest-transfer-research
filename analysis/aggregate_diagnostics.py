"""Read archived aggregates; compare estimator sensitivity without selecting a winner."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def summarize(panels):
    rows, precision = [], []
    for cohort, v in sorted(panels.items()):
        for task in ("flanker", "stroop"):
            a = v[task]
            r = a["rivals"]
            m, t = r["mean_200_2000"], r["trim10_200_2000"]
            vals = [x["icc_a1"] for x in r.values() if x["icc_a1"] is not None]
            rows.append(dict(
                cohort=cohort, task=task, n=v["n"],
                absolute_gain=t["icc_a1"]-m["icc_a1"],
                consistency_gain=t["icc_c1"]-m["icc_c1"],
                rank_min=min(t["same_wave_rank_correlations_vs_mean"]),
                tail_icc=a["tail_score_icc_a1"],
                residual_ratio=a["trim_components"]["residual_ms2"]/a["mean_components"]["residual_ms2"],
                alternative_spread=max(vals)-min(vals),
            ))
        low, high = v["ci95"]
        d = v["equal_trial_diagnostic"]
        precision.append(dict(
            cohort=cohort, n=v["n"], half_width=(high-low)/2,
            n_for_005=math.ceil(v["n"]*((high-low)/0.1)**2),
            thinning_low=d["random_thinning_range"][0],
            thinning_high=d["random_thinning_range"][1],
            thinning_median=d["median_interaction"],
        ))
    return {"rows": rows, "precision": precision}


def main():
    source = ROOT / "phase3/results/paired.json"
    print(json.dumps(summarize(json.loads(source.read_text(encoding="utf-8"))),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
