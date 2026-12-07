# Methods extension: results and response to critique

**Exploratory.** Same four historical settings; no newly recruited or independent paired cohort. The original 10% method and earlier results remain unchanged. The [original extension protocol](METHODS_EXTENSION_PROTOCOL.md) and [scope amendment](METHODS_EXTENSION_SCOPE.md) were committed in the private research history before any new extension outcome was calculated (7c5bd6b and 1134996); the public copy is a later disclosure, not a public preregistration. Six archived empirical/audit JSON outputs were replayed within absolute tolerance 1e-10 on ten hash-verified input files. The unchanged historical simulation outputs were not rerun in this pass.

## Full-cell trim sensitivity

Contrast = Flanker trimmed-minus-arithmetic ICC(A,1) gain minus Stroop gain. Trim percent is **per tail**; at 15 trials and 10%, one is removed from each tail (2/15 = 13.33% total). At 5%, none is removed from a 15-trial cell. The 10,000 shared whole-person draws use a new fixed seed; the original seed and interval remain unchanged. Centered max-error intervals are simultaneous within four nonzero trim settings separately in each cohort, not across cohorts or all analyses. No choice of a new primary trim is authorized.

| Cohort | n | Trim per tail | Contrast A | Nominal 95% | Simultaneous 95% | Contrast C | Actual total removed median |
|---|---:|---:|---:|---|---|---:|---:|
| Hedge 2018 S1 | 47 | 0% | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | +0.000 | 0.0% |
| Hedge 2018 S1 | 47 | 5% | -0.002 | [-0.089, +0.088] | [-0.186, +0.181] | -0.023 | 9.5% |
| Hedge 2018 S1 | 47 | 10% | +0.027 | [-0.100, +0.143] | [-0.157, +0.210] | +0.003 | 19.6% |
| Hedge 2018 S1 | 47 | 15% | +0.029 | [-0.131, +0.180] | [-0.155, +0.212] | -0.001 | 29.5% |
| Hedge 2018 S1 | 47 | 20% | +0.012 | [-0.175, +0.193] | [-0.172, +0.195] | -0.019 | 39.6% |
| Hedge 2018 S2 | 60 | 0% | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | +0.000 | 0.0% |
| Hedge 2018 S2 | 60 | 5% | +0.105 | [+0.013, +0.210] | [-0.093, +0.303] | +0.098 | 9.5% |
| Hedge 2018 S2 | 60 | 10% | +0.091 | [-0.027, +0.227] | [-0.107, +0.289] | +0.084 | 19.6% |
| Hedge 2018 S2 | 60 | 15% | +0.072 | [-0.072, +0.224] | [-0.126, +0.270] | +0.072 | 29.5% |
| Hedge 2018 S2 | 60 | 20% | +0.030 | [-0.174, +0.218] | [-0.168, +0.227] | +0.031 | 39.6% |
| Hedge 2019 | 47 | 0% | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | +0.000 | 0.0% |
| Hedge 2019 | 47 | 5% | +0.051 | [-0.049, +0.135] | [-0.121, +0.223] | +0.041 | 9.5% |
| Hedge 2019 | 47 | 10% | +0.069 | [-0.069, +0.190] | [-0.103, +0.241] | +0.057 | 19.4% |
| Hedge 2019 | 47 | 15% | +0.069 | [-0.092, +0.213] | [-0.103, +0.241] | +0.056 | 29.4% |
| Hedge 2019 | 47 | 20% | +0.063 | [-0.114, +0.227] | [-0.109, +0.235] | +0.050 | 39.5% |
| Enkavi holdout | 60 | 0% | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | +0.000 | 0.0% |
| Enkavi holdout | 60 | 5% | +0.062 | [-0.005, +0.151] | [-0.060, +0.185] | +0.061 | 8.5% |
| Enkavi holdout | 60 | 10% | +0.097 | [+0.001, +0.210] | [-0.025, +0.220] | +0.096 | 17.0% |
| Enkavi holdout | 60 | 15% | +0.126 | [+0.018, +0.245] | [+0.004, +0.248] | +0.126 | 29.2% |
| Enkavi holdout | 60 | 20% | +0.149 | [+0.034, +0.267] | [+0.027, +0.271] | +0.150 | 38.3% |

