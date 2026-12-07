"""Exploratory trial-level validation on explicitly authorized local files.

No data download, participant-level export, automatic estimator selection or public release.
"""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr, trim_mean

from phase3.paired import contrast
from scripts.check_statistics import from_scores
from scripts.reproduce import external_path

CONDITIONS = ("congruent", "incongruent")
KEYS = ["id", "task", "wave", "condition", "trial"]


def validate_trials(frame):
    required = set(KEYS + ["correct", "rt_ms"])
    if not required <= set(frame):
        raise ValueError("Missing trial columns")
    if frame[KEYS].isna().any().any() or frame.duplicated(KEYS).any():
        raise ValueError("Missing or repeated original trial keys")
    if set(frame["task"]) != {"flanker", "stroop"} or set(frame["wave"]) != {1, 2}:
        raise ValueError("Require both tasks and two explicitly mapped waves")
    if not set(frame["condition"]) <= set(CONDITIONS) or not set(frame["correct"]) <= {0, 1}:
        raise ValueError("Unexpected condition or correctness code")
    return frame.loc[(frame.correct == 1) & np.isfinite(frame.rt_ms) &
                     frame.rt_ms.between(200, 2000)].copy()


def scores(frame, minimum=15, budget=None, seed=1901):
    """Same eligible trials for both estimators; no post-trim eligibility."""
    good = validate_trials(frame)
    groups = {k: g.rt_ms.to_numpy() for k, g in good.groupby(
        ["id", "task", "wave", "condition"], sort=True)}
    rng = np.random.default_rng(seed)
    panels = {task: [] for task in ("flanker", "stroop")}
    variances = {task: [] for task in panels}
    ids = []
    for pid in sorted(frame.id.unique()):
        data = {}
        for task in panels:
            for wave in (1, 2):
                for cond in CONDITIONS:
                    x = groups.get((pid, task, wave, cond), np.array([]))
                    if len(x) < max(minimum, budget or 0):
                        break
                    data[task, wave, cond] = (
                        rng.choice(x, budget, replace=False) if budget else x)
        if len(data) != 8:
            continue
        ids.append(pid)
        for task in panels:
            a, b, v = [], [], []
            for wave in (1, 2):
                c, t = [data[task, wave, k] for k in CONDITIONS]
                a.append(t.mean()-c.mean())
                b.append(trim_mean(t, .1)-trim_mean(c, .1))
                v.append(t.var(ddof=1)/len(t)+c.var(ddof=1)/len(c))
            panels[task].append([a, b])
            variances[task].append(v)
    if len(ids) < 8:
        raise ValueError("Insufficient matched people")
    return ids, {k: np.array(v) for k, v in panels.items()}, {
        k: np.array(v) for k, v in variances.items()}


def tail_influence(frame, ids):
    """Describe lower/upper contributions to mean-minus-trim, by task/wave."""
    good = validate_trials(frame)
    good = good[good.id.isin(ids)]
    by_cell = {}
    for key, g in good.groupby(["id", "task", "wave", "condition"], sort=True):
        x = np.sort(g.rt_ms.to_numpy())
        k = len(x)//10
        center = x[k:len(x)-k].mean()
        by_cell[key] = np.array([(x[:k]-center).sum(), (x[-k:]-center).sum()])/len(x)
    out = {}
    for task in ("flanker", "stroop"):
        out[task] = {}
        for wave in (1, 2):
            x = np.array([by_cell[i, task, wave, "incongruent"]-
                          by_cell[i, task, wave, "congruent"] for i in ids])
            out[task][str(wave)] = {
                "lower_contribution_ms_q10_q50_q90": np.quantile(x[:, 0], [.1,.5,.9]).tolist(),
                "upper_contribution_ms_q10_q50_q90": np.quantile(x[:, 1], [.1,.5,.9]).tolist(),
            }
    return out


def lag_diagnostic(frame, ids, panels):
    """Descriptive person-level associations; no causal interpretation."""
    if "lag_days" not in frame:
        return {"status": "not provided"}
    subset = frame[frame.id.isin(ids)]
    if not np.isfinite(subset.lag_days).all() or (subset.lag_days <= 0).any():
        raise ValueError("Lag must be finite positive days")
    grouped = subset.groupby(["id", "task"]).lag_days
    if (grouped.nunique() != 1).any():
        raise ValueError("Lag must be constant within person/task")
    lags = grouped.first()
    out = {}
    for task, x in panels.items():
        days = np.array([lags.loc[(i, task)] for i in ids])
        if np.unique(days).size < 3:
            out[task] = {"status": "insufficient variation"}
            continue
        out[task] = {
            "n": len(ids), "lag_days_q10_q50_q90": np.quantile(days,[.1,.5,.9]).tolist(),
            "spearman_lag_absolute_retest_difference": [
                finite(spearmanr(days, abs(x[:, method, 1]-x[:, method, 0])).statistic)
                for method in (0, 1)],
        }
    return out


