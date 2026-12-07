# Independent arithmetic and presentation audit (2026-12-07)

This is an additional AI-assisted computational cross-check, not an independent human or peer review. The calculation implementation is separate from the primary analysis. No new empirical estimand, hypothesis test, source or bootstrap interval was introduced.

## Presentation

Both README tables now show the original nominal percentile interval and the later within-cohort simultaneous interval side by side. The original Enkavi nominal interval narrowly excludes zero; its simultaneous interval includes zero. The two sets of intervals come from separately seeded bootstrap analyses. The simultaneous family is four nonzero trim settings within a cohort, not all cohorts jointly. WashU's Stroop-only result is a different estimand and has no corresponding paired interval.

The pooled result is descriptive only. The three Hedge settings could share participants; overlap has not been established. With four settings, heterogeneity estimation is highly uncertain. The fitted zero variance is a boundary, not evidence of homogeneity. The modified Hartung–Knapp interval and dependence sensitivity are retained, not interpreted as confirmation.

## Recalculation with pinned inputs

A separate scalar implementation reads normalized CSVs, reconstructs the source-only holdout using the historical SHA-256 ordering, checks eight-cell eligibility, sorts each cell, and independently computes two-way ANOVA mean squares and ICC(A,1)/ICC(C,1). It does not import scoring or ICC functions from the primary pipeline. It reuses the established source integrity checks. All ten pinned input files passed those checks.

- 80 ICC values (four settings, five trims, two tasks, two ICC types) agreed within absolute tolerance 1e-10.
- 60 actual-trim fraction summaries (minimum, median and maximum across cells) agreed within the same tolerance.
- 30 independent trim calculations agreed with SciPy on deterministic non-linear sequences, across six budgets and five trim percentages.
- The four contrast identities, both README tables and all 20 full-grid rows in the report matched stored JSON to stated rounding.
- The conditional pooled estimate and modified HK interval were recalculated from archived bootstrap standard deviations and the stored tau-squared boundary. This does not independently refit REML or recompute bootstrap distributions.

### Worked arithmetic examples

With 15 valid trials, floor(15 × 0.10) = 1 removed per tail, leaving 13. The actual fraction removed is 2/15 = 0.13333333, or 13.33%, rather than 20%. At 5% the same cell loses no trials. Actual fractions vary by cell; the Enkavi median at 10% is approximately 17.02%.

Enkavi ICC(A,1), independently recalculated from eligible normalized trials:

| Task | Arithmetic | 10% trim | Gain |
|---|---:|---:|---:|
| Flanker | 0.397410253 | 0.476934568 | +0.079524315 |
| Stroop | 0.501649952 | 0.483759314 | -0.017890638 |

Using the displayed rounded inputs, (0.476934568 - 0.397410253) - (0.483759314 - 0.501649952) = 0.097414953. This reproduces the reported contrast of +0.097, not proof of improved construct validity.

Using inverse archived sampling variances and tau-squared=0, the weighted mean is 0.0729945594. The modified HK interval with three degrees of freedom is [-0.0237833088, 0.1697724276]. The zero variance estimate is taken from the archived REML fit; independence remains an assumption.

## How to verify

[Machine-readable aggregate audit](presentation-audit.json) and [independent script](../scripts/check_presentation.py). Offline CI verifies the displayed table and report grid, contrast arithmetic, trim convention and conditional pooling. With lawful access to the exact normalized inputs, the optional raw check independently reconstructs all full-cell point estimates and actual trim fractions:

    python -m scripts.check_presentation
    python -m scripts.check_presentation --data /external/verified-inputs

No raw participant values, IDs or local paths are published in this audit. The original bootstrap intervals, budget subsampling distributions, all historical results and the scoped MIT grant are unchanged. The optional reconstruction is not an independent replication on new people and does not replace a human statistical review.