![Trim grid and within-cohort simultaneous intervals](../figures/methods-extension/trim-grid.png)

The 10% simultaneous intervals include zero in all four cohorts. Enkavi's 15% and 20% within-cohort simultaneous intervals exclude zero, but are retrospective sensitivity results on the previously used holdout; they do not justify selecting a higher trim or confirm universal superiority. Hedge 2018 S1 reverses direction at 5%. Differences in point estimates do not identify an optimal rule.

## Trial budgets

One hundred nested trial permutations per cohort, same selected trials for all methods; fixed roster requires >=80 eligible trials in each of eight cells. Subsampling quantiles are **not** confidence intervals. Fixed and available rosters are not independent. All values and finite counts are retained in the machine-readable output.

| Cohort | Roster | 15 | 20 | 30 | 40 | 60 | 80 | Full |
|---|---|---|---|---|---|---|---|---|
| Hedge 2018 S1 | available | -0.009 (n=47) | +0.010 (n=47) | -0.015 (n=47) | +0.002 (n=47) | +0.010 (n=47) | +0.008 (n=47) | +0.027 (n=47) |
| Hedge 2018 S1 | fixed80 | -0.009 (n=47) | +0.010 (n=47) | -0.015 (n=47) | +0.002 (n=47) | +0.010 (n=47) | +0.008 (n=47) | +0.027 (n=47) |
| Hedge 2018 S2 | available | +0.062 (n=60) | +0.112 (n=60) | +0.114 (n=59) | +0.124 (n=59) | +0.111 (n=58) | +0.107 (n=56) | +0.091 (n=60) |
| Hedge 2018 S2 | fixed80 | +0.070 (n=56) | +0.108 (n=56) | +0.108 (n=56) | +0.117 (n=56) | +0.111 (n=56) | +0.107 (n=56) | +0.054 (n=56) |
| Hedge 2019 | available | +0.035 (n=47) | +0.046 (n=47) | +0.047 (n=47) | +0.060 (n=47) | +0.063 (n=47) | +0.027 (n=46) | +0.069 (n=47) |
| Hedge 2019 | fixed80 | +0.025 (n=46) | +0.034 (n=46) | +0.043 (n=46) | +0.051 (n=46) | +0.023 (n=46) | +0.027 (n=46) | +0.005 (n=46) |
| Enkavi holdout | available | +0.040 (n=60) | +0.065 (n=60) | +0.090 (n=57) | +0.016 (n=40) | NA (n=0) | NA (n=0) | +0.097 (n=60) |
| Enkavi holdout | fixed80 | NA (n=0) | NA (n=0) | NA (n=0) | NA (n=0) | NA (n=0) | NA (n=0) | NA (n=0) |

![Available roster sensitivity](../figures/methods-extension/budget-available.png)

![Fixed 80-trial roster sensitivity](../figures/methods-extension/budget-fixed80.png)

Hedge 2019 unthinned contrast changes from .069 with n=47 to .005 with n=46 after the fixed-roster restriction; this is descriptive sensitivity to cohort composition, not a causal estimate. Enkavi has no complete 60- or 80-trial roster and no fixed80 analysis. No threshold substitution was made.

## Agreement and practice-related shifts

ICC(C,1) ignores systematic wave shifts, unlike ICC(A,1). Difference SD / sqrt(2) is a descriptive random repeat-error scale, not a comprehensive SEM with assumptions of population validity. Agreement limits are mean difference +/- 1.96 SD, not prediction guarantees. No participant-level Bland–Altman scatter is published.

