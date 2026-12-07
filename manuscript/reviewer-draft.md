# Does trimming extreme reaction times improve retest agreement? A paired comparison of Flanker and Stroop

**Exploratory working research report, not submitted or peer reviewed.** This report summarizes the preserved historical analyses and the later independent external check. It is not a claim of confirmed scientific validity.

## Abstract

Cognitive interference tasks can produce robust group effects but unreliable individual difference scores. We examined whether a fixed 10%-each-tail trimmed mean improves absolute test–retest agreement more for Flanker than for Stroop. In four matched-person settings, the difference between task-specific ICC gains ranged from .027 to .097. Three nominal 95% participant-bootstrap intervals included zero; the fourth barely excluded zero. An independent Stroop-only check (n=25) yielded a gain of .004 [−.058, .074] and cannot establish a task interaction. An earlier target-informed sample-selection issue was corrected in a documented retrospective reanalysis. Sensitivity diagnostics show that scoring choices can change individual ranks and variance, so increased agreement does not demonstrate improved construct validity. A fixed external EPIC check (n=9) showed higher median within-person repeat variation under trimming for both tasks; paired ICC gain contrasts were +.119 and −.036 across two session pairs from the same people. A later fixed sensitivity analysis found all four simultaneous 10% intervals included zero; a descriptive pooled effect was .073 [−.024, .170]. The findings support a bounded, reproducible evaluation of a scoring decision, not a universal preprocessing recommendation.

**Keywords:** reaction time; test–retest reliability; trimmed mean; Stroop; Flanker; secondary analysis

## Introduction

