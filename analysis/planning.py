"""Synthetic precision planning; not empirical power or a new human result."""
import json

import numpy as np

from phase2.run import iccs


def simulate(seed=8008, repetitions=80, boot=250):
    """Two tasks share a person trait; methods share correlated session errors.

    Fixed synthetic ICC targets: Flanker .40/.50, Stroop .40/.40.
    Both methods have zero mean wave shift. Target interaction is .10.
    """
    rng = np.random.default_rng(seed)
    results = []
    for n in (60, 120, 240, 400):
        for error_correlation in (.5, .9):
            estimates, widths, covered = [], [], []
            for _ in range(repetitions):
                common = rng.normal(size=(n, 1))
                tasks = []
                for rhos in ((.4, .5), (.4, .4)):
                    trait = .6*common+.8*rng.normal(size=(n, 1))
                    e = rng.normal(size=(n, 2))
                    f = error_correlation*e+np.sqrt(1-error_correlation**2)*rng.normal(size=(n, 2))
                    a, b = [np.sqrt(r)*trait+np.sqrt(1-r)*z for r, z in zip(rhos, (e, f))]
                    tasks.append(np.stack([a,b], axis=1))
                a,b = tasks
                def gain(x):
                    z = iccs(x.swapaxes(-3,-2))[0]
                    return z[...,1]-z[...,0]
                idx = rng.integers(n, size=(boot,n))
                draws = gain(a[idx])-gain(b[idx])
                low,high = np.quantile(draws,[.025,.975])
                estimates.append(float(gain(a)-gain(b)))
                widths.append(float((high-low)/2))
                covered.append(bool(low <= .1 <= high))
            results.append({"n": n, "error_correlation": error_correlation,
                            "median_estimate": float(np.median(estimates)),
                            "median_half_width": float(np.median(widths)),
                            "coverage_fraction": float(np.mean(covered))})
    return {"scope": "synthetic planning only", "seed": seed,
            "repetitions": repetitions, "bootstrap_draws": boot, "results": results}


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
