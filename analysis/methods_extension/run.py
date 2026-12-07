"""Run locked, exploratory trim and budget grid on verified historical files."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import spearmanr, t, norm, skew

from phase2.run import iccs, pair_maps
from phase3.paired import run_panel
from src.analysis import split, SEED
from scripts.reproduce import check_inputs, external_path

PCTS = (0, 5, 10, 15, 20)
BUDGETS = (15, 20, 30, 40, 60, 80)
TASKS = ("flanker", "stroop")
WAVES = (1, 2)
CONDS = ("congruent", "incongruent")


def trim_score(a, p):
    z = np.sort(a)
    k = len(z) * p // 100
    return float(z[k : len(z) - k].mean())


def finite(v):
    return float(v) if np.isfinite(v) else None


def summarize(x):
    a, c = iccs(x)
    d = x[:, 1] - x[:, 0]
    sd = d.std(ddof=1)
    return dict(
        icc_a=finite(a),
        icc_c=finite(c),
        pearson=finite(np.corrcoef(x.T)[0, 1]) if min(x.std(axis=0)) > 0 else None,
        spearman=finite(spearmanr(x[:, 0], x[:, 1]).statistic) if min(x.std(axis=0)) > 0 else None,
        shift_ms=float(d.mean()),
        difference_sd_ms=float(sd),
        rmse_ms=float(np.sqrt((d * d).mean())),
        sem_repeat_ms=float(sd / np.sqrt(2)),
        agreement_limits_ms=[float(d.mean() - 1.96 * sd), float(d.mean() + 1.96 * sd)],
    )


def estimates(x, y):
    # participant, method, wave
    a, c = iccs(x.transpose(1, 0, 2))
    b, d = iccs(y.transpose(1, 0, 2))
    return (a - a[0]) - (b - b[0]), (c - c[0]) - (d - d[0])


def contrast_draws(x, y, boot=10000, seed=20261207):
    rng = np.random.default_rng(seed)
    aa = []
    cc = []
    for start in range(0, boot, 250):
        ix = rng.integers(len(x), size=(min(250, boot - start), len(x)))
        a, c = iccs(x[ix].transpose(0, 2, 1, 3))
        b, d = iccs(y[ix].transpose(0, 2, 1, 3))
        aa.append((a - a[:, 0, None]) - (b - b[:, 0, None]))
        cc.append((c - c[:, 0, None]) - (d - d[:, 0, None]))
    return np.concatenate(aa), np.concatenate(cc)


def cell_scores(z):
    # sorted once per cell
    z = np.sort(z)
    cs = np.concatenate(([0.0], np.cumsum(z)))
    ks = len(z) * np.asarray(PCTS) // 100
    return (cs[len(z) - ks] - cs[ks]) / (len(z) - 2 * ks)


def panel(groups, ids, budget=None, orders=None):
    out = np.empty((len(ids), len(PCTS), 2))
    for j, i in enumerate(ids):
        for w in WAVES:
            cells = []
            for c in CONDS:
                key = (i, w, c)
                z = groups[key]
                if budget is not None:
                    z = z[orders[key][:budget]]
                cells.append(cell_scores(z))
            out[j, :, w - 1] = 1000 * (cells[1] - cells[0])
    return out


def eligibility(groups, ids, budget):
    return [
        i
        for i in ids
        if all(len(g.get((i, w, c), [])) >= budget for g in groups for w in WAVES for c in CONDS)
    ]


def full_result(panels, groups, ids):
    x, y = panels
    est, cons = estimates(x, y)
    a, c = contrast_draws(x, y)
    good = np.isfinite(a[:, 1:]).all(axis=1)
    if good.mean() < 0.95:
        raise ValueError("Too many undefined full-grid draws")
    radius = float(np.quantile(np.max(np.abs(a[good, 1:] - est[1:]), axis=1), 0.95))
    rows = []
    for k, p in enumerate(PCTS):
        aa = a[np.isfinite(a[:, k]), k]
        cc = c[np.isfinite(c[:, k]), k]
        frac = [
            2 * (len(g[i, w, z]) * p // 100) / len(g[i, w, z])
            for g in groups
            for i in ids
            for w in WAVES
            for z in CONDS
        ]
        rows.append(
            dict(
                trim_per_tail=p,
                contrast_a=finite(est[k]),
                contrast_c=finite(cons[k]),
                ci95_a=np.quantile(aa, [0.025, 0.975]).tolist() if len(aa) >= 9500 else None,
                ci95_c=np.quantile(cc, [0.025, 0.975]).tolist() if len(cc) >= 9500 else None,
                bootstrap_sd_a=float(aa.std(ddof=1)),
                finite_a=len(aa),
                finite_c=len(cc),
                simultaneous_a=[float(est[k] - radius), float(est[k] + radius)] if k else [0.0, 0.0],
                actual_total_removed_q0_q50_q100=np.quantile(frac, [0, 0.5, 1]).tolist(),
                flanker=summarize(x[:, k]),
                stroop=summarize(y[:, k]),
            )
        )
    return dict(n=len(ids), simultaneous_finite=int(good.sum()), rows=rows)


def sample_summary(z):
    a = np.asarray(z)
    if a.size == 0:
        return None
    good = np.isfinite(a)
    if good.sum() < 95:
        return {"finite": int(good.sum()), "status": "insufficient_finite"}
    v = a[good]
    return dict(
        finite=len(v),
        median=float(np.median(v)),
        q025_q975=np.quantile(v, [0.025, 0.975]).tolist(),
        range=[float(v.min()), float(v.max())],
        split_half_median_difference=finite(np.nanmedian(a[:50]) - np.nanmedian(a[50:])),
    )


def budget_grid(groups, ids):
    available = {b: eligibility(groups, ids, b) for b in BUDGETS}
    fixed = available[80]
    rng = np.random.default_rng(20261208)
    values = {(mode, b): [] for mode in ("available", "fixed80") for b in BUDGETS}
    # Sample the entire available >=15 roster once per repetition; nested prefixes.
    for _ in range(100):
        orders = [
            {(i, w, c): rng.permutation(len(g[i, w, c])) for i in ids for w in WAVES for c in CONDS}
            for g in groups
        ]
        for b in BUDGETS:
            roster = available[b]
            if len(roster) < 8:
                continue
            pp = [panel(g, roster, b, o) for g, o in zip(groups, orders)]
            values["available", b].append(estimates(*pp)[0])
            if len(fixed) >= 8:
                indices = [j for j, i in enumerate(roster) if i in fixed]
                values["fixed80", b].append(estimates(*(p[indices] for p in pp))[0])
    result = {}
    for mode in ("available", "fixed80"):
        out = []
        for b in BUDGETS:
            roster = available[b] if mode == "available" else fixed
            v = values[mode, b]
            out.append(
                dict(
                    budget=b,
                    n=len(roster),
                    status="ok" if v else "insufficient",
                    trims={str(p): sample_summary(np.asarray(v)[:, k]) for k, p in enumerate(PCTS)}
                    if v
                    else {},
                )
            )
        roster = ids if mode == "available" else fixed
        out.append(
            dict(
                budget="full",
                n=len(roster),
                status="ok" if len(roster) >= 8 else "insufficient",
                contrasts_a=[finite(a) for a in estimates(*(panel(g, roster) for g in groups))[0]]
                if len(roster) >= 8
                else None,
            )
        )
        result[mode] = out
    return result


def pool(y, se):
    y = np.asarray(y)
    v = np.asarray(se) ** 2
    if len(y) < 2 or np.any(v <= 0):
        raise ValueError("Need positive variances")

    def calc(tau):
        w = 1 / (v + tau)
        m = np.dot(w, y) / w.sum()
        q = np.dot(w, (y - m) ** 2)
        return w, m, q

    def objective(tau):
        w, _, q = calc(tau)
        return 0.5 * (np.log(v + tau).sum() + np.log(w.sum()) + q)

    fit = minimize_scalar(
        objective, bounds=(0, max(1.0, 10 * np.var(y))), method="bounded", options={"xatol": 1e-12}
    )
    if not fit.success:
        raise ValueError("REML optimizer failed")
    tau = float(fit.x) if objective(fit.x) < objective(0) - 1e-10 else 0.0
    w, m, q = calc(tau)
    hw = t.ppf(0.975, len(y) - 1) * np.sqrt(max(1.0, q / (len(y) - 1)) / w.sum())
    w0, m0, _ = calc(0)
    hw0 = norm.ppf(0.975) / np.sqrt(w0.sum())
    return dict(
        common=dict(mean=float(m0), ci95=[float(m0 - hw0), float(m0 + hw0)]),
        random=dict(mean=float(m), tau2=tau, ci95=[float(m - hw), float(m + hw)]),
    )


def meta(rows):
    names = list(rows)
    y = np.array([rows[n]["rows"][2]["contrast_a"] for n in names])
    se = np.array([rows[n]["rows"][2]["bootstrap_sd_a"] for n in names])
    out = pool(y, se)
    out["settings"] = {n: {"effect": float(e), "bootstrap_sd": float(s)} for n, e, s in zip(names, y, se)}
    out["leave_one_out"] = {n: pool(np.delete(y, i), np.delete(se, i)) for i, n in enumerate(names)}
    out["assumed_correlation_gls"] = {}
    for rho in (0.0, 0.3, 0.6, 0.9):
        R = np.eye(len(y))
        for i, n in enumerate(names):
            for j, m in enumerate(names):
                if i != j and n != "enkavi_holdout" and m != "enkavi_holdout":
                    R[i, j] = rho
        V = R * np.outer(se, se)
        one = np.ones(len(y))
        weights = np.linalg.solve(V, one)
        mu = float(weights @ y / (weights @ one))
        half = float(norm.ppf(0.975) / np.sqrt(weights @ one))
        out["assumed_correlation_gls"][str(rho)] = dict(mean=mu, ci95=[mu - half, mu + half])
    return out


def load(data):
    check_inputs(data)
    for name in ("hedge1", "hedge2", "btsrw_standard"):
        yield name, [pd.read_csv(data / f"{name}_{t}.csv", dtype={"id": str}) for t in TASKS], None
    f = {n: pd.read_csv(data / f"{n}.csv", dtype={"id": str}) for n in ("stroop", "simon", "ant_flanker")}

    def roster(x):
        return set(x.loc[x.wave == 1, "id"]) & set(x.loc[x.wave == 2, "id"])

    _, hold = split(roster(f["stroop"]) & roster(f["simon"]), SEED)
    yield "enkavi_holdout", [f["ant_flanker"], f["stroop"]], hold


def run(data):
    old = json.loads((Path(__file__).resolve().parents[2] / "phase3/results/paired.json").read_text())
    full = {}
    budget = {}
    design = {}
    audit = {}
    for name, frames, hold in load(data):
        maps = [pair_maps(f) for f in frames]
        raw = set.intersection(*(m[2] for m in maps)) if hold is None else set(hold)
        groups = [m[3] for m in maps]
        ids = eligibility(groups, sorted(raw), 15)
        assert len(ids) == old[name]["n"]
        # Recompute frozen original point and original-seed interval independently of grid.
        frozen = run_panel(*frames, hold)
        for key in ("flanker_ref", "flanker_trim", "stroop_ref", "stroop_trim", "interaction", "ci95"):
            np.testing.assert_allclose(frozen[key], old[name][key], atol=1e-10, rtol=0)
        audit[name] = {
            "n": len(ids),
            "raw_roster_n": len(raw),
            "excluded_n": len(raw) - len(ids),
            "frozen_scores_and_interval_replayed": True,
        }
        full[name] = full_result([panel(g, ids) for g in groups], groups, ids)
        assert abs(full[name]["rows"][2]["contrast_a"] - old[name]["interaction"]) < 1e-10
        design[name] = {}
        for task, f, g in zip(TASKS, frames, groups):
            design[name][task] = {}
            for c in CONDS:
                z = [g[i, w, c] * 1000 for i in ids for w in WAVES]
                raw_c = f.loc[f.id.isin(ids) & f.wave.isin(WAVES) & (f.itemcov_condition == c)]
                design[name][task][c] = dict(
                    recorded_trials=len(raw_c),
                    eligible_trials=sum(map(len, z)),
                    median_eligible_count=float(np.median(list(map(len, z)))),
                    recorded_accuracy=float(raw_c.resp.mean()),
                    median_cell_rt_ms=float(np.median([a.mean() for a in z])),
                    median_cell_sd_ms=float(np.median([a.std(ddof=1) for a in z])),
                    median_cell_skew=finite(
                        np.nanmedian([skew(a, bias=False) if a.std() > 0 else np.nan for a in z])
                    ),
                )
        budget[name] = budget_grid(groups, ids)
        print(name, len(ids), flush=True)
    return dict(
        scope="exploratory; no person-level records",
        audit=audit,
        full=full,
        budget=budget,
        design=design,
        meta=meta(full),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = external_path(a.out)
    if out.exists():
        raise ValueError("Use new output")
    result = run(external_path(a.data))
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()