The reliability paradox motivates evaluating individual scores, not just group-level effects ([Hedge et al., 2018](https://doi.org/10.3758/s13428-017-0935-1)). Prior retest batteries ([Enkavi et al., 2019](https://doi.org/10.1073/pnas.1818430116)), preprocessing multiverses ([Parsons, 2022](https://doi.org/10.15626/MP.2020.2577); [Kahveci et al., 2024](https://doi.org/10.3758/s13428-023-02109-1)), task calibration ([Kucina et al., 2023](https://doi.org/10.1038/s41467-023-37777-2)) and joint cognitive models ([Molloy et al., 2026](https://doi.org/10.1007/s42113-026-00263-1); [Freund et al., 2025](https://doi.org/10.1162/imag_a_00447)) motivate this narrower comparison. Split-half reliability is distinct from across-session agreement ([Kahveci et al., 2025](https://doi.org/10.3758/s13423-024-02597-y)). Our research question is straightforward: Does removing the fastest 10% and slowest 10% of responses within each condition improve agreement between two test sessions, and does that improvement differ between Stroop and Flanker? We ask about single-score absolute agreement across people, not about whether every participant becomes more stable. A conflict score subtracts a compatible-condition latency from an incompatible-condition latency. An extreme response can move an arithmetic mean; trimming may reduce this influence, but it can also remove meaningful stable differences. We therefore compare the change in agreement directly, rather than equating a change in correlation or a narrower distribution with better psychological measurement. We do not claim a new estimator or priority over these studies.

## Method

### Sources and study design

We used archived Enkavi, Hedge (2018 and [2019](https://doi.org/10.1016/j.concog.2019.102797)) and WashU data. Data were obtained from the Item Response Warehouse (tables enkavi_2019_stroop, enkavi_2019_simon, enkavi_2019_ant_flanker; Redivis dataset item_response_warehouse_3, version 17.0), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original study and warehouse are described by [Enkavi et al. (2019)](https://doi.org/10.1073/pnas.1818430116) and [Domingue et al. (2025)](https://doi.org/10.3758/s13428-025-02796-y). The present study applies secondary preprocessing and reports newly calculated aggregate statistics and plots. We distinguish single-measure absolute agreement from consistency, following [McGraw and Wong (1996)](https://doi.org/10.1037/1082-989X.1.1.30) and [Koo and Li (2016)](https://doi.org/10.1016/j.jcm.2016.02.012). The source-based development roster used Stroop and Simon only. The original Phase 1 roster depended on target availability, although target ICC was not used for rule selection. Phase 2 corrected this using a deterministic source-only 60/40 split (89 eligible development participants; 60 holdout participants); eligibility in the target was evaluated separately. The three Hedge settings share a research programme; recruitment overlap was not established. We do not treat them as independent replications; a later descriptive pooling sensitivity explicitly conditions on uncertain dependence.

### Score construction and eligibility

We retained correct finite congruent and incongruent responses between 200 and 2,000 ms inclusive, requiring at least 15 trials in every condition and wave before trimming. Neutral trials were excluded. For each person, condition and wave, we compared the arithmetic mean with a symmetric 10%-each-tail trimmed mean (floor of 0.1 times the retained count per tail). The conflict score was incongruent minus congruent reaction time. Both methods used the same eligibility roster; both tasks and sessions were required for the paired contrast. No individual scores are included in this repository.

### Agreement and uncertainty

ICC(A,1) denotes a two-way single-measure absolute-agreement intraclass correlation. Absolute agreement penalizes systematic session shifts as well as person-by-session disagreement. Unlike Pearson correlation, it need not remain high if every score shifts by the same amount. Negative estimates are retained. The independent covariance-identity check reconstructs ICCs from archived sample moments rather than performing a separate raw-data bootstrap. The primary descriptive comparison is the difference of the two ICC(A,1) gains (Flanker minus Stroop), with whole-person joint resampling (10,000 draws for the paired contrast). The estimand is the Flanker trimmed-minus-arithmetic ICC gain minus the corresponding Stroop gain. A single shared resample of participants preserves their two tasks, sessions and methods; the conditional percentile intervals are nominal, not multiplicity-adjusted confirmatory tests. The WashU estimand is Stroop only. An independent EPIC archive ([Lee et al., 2025](https://doi.org/10.1038/s41562-025-02198-2); [Lee, Gratton, Kriegmair, & Smith, 2023](https://doi.org/10.17605/OSF.IO/JK9NB)) was screened under a separately fixed private protocol: both tasks, ordinal sessions 2–5, and the same trial eligibility and trim rule. The primary external descriptive estimand was median participant RMS of the two non-overlapping repeat differences; paired ICC gain contrasts were secondary. See the [EPIC protocol](../analysis/EPIC_PROTOCOL.md). The EPIC protocol fixed task-specific ordinals 2–5 before inspecting that archive's outcomes, after earlier study results were known. The first pair and second pair reuse the same nine people; ordinal task sessions are not known calendar-matched days. Phase 3 followed inspection of earlier results and is not confirmatory. See the [full protocol](../phase3/PROTOCOL.md), [source registry](../docs/DATA_AND_GOVERNANCE.md) and [correction](../phase2/documentation/ERRATUM.md).

## Results

![Paired contrast and separate Stroop-only check](../figures/review/task-transfer.png)

**Table 1.** Paired task contrast. ICC gains are trimmed minus arithmetic; contrast is Flanker gain minus Stroop gain.

| Cohort | n | Flanker gain | Stroop gain | Contrast | Nominal 95% interval |
|---|---:|---:|---:|---:|---|
| Hedge 2018 S1 | 47 | +0.087 | +0.060 | +0.027 | [-0.1002, 0.138] |
| Hedge 2018 S2 | 60 | +0.105 | +0.014 | +0.091 | [-0.0278, 0.228] |
| Hedge 2019 | 47 | +0.081 | +0.012 | +0.069 | [-0.0723, 0.188] |
| Enkavi holdout | 60 | +0.080 | -0.018 | +0.097 | [0.0006, 0.207] |

**Table 2.** Absolute-agreement ICC(A,1) of each method on the same people.

| Cohort | Flanker mean | Flanker trim | Stroop mean | Stroop trim |
|---|---:|---:|---:|---:|
| Hedge 2018 S1 | 0.329 | 0.416 | 0.489 | 0.549 |
| Hedge 2018 S2 | 0.532 | 0.637 | 0.563 | 0.577 |
| Hedge 2019 | 0.539 | 0.620 | 0.439 | 0.451 |
| Enkavi holdout | 0.397 | 0.477 | 0.502 | 0.484 |

The independent Stroop-only sample showed a small gain of .004 (n=25; arithmetic ICC .388, trimmed .392; nominal 95% interval [−.058, .074]). In the Enkavi holdout the Flanker gain was .080, with its own interval [−.006, .176]. The positive task contrast is not equivalent to a demonstrated positive Flanker gain. Three original paired intervals include zero; the fourth barely excludes zero. The four contrasts are not a combined confirmatory test. Archived rank, residual and tail diagnostics are summarized in the [exploratory extension](../docs/VALIDATION_EXTENSION.md). All four trial-thinning ranges include zero. Neither rank preservation nor a reduction in residual variance establishes construct validity. Residual variance was lower with trimming in seven of eight archived task-by-cohort comparisons; Enkavi Stroop showed a ratio of 1.172. The lowest archived same-wave rank correlation between scoring methods was .875. Tail ICC ranged from approximately −.202 to .334. In equal-trial thinning all four ranges cross zero, and one median reversed direction. These are exploratory diagnostics, not sampling confidence intervals. The separate random-intercept arithmetic model reached a lower variance boundary for Enkavi Flanker; its near-one latent estimate must not be interpreted as perfect agreement. Synthetic precision scenarios examine imposed assumptions, not empirical power or observed mechanisms.

![Archived residual variance and rank diagnostics](../figures/review/estimator-diagnostics.svg)

### Independent exploratory external check

The Enkavi pinned-source replay reproduced the 60-person interaction to numerical precision. The independent EPIC archive yielded nine eligible people, 72 verified task-session files. Median within-person RMS increased from 6.80 to 9.09 ms in Flanker and from 16.30 to 23.30 ms in Stroop. The median paired trim-minus-mean changes were +2.29 and +4.36 ms, respectively. The difference in ICC gains was +.119 [.005, .351] for ordinal sessions 2/3 and −.036 [−.268, .129] for 4/5, using the same nine people. These contrasts are exploratory; ordinal task sessions are not necessarily shared calendar dates. The published exclusion identity was not verified. See the [full extension](../docs/VALIDATION_EXTENSION.md).

![Independent external check](../figures/review/external-check.png)

### Later exploratory methods extension

A fixed, versioned extension reanalyzed all four historical paired settings. The 0–20% per-tail trim grid and 100 nested subsamples at each eligible budget were specified before new outcomes. All four original 10% contrasts and intervals were reproduced. Within-cohort simultaneous intervals for the 10% contrast all include zero. Enkavi's 15% and 20% within-cohort intervals exclude zero but do not validate a replacement rule on these previously inspected data. In Hedge 2019 the unthinned contrast changes from .069 (47 people) to .005 (46 people satisfying the fixed 80-trial eligibility), emphasizing sensitivity to roster composition. No Enkavi fixed80 roster exists. A descriptive four-setting REML synthesis with modified Hartung–Knapp gives .073 [−.024, .170] under independence; every leave-one-out modified HK interval includes zero. A common-effect GLS sensitivity assuming .9 correlation among Hedge sampling errors also includes zero. Tau-squared at zero is not evidence of homogeneity. These analyses do not increase the number of independent cohorts or constitute confirmation. See the [extension report](../analysis/METHODS_EXTENSION_RESULTS.md) for all settings, actual trim fractions, agreement metrics, historical rival estimators and source-screen limitations.

## Discussion

The direction of the four original paired point estimates warrants further testing, but the intervals and shared research programme limit generalization. A fixed rule may change both noise and meaningful stable variability. No independent criterion validates the interpretation of the resulting scores. The exploratory extensions should not be used to choose a favorable estimator. The independent EPIC check weakens a universal interpretation and is too small to establish population-level agreement or a task interaction. A larger independently recruited paired cohort, with genuine separate sessions, documented trial keys and a prospectively defined external criterion, is necessary for stronger claims.

### Limitations and interpretation

The design is a retrospective exploratory secondary analysis, not a prospectively registered experiment. Task implementations, eligibility, trial budgets, recruitment and retest lags differ; those differences cannot be assigned a causal role. The four original contrasts are not four assured independent cohorts. EPIC has only nine people, its author-exclusion identity is unknown, and the same people contribute both session pairs. No external construct criterion or calendar-lag effect was measured. An increase in ICC can arise from changed between-person variance as well as residual variance. Reporting a favorable interval as proof of universal superiority would overstate the evidence. The negative and boundary results are retained.

### Conclusion

A fixed scoring rule can change absolute retest agreement in task-dependent ways. The original four comparisons favor Flanker in point estimates, but uncertainty, sensitivity to trial budget and the mixed external check prevent a universal recommendation. This study contributes an auditable decision-transfer and paired comparison workflow, not a newly invented estimator or a validated measure of cognitive control.

## Declarations (draft; human approval pending)

**Funding.** Not yet confirmed by accountable authors.

**Competing interests.** Not yet confirmed by accountable authors.

**Ethics approval.** Institutional determination for secondary analysis is pending. No new participants were recruited, contacted or linked across source archives. Public availability is not an ethics waiver.

**Consent to participate and publication.** No new consent was collected. Original-study consent scope and institutional determination must be reconciled before submission; no individual records or identifiable figures will be shared.

**Data and materials availability.** Data sources are listed in the [governance statement](../docs/DATA_AND_GOVERNANCE.md), with versioned access instructions and hashes. Original sources: [Enkavi Stroop](https://itemresponsewarehouse.org/tables/enkavi_2019_stroop/), [Simon](https://itemresponsewarehouse.org/tables/enkavi_2019_simon/), [ANT Flanker](https://itemresponsewarehouse.org/tables/enkavi_2019_ant_flanker/), [Hedge 2018 archive](https://osf.io/cwzds/), [Hedge 2019 archive](https://osf.io/zag7c/), [WashU code/source repository](https://github.com/mcfreund/trr/tree/05b9bc70aff5e02dc3b940bcebdc9f25a9144b35), and [EPIC archive](https://doi.org/10.17605/OSF.IO/JK9NB). The Enkavi IRW v17.0 terms and attributed aggregate dissemination were confirmed in writing by IRW; other source-specific terms and ethics remain unresolved. No raw trial data, participant identifiers or individual scores are distributed. See the [rights audit](../docs/RIGHTS_AUDIT.md).

**Code availability.** The curated [research snapshot](https://github.com/dibbed/rt-retest-transfer-research) includes source, offline tests, reproducibility commands and aggregate outputs for public inspection. A scoped MIT grant covers the original contributions in explicitly listed files; see the [license scope](../LICENSE.md). No blanket code or content license is granted. The private archive and all participant-level inputs remain outside this repository; no project DOI, journal submission or ethics clearance is asserted.

**Author contributions.** Pending verified contributions and approval of the author list. AI is not an author.

**AI assistance.** ChatGPT assisted with research planning, literature screening, implementation, statistical analyses, verification, figure preparation, drafting and review preparation. Human responsibility and final model/version details must be confirmed before submission. No human peer review is claimed.

**Registration.** Exploratory secondary analysis with dated private protocols; no public preregistration or confirmatory status.

## References

Domingue, B. W., Braginsky, M., Caffrey-Maffei, L., Gilbert, J. B., Kanopka, K., Kapoor, R., Lee, H., Liu, Y., Nadela, S., Pan, G., Zhang, L., Zhang, S., & Frank, M. C. (2025). An introduction to the Item Response Warehouse (IRW): A resource for enhancing data usage in psychometrics. *Behavior Research Methods, 57*(10), Article 276. https://doi.org/10.3758/s13428-025-02796-y

Enkavi, A. Z., Eisenberg, I. W., Bissett, P. G., Mazza, G. L., MacKinnon, D. P., Marsch, L. A., & Poldrack, R. A. (2019). Large-scale analysis of test–retest reliabilities of self-regulation measures. *Proceedings of the National Academy of Sciences, 116*(12), 5472–5477. https://doi.org/10.1073/pnas.1818430116

Freund, M. C., Chen, R., Chen, G., & Braver, T. S. (2025). Complementary benefits of multivariate and hierarchical models for identifying individual differences in cognitive control. *Imaging Neuroscience, 3*, Article imag_a_00447. https://doi.org/10.1162/imag_a_00447

Hedge, C., Powell, G., & Sumner, P. (2018). The reliability paradox: Why robust cognitive tasks do not produce reliable individual differences. *Behavior Research Methods, 50*(3), 1166–1186. https://doi.org/10.3758/s13428-017-0935-1

Hedge, C., Vivian-Griffiths, S., Powell, G., Bompas, A., & Sumner, P. (2019). Slow and steady? Strategic adjustments in response caution are moderately reliable and correlate across tasks. *Consciousness and Cognition, 75*, Article 102797. https://doi.org/10.1016/j.concog.2019.102797

Kahveci, S., Bathke, A. C., & Blechert, J. (2025). Reaction-time task reliability is more accurately computed with permutation-based split-half correlations than with Cronbach's alpha. *Psychonomic Bulletin & Review, 32*(2), 652–673. https://doi.org/10.3758/s13423-024-02597-y

Kahveci, S., Rinck, M., van Alebeek, H., & Blechert, J. (2024). How pre-processing decisions affect the reliability and validity of the approach–avoidance task: Evidence from simulations and multiverse analyses with six datasets. *Behavior Research Methods, 56*(3), 1551–1582. https://doi.org/10.3758/s13428-023-02109-1

Koo, T. K., & Li, M. Y. (2016). A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *Journal of Chiropractic Medicine, 15*(2), 155–163. https://doi.org/10.1016/j.jcm.2016.02.012

Kucina, T., Wells, L., Lewis, I., de Salas, K., Kohl, A., Palmer, M. A., Sauer, J. D., Matzke, D., Aidman, E., & Heathcote, A. (2023). Calibration of cognitive tests to address the reliability paradox for decision-conflict tasks. *Nature Communications, 14*(1), Article 2234. https://doi.org/10.1038/s41467-023-37777-2

Lee, H. J., Gratton, C., Kriegmair, V., & Smith, D. M. (2023). *Precise Individual Measures of Inhibitory Control* [Data set]. OSF. https://doi.org/10.17605/OSF.IO/JK9NB

Lee, H. J., Smith, D. M., Hauenstein, C. E., Dworetsky, A., Kraus, B. T., Dorn, M., Nee, D. E., & Gratton, C. (2025). Precise individual measures of inhibitory control. *Nature Human Behaviour, 9*(8), 1613–1630. https://doi.org/10.1038/s41562-025-02198-2

McGraw, K. O., & Wong, S. P. (1996). Forming inferences about some intraclass correlation coefficients. *Psychological Methods, 1*(1), 30–46. https://doi.org/10.1037/1082-989X.1.1.30

Molloy, M. F., Lee, T. G., Jonides, J., Zhang, H., Sellers, J., Heathcote, A., Sripada, C., & Weigard, A. S. (2026). Joint cognitive models reveal sources of robust individual differences in conflict processing. *Computational Brain & Behavior, 9*(2), 319–336. https://doi.org/10.1007/s42113-026-00263-1

Parsons, S. (2022). Exploring reliability heterogeneity with multiverse analyses: Data processing decisions unpredictably influence measurement reliability. *Meta-Psychology, 6*. https://doi.org/10.15626/MP.2020.2577

The [machine-readable bibliography](references.bib) and [reference audit](../docs/REFERENCE_AUDIT.md) retain source metadata; human review of scientific interpretation and APA formatting remains required.
