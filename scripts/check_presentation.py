"""Check public presentation and independently reconstruct scores with optional external inputs."""

import argparse
import csv
import hashlib
import json
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

from scipy.stats import trim_mean

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "hedge1": "Hedge 2018 S1",
    "hedge2": "Hedge 2018 S2",
    "btsrw_standard": "Hedge 2019",
    "enkavi_holdout": "Enkavi holdout",
}
TASKS = ("flanker", "stroop")
CONDS = ("congruent", "incongruent")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def close(a, b):
    if not math.isclose(a, b, rel_tol=0, abs_tol=1e-10):
        raise ValueError(f"Mismatch: {a} versus {b}")


def trim(values, pct):
    values = sorted(values)
    k = len(values) * pct // 100
    return st.mean(values[k : len(values) - k])


def anova_icc(rows):
    """Scalar two-way ANOVA, separate implementation from the vectorized pipeline."""
    n = len(rows)
    grand = st.mean(x for row in rows for x in row)
    people = [st.mean(row) for row in rows]
    waves = [st.mean(row[j] for row in rows) for j in range(2)]
    ms_person = 2 * math.fsum((v - grand) ** 2 for v in people) / (n - 1)
    ms_wave = n * math.fsum((v - grand) ** 2 for v in waves)
    ms_error = math.fsum(
        (row[j] - people[i] - waves[j] + grand) ** 2 for i, row in enumerate(rows) for j in range(2)
    ) / (n - 1)
    return (
        (ms_person - ms_error) / (ms_person + ms_error + 2 * (ms_wave - ms_error) / n),
        (ms_person - ms_error) / (ms_person + ms_error),
    )


def archive():
    return (
        read("phase3/results/paired.json"),
        read("analysis/methods_extension/results.json"),
        read("phase3/results/dmcc.json"),
    )


def table(fa=False):
    old, ext, dmcc = archive()
    lines = [
        "| مجموعه | تعداد | اختلاف بهبود ICC | بازه اسمی اولیه ۹۵٪ | بازه هم‌زمان ۹۵٪ |"
        if fa
        else "| Dataset | n | ICC gain contrast | Original nominal 95% CI | Within-cohort simultaneous 95% CI |",
        "|---|---:|---:|---|---|",
    ]
    for name, label in LABELS.items():
        v = old[name]
        r = ext["full"][name]["rows"][2]
        lo, hi = v["ci95"]
        a, b = r["simultaneous_a"]
        low = f"{lo:.4f}" if abs(lo) < 0.001 else f"{lo:.3f}"
        lines.append(
            f"| {label} | {v['n']} | {v['interaction']:+.3f} | [{low}, {hi:.3f}] | [{a:.3f}, {b:.3f}] |"
        )
    label = "WashU فقط استروپ (برآورد متفاوت)" if fa else "WashU Stroop only (different estimand)"
    lo, hi = dmcc["ci95"]
    lines.append(
        f"| {label} | {dmcc['matched_locked_n']} | {dmcc['delta']:+.3f} | [{lo:.3f}, {hi:.3f}] | N/A |"
    )
    return "\n".join(lines)


