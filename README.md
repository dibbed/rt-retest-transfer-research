# RT Retest Transfer

**Exploratory research | public portfolio and reproducibility snapshot | not peer reviewed**

[![Offline research checks](https://github.com/dibbed/rt-retest-transfer-research/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/rt-retest-transfer-research/actions/workflows/ci.yml) · [فارسی](README.fa.md)

Does removing the fastest 10% and slowest 10% of responses within each condition improve agreement between two test sessions, and does that improvement differ between Stroop and Flanker? This repository contains analysis code, aggregate evidence, fixed exploratory protocols and reproducibility checks. No participant-level data are bundled. The aim is to make the reasoning and computations inspectable, not to claim that trimming always improves measurement.

![Flanker and Stroop scoring design](figures/review/scoring-design.svg)

## Evidence

Correct finite responses, 200–2,000 ms; minimum 15 trials per condition and session. Trimming is done separately per person, session and condition; agreement is a group-level statistic, not a guarantee of improved stability for each individual. The score is incongruent minus congruent response time. Compare arithmetic means with a 10% trim at each tail using ICC(A,1). The four original contrasts compare the gains for both tasks on the same people.

| Dataset | n | Difference in ICC gains | Nominal 95% interval |
|---|---:|---:|---:|
| Hedge 2018 S1 | 47 | +0.027 | [-0.100, 0.138] |
| Hedge 2018 S2 | 60 | +0.091 | [-0.028, 0.228] |
| Hedge 2019 | 47 | +0.069 | [-0.072, 0.188] |
| Enkavi holdout | 60 | +0.097 | [0.0006, 0.207] |
| WashU Stroop only (different estimand) | 25 | +0.004 | [-0.058, 0.074] |

![Original paired contrasts and separate Stroop-only check](figures/review/task-transfer.png)

The initial cohort eligibility was target-informed; [the correction](phase2/documentation/ERRATUM.md) documents the source-only reanalysis. The four original point estimates favored Flanker, but the intervals are uncertain. The independent EPIC check used nine people and four task-specific sessions: ICC contrasts +0.119 and -0.036 across the two pairs; median within-person repeat variation increased under trimming for both tasks. These same nine people do not constitute two independent samples. Reliability does not establish construct validity.

![Independent exploratory external check](figures/review/external-check.png)

## Reproduce

Python 3.12. Install in an isolated virtual environment:

    python -m pip install -r requirements.txt -r requirements-epic.txt -r requirements-qa.txt -c constraints-validation.txt
    python -m scripts.qa
    python -m scripts.check_statistics
    python -m unittest discover -s tests -v
    python -m unittest discover -s phase3/simulation/rt_synthetic_mechanisms -v

These are offline checks and synthetic tests, not independent human validation. With lawful access, fetch source files to a **new directory outside the checkout**:

    python -m scripts.reproduce fetch-inputs --data /external/new-inputs
    python -m scripts.reproduce replay --data /external/new-inputs --out /external/new-results

[EPIC and extension instructions](analysis/README.md). Historical source data and generated participant records must stay external. No raw-data redistribution.

## Read the study

- [Research report](manuscript/reviewer-draft.md), [bibliography](manuscript/references.bib), [validation extension](docs/VALIDATION_EXTENSION.md)
- [Phase 1 protocol](research_protocol/PROTOCOL_v0.1.md), [Phase 2 protocol](phase2/PROTOCOL.md), [Phase 3 protocol](phase3/PROTOCOL.md), [EPIC protocol](analysis/EPIC_PROTOCOL.md)
- [Data provenance and rights](docs/DATA_AND_GOVERNANCE.md), [release gates and AI disclosure](docs/RELEASE_STATUS.md), [security review](docs/SECURITY_REVIEW.md), [citation](CITATION.md), [Persian summary](README.fa.md)

The contribution is a bounded test of a scoring decision, not a new estimator. No journal approval, public registration, code license grant or human scientific endorsement is claimed.

[Rights audit](docs/RIGHTS_AUDIT.md) · [Reference audit](docs/REFERENCE_AUDIT.md) · [Code licensing and third-party rights](docs/LICENSING_SCOPE.md).

**Data rights update (2026-12-05):** IRW confirmed the exact Enkavi v17.0 tables are CC BY 4.0, including attributed aggregate results and original plots. Cite both [Enkavi et al. (2019)](https://doi.org/10.1073/pnas.1818430116) and [Domingue et al. (2025)](https://doi.org/10.3758/s13428-025-02796-y). Other source permissions and ethics review remain pending; see [rights audit](docs/RIGHTS_AUDIT.md).

[Change history](CHANGELOG.md) · [Security review](docs/FINAL_SECURITY_REVIEW.md). This repository is a public research snapshot for inspection; it is not a journal publication, a registered preprint, or a licensed open-source release. No general code license has been granted. Source terms and institutional ethics remain under review. Do not treat public source availability as permission to redistribute participant data.
