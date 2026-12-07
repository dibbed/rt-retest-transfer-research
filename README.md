# RT Retest Transfer

**Exploratory research | public portfolio and reproducibility snapshot | not peer reviewed**

[![Offline research checks](https://github.com/dibbed/rt-retest-transfer-research/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/rt-retest-transfer-research/actions/workflows/ci.yml) · [فارسی](README.fa.md)

Does removing the fastest 10% and slowest 10% of responses within each condition improve agreement between two test sessions, and does that improvement differ between Stroop and Flanker? This repository contains analysis code, aggregate evidence, fixed exploratory protocols and reproducibility checks. No participant-level data are bundled. The aim is to make the reasoning and computations inspectable, not to claim that trimming always improves measurement.

[MIT license: 18 selected original Python files](LICENSE.md) · [License scope](docs/LICENSING_SCOPE.md)

**Main finding:** All four original 10% contrasts favor Flanker in point estimates, but all four within-cohort simultaneous intervals include zero. Descriptive pooled contrast .073 [−.024, .170] (modified Hartung–Knapp; independence assumed). With four settings and potentially overlapping Hedge samples, the heterogeneity estimate is unstable; a zero estimate does not establish homogeneity. No universal improvement or validated alternative rule.

[New sensitivity report and four figures](analysis/METHODS_EXTENSION_RESULTS.md) · [Data-source screening](analysis/METHODS_SOURCE_SCREEN.md)

![Flanker and Stroop scoring design](figures/review/scoring-design.svg)

## Evidence

Correct finite responses, 200–2,000 ms; minimum 15 trials per condition and session. Trimming is done separately per person, session and condition; agreement is a group-level statistic, not a guarantee of improved stability for each individual. The score is incongruent minus congruent response time. Compare arithmetic means with a 10% trim at each tail using ICC(A,1). The actual removed count is floor(0.10 × n) per tail: at n=15, two of 15 responses (13.33%) are removed in total, leaving 13. The four original contrasts compare the gains for both tasks on the same people.

| Dataset | n | ICC gain contrast | Original nominal 95% CI | Within-cohort simultaneous 95% CI |
|---|---:|---:|---|---|
| Hedge 2018 S1 | 47 | +0.027 | [-0.100, 0.138] | [-0.157, 0.210] |
| Hedge 2018 S2 | 60 | +0.091 | [-0.028, 0.228] | [-0.107, 0.289] |
| Hedge 2019 | 47 | +0.069 | [-0.072, 0.188] | [-0.103, 0.241] |
| Enkavi holdout | 60 | +0.097 | [0.0006, 0.207] | [-0.025, 0.220] |
| WashU Stroop only (different estimand) | 25 | +0.004 | [-0.058, 0.074] | N/A |

**Interval interpretation:** Original nominal intervals use the original bootstrap seed; only Enkavi narrowly excludes zero. The later simultaneous intervals use a separate fixed seed and cover four nonzero trim settings within each cohort, not all cohorts jointly. All four simultaneous 10% intervals include zero. WashU is Stroop only, so the paired contrast interval is not applicable.

![Original paired contrasts and separate Stroop-only check](figures/review/task-transfer.png)

The initial cohort eligibility was target-informed; [the correction](phase2/documentation/ERRATUM.md) documents the source-only reanalysis. The four original point estimates favored Flanker, but the intervals are uncertain. The independent EPIC check used nine people and four task-specific sessions: ICC contrasts +0.119 and -0.036 across the two pairs; median within-person repeat variation increased under trimming for both tasks. These same nine people do not constitute two independent samples. Reliability does not establish construct validity.

![Independent exploratory external check](figures/review/external-check.png)

## Reproduce

Python 3.12. Install in an isolated virtual environment:

    python -m pip install -r requirements.txt -r requirements-epic.txt -r requirements-qa.txt -c constraints-validation.txt
    python -m scripts.qa
    python -m scripts.check_statistics
    python -m scripts.check_presentation
    python -m unittest discover -s tests -v
    python -m unittest discover -s phase3/simulation/rt_synthetic_mechanisms -v

These are offline checks and synthetic tests, not independent human validation. See [presentation and independent arithmetic audit](docs/PRESENTATION_AUDIT.md). With lawful access, fetch source files to a **new directory outside the checkout**:

    python -m scripts.reproduce fetch-inputs --data /external/new-inputs
    python -m scripts.reproduce replay --data /external/new-inputs --out /external/new-results

[EPIC and extension instructions](analysis/README.md). Historical source data and generated participant records must stay external. No raw-data redistribution.

## Read the study

- [Research report](manuscript/reviewer-draft.md), [bibliography](manuscript/references.bib), [validation extension](docs/VALIDATION_EXTENSION.md)
- [Phase 1 protocol](research_protocol/PROTOCOL_v0.1.md), [Phase 2 protocol](phase2/PROTOCOL.md), [Phase 3 protocol](phase3/PROTOCOL.md), [EPIC protocol](analysis/EPIC_PROTOCOL.md)
- [Data provenance and rights](docs/DATA_AND_GOVERNANCE.md), [citation](CITATION.md), [Persian summary](README.fa.md)

The contribution is a bounded test of a scoring decision, not a new estimator. No journal approval, public registration or human scientific endorsement is claimed.

**Research governance:** [Release scope, AI disclosure and outstanding approvals](docs/RELEASE_STATUS.md) · [Rights](docs/RIGHTS_AUDIT.md) · [References](docs/REFERENCE_AUDIT.md) · [Security](docs/FINAL_SECURITY_REVIEW.md) · [Code licensing](docs/LICENSING_SCOPE.md) · [Change history](CHANGELOG.md). The three exact Enkavi v17.0 tables are CC BY 4.0 with required source attribution; other source terms and ethics remain under review. The scoped MIT grant covers only the code listed in LICENSE.md, not the research data or text.