def offline():
    old, ext, _ = archive()
    report = (ROOT / "analysis/METHODS_EXTENSION_RESULTS.md").read_text(encoding="utf-8")
    for name, label in LABELS.items():
        v = old[name]
        q = ext["full"][name]
        assert v["n"] == q["n"]
        for r in q["rows"]:
            a, b = r["simultaneous_a"]
            nominal = r["ci95_a"]
            expected = (
                f"| {label} | {q['n']} | {r['trim_per_tail']}% | {r['contrast_a']:+.3f} | "
                f"[{nominal[0]:+.3f}, {nominal[1]:+.3f}] | [{a:+.3f}, {b:+.3f}] | "
                f"{r['contrast_c']:+.3f} | {100 * r['actual_total_removed_q0_q50_q100'][1]:.1f}% |"
            )
            assert expected in report, (name, r["trim_per_tail"])
        r = q["rows"][2]
        close((v["flanker_trim"] - v["flanker_ref"]) - (v["stroop_trim"] - v["stroop_ref"]), v["interaction"])
        close(r["contrast_a"], v["interaction"])
        assert r["simultaneous_a"][0] <= 0 <= r["simultaneous_a"][1]
    for fa, path in ((False, "README.md"), (True, "README.fa.md")):
        assert table(fa) in (ROOT / path).read_text(encoding="utf-8"), path
    checks = 0
    for n in (15, 20, 30, 40, 60, 80):
        values = [i * i for i in range(n)]
        for pct in (0, 5, 10, 15, 20):
            close(trim(values, pct), float(trim_mean(values, pct / 100)))
            checks += 1
    # Conditional reconstruction at the archived REML variance boundary.
    m = ext["meta"]
    assert m["random"]["tau2"] == 0
    y = [m["settings"][n]["effect"] for n in LABELS]
    w = [1 / m["settings"][n]["bootstrap_sd"] ** 2 for n in LABELS]
    mu = math.fsum(a * b for a, b in zip(w, y)) / sum(w)
    q = math.fsum(a * (b - mu) ** 2 for a, b in zip(w, y))
    half = 3.182446305284263 * math.sqrt(max(1, q / 3) / sum(w))
    close(mu, m["random"]["mean"])
    close(mu - half, m["random"]["ci95"][0])
    close(mu + half, m["random"]["ci95"][1])
    assert f"REML + modified HK: {mu:+.3f} [{mu - half:+.3f}, {mu + half:+.3f}]" in report
    return {
        "readme_tables": 2,
        "report_grid_rows": 20,
        "contrast_identities": 4,
        "scipy_trim_checks": checks,
        "15_trial_trim_example": {"removed_per_tail": 1, "total_removed_fraction": 2 / 15, "remaining": 13},
        "conditional_pool": {"mean": mu, "ci95": [mu - half, mu + half], "tau2_used": 0},
    }


def load(path):
    groups = defaultdict(list)
    roster = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            pid, wave, cond = r["id"], int(float(r["wave"])), r["itemcov_condition"]
            roster[pid].add(wave)
            if cond not in CONDS or r["resp"] not in ("1", "1.0"):
                continue
            try:
                value = float(r["rt"])
            except ValueError:
                continue
            if math.isfinite(value) and 0.2 <= value <= 2:
                groups[pid, wave, cond].append(value)
    return groups, {p for p, w in roster.items() if {1, 2} <= w}


def raw(data):
    # Reuse only source-integrity checks, not scoring or statistical implementations.
    from scripts.reproduce import check_inputs, external_path

    data = external_path(data)
    check_inputs(data)
    old, ext, _ = archive()
    out = {}
    for name in LABELS:
        if name == "enkavi_holdout":
            f, s = load(data / "ant_flanker.csv"), load(data / "stroop.csv")
            simon = load(data / "simon.csv")
            ranked = sorted(
                s[1] & simon[1],
                key=lambda x: hashlib.sha256(("rt-transfer-v01-391\0" + x).encode()).hexdigest(),
            )
            roster = ranked[math.floor(0.6 * len(ranked)) :]
        else:
            f, s = (load(data / f"{name}_{t}.csv") for t in TASKS)
            roster = sorted(f[1] & s[1])
        groups = [f[0], s[0]]
        ids = [
            i
            for i in roster
            if all(len(g.get((i, w, c), [])) >= 15 for g in groups for w in (1, 2) for c in CONDS)
        ]
        assert len(ids) == old[name]["n"]
        records = []
        for r in ext["full"][name]["rows"]:
            pct = r["trim_per_tail"]
            vals = []
            for task, g in zip(TASKS, groups):
                rows = [
                    [1000 * (trim(g[i, w, CONDS[1]], pct) - trim(g[i, w, CONDS[0]], pct)) for w in (1, 2)]
                    for i in ids
                ]
                a, c = anova_icc(rows)
                close(a, r[task]["icc_a"])
                close(c, r[task]["icc_c"])
                vals.append([a, c])
            fractions = [
                2 * (len(g[i, w, c]) * pct // 100) / len(g[i, w, c])
                for g in groups
                for i in ids
                for w in (1, 2)
                for c in CONDS
            ]
            for a, b in zip(
                (min(fractions), st.median(fractions), max(fractions)), r["actual_total_removed_q0_q50_q100"]
            ):
                close(a, b)
            records.append(
                {
                    "trim": pct,
                    "flanker_a": vals[0][0],
                    "stroop_a": vals[1][0],
                    "flanker_c": vals[0][1],
                    "stroop_c": vals[1][1],
                    "median_actual_removed": st.median(fractions),
                }
            )
        out[name] = {"n": len(ids), "rows": records}
    return {
        "cohorts": out,
        "verified_iccs": 80,
        "verified_trim_fraction_summaries": 60,
        "scope": "Independent scalar code on pinned normalized inputs; no new bootstrap, no human review",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    result = offline()
    if args.data:
        result["raw"] = raw(args.data)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