| Cohort | Task | Trim | ICC A | ICC C | Wave shift ms | Difference SD ms | Repeat SEM ms | Limits ms |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Hedge 2018 S1 | flanker | 0% | 0.329 | 0.364 | -10.54 | 24.35 | 17.22 | [-58.3, +37.2] |
| Hedge 2018 S1 | stroop | 0% | 0.489 | 0.542 | -14.98 | 29.53 | 20.88 | [-72.9, +42.9] |
| Hedge 2018 S1 | flanker | 10% | 0.416 | 0.451 | -8.61 | 20.55 | 14.53 | [-48.9, +31.7] |
| Hedge 2018 S1 | stroop | 10% | 0.549 | 0.626 | -17.74 | 28.23 | 19.96 | [-73.1, +37.6] |
| Hedge 2018 S2 | flanker | 0% | 0.532 | 0.553 | -7.45 | 23.23 | 16.42 | [-53.0, +38.1] |
| Hedge 2018 S2 | stroop | 0% | 0.563 | 0.643 | -23.36 | 36.16 | 25.57 | [-94.2, +47.5] |
| Hedge 2018 S2 | flanker | 10% | 0.637 | 0.655 | -6.30 | 20.39 | 14.42 | [-46.3, +33.7] |
| Hedge 2018 S2 | stroop | 10% | 0.577 | 0.661 | -23.36 | 34.90 | 24.68 | [-91.8, +45.0] |
| Hedge 2019 | flanker | 0% | 0.539 | 0.558 | -6.15 | 19.68 | 13.92 | [-44.7, +32.4] |
| Hedge 2019 | stroop | 0% | 0.439 | 0.472 | -16.76 | 41.27 | 29.18 | [-97.7, +64.1] |
| Hedge 2019 | flanker | 10% | 0.620 | 0.627 | -3.98 | 17.72 | 12.53 | [-38.7, +30.8] |
| Hedge 2019 | stroop | 10% | 0.451 | 0.485 | -15.91 | 38.78 | 27.42 | [-91.9, +60.1] |
| Enkavi holdout | flanker | 0% | 0.397 | 0.417 | -14.53 | 45.30 | 32.03 | [-103.3, +74.3] |
| Enkavi holdout | stroop | 0% | 0.502 | 0.501 | -6.36 | 55.64 | 39.35 | [-115.4, +102.7] |
| Enkavi holdout | flanker | 10% | 0.477 | 0.497 | -13.12 | 41.58 | 29.40 | [-94.6, +68.4] |
| Enkavi holdout | stroop | 10% | 0.484 | 0.484 | -8.24 | 60.24 | 42.60 | [-126.3, +109.8] |

## Previously executed alternative estimators

These values are extracted from frozen Phase 3 results, not new independent evidence. Log RT and EB scores can change the measurement; the historical wave-local EB prior omits the scored person and fits each wave separately. It is not a prospective held-out prediction. The existing Gaussian latent model reached an Enkavi Flanker variance boundary and lacks an uncertainty interval; no additional ex-Gaussian, shifted lognormal, or hierarchical RT model is claimed. They were explicitly deferred before new outcomes.

| Cohort | Task | Arithmetic | Trim 10 | Median | Winsor | Huber | Log RT | Wave-local EB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Hedge 2019 | flanker | 0.539 | 0.620 | 0.643 | 0.596 | 0.641 | 0.533 | 0.624 |
| Hedge 2019 | stroop | 0.439 | 0.451 | 0.439 | 0.429 | 0.472 | 0.369 | 0.466 |
| Enkavi holdout | flanker | 0.397 | 0.477 | 0.512 | 0.435 | 0.498 | 0.472 | 0.459 |
| Enkavi holdout | stroop | 0.502 | 0.484 | 0.440 | 0.494 | 0.489 | 0.440 | 0.460 |
| Hedge 2018 S1 | flanker | 0.329 | 0.416 | 0.395 | 0.371 | 0.421 | 0.384 | 0.382 |
| Hedge 2018 S1 | stroop | 0.489 | 0.549 | 0.543 | 0.543 | 0.575 | 0.540 | 0.326 |
| Hedge 2018 S2 | flanker | 0.532 | 0.637 | 0.505 | 0.647 | 0.622 | 0.527 | 0.514 |
| Hedge 2018 S2 | stroop | 0.563 | 0.577 | 0.461 | 0.561 | 0.597 | 0.516 | 0.501 |

## Design and eligibility

Observed recorded-trial counts, accuracy, eligible counts and latency summaries are computed on the matched roster. The source paper documents Hedge 2019's four-week repeat; Enkavi and Hedge study-specific timing and stimuli are source-dependent and not harmonized at person level here. Actual individual lag, equivalent stimulus parameters and independently measured criterion are unavailable; no causal explanation of task differences is warranted.

