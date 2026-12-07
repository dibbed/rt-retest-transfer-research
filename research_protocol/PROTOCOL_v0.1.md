# Does an RT scoring rule selected for retest agreement transfer?
Locally frozen 2026-12-04 after inspecting schemas, wave counts, and RT ranges, before computing pipeline outcome comparisons. Not a publicly preregistered or confirmatory study.

Primary question: Does the scoring rule selected to maximize absolute retest agreement on development tasks and participants improve on a fixed conventional reference for a different task on held-out participants? This is a question about transport of a selection decision, not about the best scoring rule or validity of a psychological construct.

Sources: Enkavi et al. (2019), via versioned IRW v17.0, Stroop and Simon for selection and ANT Flanker as held-out task. Shared recoded identities across sources must be verified before analysis. Unique persons with baseline and retest, CC BY-labeled IRW release. Treat ANT neutral trials as ineligible for the incongruent−congruent contrast. Retain correct responses only; ANT cue conditions pooled. No demographic, geographic, clinical, or identity linkage. No raw trial redistribution. An independently recruited cohort may be used for external testing only if exact task, wave, and accuracy mapping can be verified; it will never be used to select the score.

Pipelines (RT in seconds; score = incongruent location minus congruent location separately each wave):
1. reference mean, window [0.20,2.0].
2. median, same window.
3. 10% symmetric trimmed mean per condition, same window (trim floor(0.10n) each tail).
4. mean, stricter window [0.25,1.25].
5. median, stricter window [0.25,1.25].
6. mean, broader window [0.15,2.50].
7. mean after median ± 3.5 × 1.4826 MAD within person, wave and condition after full reference window; if MAD is zero use the window-only set.
Different summaries are different operationalizations; no clinical or construct-validity conclusion.

Eligibility: at least 15 retained trials in each condition at each of both waves under all seven pipelines on all three source tasks. Use one common cohort so no pipeline can gain from sample composition. Report pair and eligible counts separately per task and intersection. A nonunique display position is not a trial key; preserve the rows provided and report exact duplicate patterns without automatic deduplication. Use only finite times and valid declared wave/condition/accuracy values. Reject unexpected schema. Sort eligible IDs then use a deterministic SHA-256 rank seeded by the string "rt-transfer-v01-391"; first floor(0.60N) development, remaining held out, same participants across tasks, disjoint development and evaluation. Do not select or refit scoring rules on held-out outcomes.

Selection metric: simple mean of ICC(A,1) of conflict scores on development Stroop and Simon, tie order favoring earlier entries. Holdout endpoint: paired difference in ICC(A,1) versus fixed reference on test participants' ANT Flanker. Report both component ICCs, Pearson r separately for rank-order stability, scores by wave and mean retest change on the same subjects. ICC may be negative; formula is a two-way ANOVA method of moments for single-score absolute agreement. Development versus held-out analysis of the selection contrast on Stroop and Simon is a secondary optimism diagnostic, not replication. For primary difference, report percentile paired bootstrap over participants (2,000 replicates; seeded), conditional on the selected rule; it does not include uncertainty of reselection and, with the same rule as baseline, Δ=0 by construction. Do not convert exploratory contrasts to significance claims or pool test metrics from linked participants. Check five deterministic alternative splits as sensitivity; the main split is never replaced.

External option: use source author's labeled trial-level experiment, same frozen scoring rule (no re-selection), separate eligibility with same rules, external bootstrap descriptive. Keep task mismatch, sampling/demographic differences, and source rights explicit. Only process independently recruited cohort if no shared-ID promise is needed; do not infer overlap absence from arbitrary pseudonyms.

Exact ordered cutoffs (milliseconds): mean 200–2000 (reference), mean 200–1500, mean 150–2500, median 200–2000, 10%-each-tail trimmed mean 200–2000, MAD-trimmed mean 200–2000, mean 250–1200. Tie order is this list. Source RTs are in seconds. 
