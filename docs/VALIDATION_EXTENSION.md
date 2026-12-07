# What the existing results can and cannot tell us

## Archived evidence, re-expressed

![Archived residual variance ratios and lowest rank correlations](../figures/review/estimator-diagnostics.svg)

The following calculations use saved Phase 3 moments, not raw observations or an independent replication. Positive residual reduction may coexist with changed ranks or loss of meaningful individual variance.

| Cohort | Task | Δ ICC(A,1) | Δ ICC(C,1) | Lowest rank correlation | Tail ICC | Residual variance ratio (trim/mean) | ICC range across estimators |
|---|---|---:|---:|---:|---:|---:|---:|
| btsrw_standard | flanker | 0.081 | 0.069 | 0.921 | 0.148 | 0.811 | 0.109 |
| btsrw_standard | stroop | 0.012 | 0.013 | 0.954 | 0.216 | 0.883 | 0.103 |
| enkavi_holdout | flanker | 0.080 | 0.079 | 0.931 | -0.033 | 0.842 | 0.115 |
| enkavi_holdout | stroop | -0.018 | -0.016 | 0.981 | -0.006 | 1.172 | 0.062 |
| hedge1 | flanker | 0.087 | 0.087 | 0.875 | 0.334 | 0.713 | 0.092 |
| hedge1 | stroop | 0.060 | 0.084 | 0.936 | 0.272 | 0.914 | 0.248 |
| hedge2 | flanker | 0.105 | 0.102 | 0.926 | -0.202 | 0.771 | 0.142 |
| hedge2 | stroop | 0.014 | 0.018 | 0.967 | 0.246 | 0.931 | 0.136 |

The range across estimators is descriptive, not a selection criterion; log and shrinkage scores change the measurement. Tail ICC refers to the difference between arithmetic and trimmed interference scores, not an independent measure of attention. A lower residual variance ratio is not evidence that the removed variance is noise.

| Cohort | Nominal interval half-width | Illustrative n for half-width .05 | Thinning range | Median |
|---|---:|---:|---|---:|
| btsrw_standard | 0.130 | 319 | [-0.166, 0.190] | 0.085 |
| enkavi_holdout | 0.103 | 257 | [-0.010, 0.204] | 0.068 |
| hedge1 | 0.119 | 267 | [-0.237, 0.266] | -0.036 |
| hedge2 | 0.128 | 392 | [-0.150, 0.283] | 0.100 |

The illustrative n uses inverse-square scaling from the observed nominal interval; it assumes stable variance and sampling structure. It is not a power calculation or a guarantee. A new cohort needs a prospective simulation with plausible correlation structure, attrition and a scientifically meaningful precision goal. All thinning ranges cross zero; they are random-subsampling ranges, not confidence intervals.

[Machine-readable report](../analysis/aggregate_diagnostics.json) · [Generator](../analysis/aggregate_diagnostics.py) · [Trial-level exploratory tool](../analysis/README.md)

## Data and literature screen