def variance_model(y, trial_variance):
    """Two-wave Gaussian random-intercept likelihood for arithmetic scores.

    Known plug-in trial sampling variance; independent session deviations.
    Returns latent stability, not an absolute-agreement ICC or a trimming estimate.
    """
    y = np.asarray(y, dtype=float)
    v = np.asarray(trial_variance, dtype=float)
    if y.shape != v.shape or y.ndim != 2 or y.shape[1] != 2 or len(y) < 8:
        raise ValueError("Expected matched n-by-two arrays")
    if not np.isfinite(y).all() or not np.isfinite(v).all() or (v < 0).any():
        raise ValueError("Invalid moments")
    scale = max(float(y.std()), 1.)
    z, v = y/scale, v/scale**2

    def objective(par):
        tau, session = np.exp(par[2:])
        a, b = tau+session+v[:, 0], tau+session+v[:, 1]
        det = a*b-tau**2
        e, f = (z-par[:2]).T
        return float(.5*np.sum(np.log(det)+(b*e*e+a*f*f-2*tau*e*f)/det))

    fits = [minimize(objective, [*z.mean(axis=0), t, s], method="L-BFGS-B",
                     bounds=[(None, None), (None, None), (-16, 8), (-16, 8)])
            for t, s in ((-1, -1), (-4, 0), (0, -4))]
    good = [f for f in fits if f.success and np.isfinite(f.fun)]
    if not good:
        raise ValueError("Variance model did not converge")
    best = min(good, key=lambda f: f.fun)
    tau, session = np.exp(best.x[2:])
    return {"person_variance_ms2": float(tau*scale**2),
            "session_variance_ms2": float(session*scale**2),
            "latent_stability": float(tau/(tau+session)),
            "near_boundary": bool(np.min(best.x[2:]) < -15.5),
            "converged_starts": len(good)}


def finite(value):
    return float(value) if np.isfinite(value) else None


def diagnostics(frame, criterion=None, boot=10000):
    ids, panels, variances = scores(frame)
    result = {"scope": "exploratory; matched people; no individual export",
              "source_people": int(frame.id.nunique()), "matched_n": len(ids),
              "paired": contrast(panels["flanker"], panels["stroop"], boot=boot),
              "tasks": {}, "trial_budget": {}, "minimum_sensitivity": {},
              "tail_influence": tail_influence(frame, ids),
              "lag_diagnostic": lag_diagnostic(frame, ids, panels)}
    for task, x in panels.items():
        tail = x[:, 0]-x[:, 1]
        report = {"rank_correlation_by_wave": [
            finite(spearmanr(x[:, 0, w], x[:, 1, w]).statistic) for w in (0, 1)],
            "tail_icc": finite(from_scores(tail)),
            "tail_sd_ms_by_wave": tail.std(axis=0, ddof=1).tolist(),
            "hierarchical_arithmetic": variance_model(x[:, 0], variances[task])}
        if criterion is not None:
            if criterion.index.has_duplicates:
                raise ValueError("Repeated criterion IDs")
            c = criterion.reindex(ids).to_numpy(dtype=float)
            ok = np.isfinite(c)
            if ok.sum() >= 8:
                # A cross-sectional association at wave 1, not proof of validity.
                a, b = x[ok, 0, 0], x[ok, 1, 0]
                cc = c[ok]
                rng = np.random.default_rng(9001)
                def delta(i):
                    return spearmanr(b[i], cc[i]).statistic-spearmanr(a[i], cc[i]).statistic
                draws = [delta(rng.integers(len(cc), size=len(cc))) for _ in range(1000)]
                draws = np.asarray(draws)
                valid = draws[np.isfinite(draws)]
                report["criterion_association"] = {
                    "n": int(ok.sum()), "mean_spearman": finite(spearmanr(a, cc).statistic),
                    "trim_spearman": finite(spearmanr(b, cc).statistic),
                    "delta_ci95": np.quantile(valid, [.025, .975]).tolist()
                    if len(valid) >= 950 else None}
        result["tasks"][task] = report
    for minimum in (10, 20):
        try:
            subset, a, _ = scores(frame, minimum=minimum)
        except ValueError:
            result["minimum_sensitivity"][str(minimum)] = {"status": "insufficient"}
            continue
        result["minimum_sensitivity"][str(minimum)] = {
            "n": len(subset), **contrast(a["flanker"], a["stroop"], boot=boot)}
    for budget in (20, 40, 80):
        estimates = []
        for seed in range(1901, 1921):
            try:
                subset, a, _ = scores(frame, budget=budget, seed=seed)
            except ValueError:
                break
            c = contrast(a["flanker"], a["stroop"], boot=100)
            estimates.append(c["interaction"])
        result["trial_budget"][str(budget)] = (
            {"n": len(subset), "median": float(np.median(estimates)),
             "range": [min(estimates), max(estimates)], "repeats": len(estimates)}
            if estimates else {"status": "insufficient"})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trials", required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--criterion")
    p.add_argument("--criterion-sha256")
    a = p.parse_args()
    source, output = external_path(a.trials), external_path(a.out)
    if source == output or output.exists():
        p.error("Choose a new external output path")
    if hashlib.sha256(source.read_bytes()).hexdigest() != a.sha256:
        p.error("Trial file digest mismatch")
    criterion = None
    if a.criterion:
        cp = external_path(a.criterion)
        if hashlib.sha256(cp.read_bytes()).hexdigest() != a.criterion_sha256:
            p.error("Criterion file digest mismatch")
        criterion = pd.read_csv(cp, dtype={"id": str}).set_index("id")["criterion"]
    result = diagnostics(pd.read_csv(source, dtype={"id": str}), criterion)
    result["trial_sha256"] = a.sha256
    result["criterion_sha256"] = a.criterion_sha256 if a.criterion else None
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()