| Cohort | Task | Condition | Median eligible trials/cell | Recorded accuracy | Median cell mean RT ms | Median cell SD ms |
|---|---|---|---:|---:|---:|---:|
| Hedge 2018 S1 | flanker | congruent | 229.0 | 0.938 | 416.1 | 87.5 |
| Hedge 2018 S1 | flanker | incongruent | 207.5 | 0.846 | 457.5 | 110.8 |
| Hedge 2018 S1 | stroop | congruent | 224.0 | 0.931 | 613.8 | 187.6 |
| Hedge 2018 S1 | stroop | incongruent | 218.0 | 0.901 | 689.6 | 228.1 |
| Hedge 2018 S2 | flanker | congruent | 231.5 | 0.928 | 422.1 | 91.9 |
| Hedge 2018 S2 | flanker | incongruent | 208.0 | 0.840 | 470.5 | 119.4 |
| Hedge 2018 S2 | stroop | congruent | 225.0 | 0.913 | 614.8 | 177.2 |
| Hedge 2018 S2 | stroop | incongruent | 219.0 | 0.884 | 695.1 | 215.2 |
| Hedge 2019 | flanker | congruent | 182.0 | 0.930 | 372.0 | 71.9 |
| Hedge 2019 | flanker | incongruent | 156.0 | 0.807 | 402.0 | 94.4 |
| Hedge 2019 | stroop | congruent | 171.5 | 0.857 | 536.5 | 156.6 |
| Hedge 2019 | stroop | incongruent | 160.0 | 0.808 | 603.0 | 201.7 |
| Enkavi holdout | flanker | congruent | 48.0 | 0.981 | 626.0 | 108.9 |
| Enkavi holdout | flanker | incongruent | 46.0 | 0.935 | 683.0 | 113.6 |
| Enkavi holdout | stroop | congruent | 47.0 | 0.976 | 659.8 | 143.7 |
| Enkavi holdout | stroop | incongruent | 46.0 | 0.925 | 764.4 | 173.7 |

## Descriptive synthesis

Four original 10% contrasts; sampling SE estimated from the new shared-person bootstrap SD, not reconstructed from rounded CI limits. REML under independence and modified Hartung–Knapp t interval (scale floor 1). With four settings and potentially overlapping Hedge samples (overlap has not been established), the heterogeneity estimate is highly uncertain; this pooled interval is descriptive only, not a population-wide inference; tau-squared=0 is a boundary, not evidence that true heterogeneity is zero. Common-effect and GLS normal intervals are sensitivity summaries under assumptions, not confirmatory tests.

- Common effect: +0.073 [+0.013, +0.133].
- REML + modified HK: +0.073 [-0.024, +0.170]; tau-squared = 0.000000.
- All four leave-one-out modified HK intervals include zero.

| Assumed within-Hedge sampling correlation | GLS common effect | Nominal normal interval |
|---:|---:|---|
| 0.0 | +0.073 | [+0.013, +0.133] |
| 0.3 | +0.077 | [+0.008, +0.145] |
| 0.6 | +0.078 | [+0.004, +0.153] |
| 0.9 | +0.075 | [-0.004, +0.153] |

![Descriptive synthesis; nominal individual intervals](../figures/methods-extension/descriptive-pooling.png)

These assumed correlations are scenarios, not measurements. WashU Stroop-only and EPIC repeated pairs are excluded because they do not provide comparable independent estimates. See [Röver et al. (2015)](https://doi.org/10.1186/s12874-015-0091-1) and [Cochrane Handbook chapter 10](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-10) for few-study caution.

## Scope and reproducibility

[Machine-readable results](methods_extension/results.json), [analysis code](methods_extension/run.py), [figure renderer](methods_extension/render.py), [candidate data screen](METHODS_SOURCE_SCREEN.md). Run from the repository with verified external inputs only:

    python -m analysis.methods_extension.run --data /external/verified-inputs --out /external/new-methods-results.json
    python -m analysis.methods_extension.render --input analysis/methods_extension/results.json --out /external/new-plots

No new human validation, independent validity criterion, license grant or institutional clearance. The original hypotheses and historical protocols remain untouched. Six historical replay checks are in [replay-verification](methods_extension/replay-verification.json).

[Independent arithmetic and presentation audit](../docs/PRESENTATION_AUDIT.md): full-cell ICCs and actual trim fractions were recomputed separately on pinned inputs, with no change to the original results or intervals.