- [Barzykowski et al. (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9249604/) describes files named Raw_Flanker.xlsx and Raw_Stroop.xlsx as well as mean/accuracy tables; the file-level trial schema, original IDs and rights have not been verified. Repeated laboratory sessions make it worth screening if authorized access becomes available.
- [EPIC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13541275/) offers many repeated sessions on both tasks, but very few people, so it is a candidate for within-person precision, not convincing population-level ICC validation.
- [Transparent reporting of RT preprocessing](https://doi.org/10.1016/j.cortex.2023.11.012) identifies reporting gaps; exact order and thresholds in this study are important.
- [Permutation split-half reliability](https://doi.org/10.3758/s13423-024-02597-y) addresses within-session reliability, a distinct estimand from retest absolute agreement.
- [Kahveci et al.](https://doi.org/10.3758/s13428-023-02109-1) already assess both reliability and validity under preprocessing. [Molloy et al.](https://doi.org/10.1007/s42113-026-00263-1) use hierarchical cognitive models and overlapping datasets. Novelty must stay narrow.

The independent EPIC archive was subsequently reanalyzed under a fixed private protocol (see below). No external criterion was evaluated and no calendar-lag effect was estimated. This extension is retrospective and exploratory; retain all outputs rather than optimizing for significance.

## Engineering boundaries

Frozen paths remain in place. The navigation index replaces the need to browse historical reports but does not delete them. The new validation workflow uses read-only repository permissions, checks installed dependency compatibility, and tests synthetic fixtures and archived arithmetic. Exact direct pins remain. The new validation workflow additionally uses [observed transitive constraints](../constraints-validation.txt) and prints installed versions; a hash-based platform lock, vulnerability scan and repository-history secret audit are not claimed. An initial local execution was blocked by a managed job; the separate Windows staging environment later completed the Enkavi and EPIC reanalyses.

A separate [synthetic precision simulation](../analysis/planning.py) provides a reproducible scenario with assumed ICCs and paired error correlations. Run `python -m analysis.planning`; this is not a real-data power guarantee or a prospective sample-size decision. The trial-level tool now also provides lower/upper tail contribution quantiles and an optional participant-lag diagnostic when actual lag days are available.

## Executed synthetic planning scenario

The full 80-repetition, 250-bootstrap-draw scenario was independently executed with NumPy 2.3.5 using the same simulation logic. [Saved output](../analysis/planning-results.json). The assumed task difference is .10; error correlations are imposed, not estimated. Median interval half-widths:

| Synthetic n | Error correlation .5 | Error correlation .9 |
|---|---:|---:|
| 60 | 0.298 | 0.152 |
| 120 | 0.209 | 0.111 |
| 240 | 0.153 | 0.076 |
| 400 | 0.118 | 0.058 |

Even 400 synthetic participants do not guarantee half-width .05 under these assumptions. Monte Carlo error is material at 80 repetitions and 250 draws; this is a planning illustration, not a population power estimate.

## Actual pinned-source replay on Windows

The three Enkavi source CSVs were downloaded from the frozen IRW URLs and matched all original SHA-256 values. The composite source key (id, wave, item, position) was unique for every table. The original source-only split yielded 90 raw development IDs and 60 holdout IDs. The new adapter used only those 60 holdout people and reproduced the original paired interaction .09741495 [ .00061795, .20729752 ] with 10,000 participant bootstrap draws. This is a new exploratory reanalysis of an existing cohort, not a new independent replication.

| Trial budget per condition/wave | Matched n | Median interaction | Range over 20 subsamples |
|---|---:|---:|---|
| 20 | 60 | .066 | [-.012, .140] |
| 40 | 40 | .028 | [-.020, .133] |
| 80 | insufficient | — | — |

The minimum-10 and minimum-20 eligibility analyses retain 60 people and reproduce the locked estimates. The 40-trial budget changes the cohort as well as the number of trials; the ranges are not confidence intervals. The random-intercept arithmetic model converged from three starts for each task. Its Flanker session variance reached the lower optimization boundary, making its near-one latent stability estimate uninformative as a robust estimate of true stability. Stroop's model-dependent latent stability was approximately .901. These are not ICC(A,1) estimates and no model uncertainty interval is supplied. Tail-score ICCs were -.033 and -.006 for Flanker and Stroop. Actual lag days and an independent external criterion were absent. All negative or boundary results remain visible.

[Aggregate output](../analysis/enkavi-extension-results.json) · [Source adapter](../analysis/enkavi_extension.py). Only aggregate derivatives are committed. The four direct dependencies were verified on local Windows (NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, matplotlib 3.10.8).

## Independent paired EPIC check

[Lee et al. (2025)](https://doi.org/10.1038/s41562-025-02198-2) provide repeated interference tasks in the [public EPIC archive](https://osf.io/jk9nb/). Before scoring, a separate [fixed protocol](../analysis/EPIC_PROTOCOL.md) selected task-specific ordinal sessions 2, 3, 4 and 5, both tasks, and the original fixed trial/trim rules. The author workbook mapped ordinal sessions to native run numbers; calendar lag was not established. All nine public participants passed eligibility, and 72 native MAT files were checked against a pinned source manifest. The published exclusion identity was not independently established, so this is not an exact reproduction of that publication's analytic sample.

| Task | Median arithmetic RMS (ms) | Median trimmed RMS (ms) | Median paired change (ms) | People with lower RMS |
|---|---:|---:|---:|---:|
| Flanker | 6.803 | 9.090 | +2.287 | 3/9 |
| Stroop | 16.303 | 23.305 | +4.363 | 3/9 |

RMS summarizes two non-overlapping repeat differences per person (3−2 and 5−4); the paired median change is not the difference of the two marginal medians. Larger RMS means greater repeat variation, not necessarily lower construct validity.

| Same nine participants | Flanker ICC gain | Stroop ICC gain | Difference in gains | Nominal 95% bootstrap interval |
|---|---:|---:|---:|---|
| Ordinals 2/3 | +.010 | −.109 | +.119 | [.005, .351] |
| Ordinals 4/5 | −.071 | −.035 | −.036 | [−.268, .129] |

Both tasks exhibit higher median within-person repeat variation under trimming. The task contrast reverses direction across the two pairs. The first interval does not establish a population effect: nine people, exploratory protocol, and two pairs from the same people limit generalization. These findings count against a universal recommendation and remain reported without estimator tuning. No criterion or calendar-lag effect was measured; survey access was not obtained.

![External repeat variation and paired ICC contrasts](../figures/review/external-check.png)

[Aggregate results](../analysis/epic-extension-results.json) · [Pinned source fingerprint](../analysis/epic-source-pin.json) · [Replay instructions](../analysis/README.md). Local replay against the pinned archive reproduced the aggregate outputs. Raw files remain outside the repository; public accessibility does not establish redistribution permission.
