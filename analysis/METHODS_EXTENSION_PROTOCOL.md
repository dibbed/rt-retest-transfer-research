# Methods extension: fixed exploratory protocol

Recorded 2026-12-07 before computing any new extension outcomes. Earlier findings are known; this is not confirmatory preregistration. Baseline private main 0065ca07e86ea05c3d28529ba85782d0202a0d13; public snapshot 80ffd27c1db3aaaff738f0eeeb928b0406b5e371. No previous output may be overwritten.

## Data and estimands
Use four historical paired settings, hash-verified input files and original source-only Enkavi holdout; no additional cohort without documented eligibility, rights and separate protocol. Same 15 correct finite trials per cell, inclusive 200--2000 ms. Flanker minus Stroop difference in trimmed-minus-arithmetic ICC(A,1) remains original estimand. ICC(C,1) secondary. Report actual trimmed fraction floor(n*p)/n and all settings (0, .05, .10, .15, .20). Whole-person shared bootstrap 10,000 draws for full-cell estimates, seed 20261207; retain undefined draws as counts, require 95% finite. Simultaneous basic centered max-error intervals across four nonzero trims within each cohort (descriptive exploratory family). Never choose a winning rule.

## Trial budget
15,20,30,40,60,80, full. 100 subsamples per budget, seed fixed 20261208; nested same random trial order across budgets, all trims use identical selected trials. Available roster at each budget and fixed roster with >=80 per cell; if fixed roster <8, report unavailable, do not change threshold. Report medians, 2.5/97.5% subsampling quantiles, range, n and split-half median differences as Monte Carlo diagnostic (not confidence intervals). Full on each cohort reported separately. Minimum n=8. No person-level output.

## Rival scores
Mean, median, 10% winsor, Huber, mean log RT (different scale), wave-local leave-one-out EB as historical benchmarks. Add conditional truncated ex-Gaussian and shifted lognormal expected RT within 200--2000 ms, only cells >=40; deterministic bounds and three starts, mark failed/boundary fits; compare on common complete roster >=8, report attrition. No psychological interpretation of distribution parameters. If computational constraints prevent fit or independent checks, report partial, no substitute results.

## Agreement and design
Report ICC(A,1), ICC(C,1), Pearson/Spearman, session shift, difference SD, RMSE, agreement limits and SEM defined SD(diff)/sqrt(2) (random repeat error only). Group-level summaries only; no individual Bland--Altman points. Report source-documented task design and missing features, not causal inference from four cohorts.

## Hierarchical
Extend Gaussian random-intercept trial-sampling-variance model using bootstrap uncertainty, fixed seed, report boundary and failures. Full trial-level RT model requires validated truncated likelihood, identification, simulation recovery and independent evaluation; no latent reliability compared as if observed ICC. Synthetic scenarios must be explicitly labeled. No criterion analysis without verified independent measure and separate fixed protocol.

## Meta-analysis
Four original paired contrasts; obtain bootstrap SD on same paired arrays. Common effect and REML random effects under independence with modified Hartung--Knapp t interval; leave one out. GLS common effect sensitivity assuming equal sampling error correlation 0,.3,.6,.9 among three Hedge settings; not estimates of actual overlap. No WashU or EPIC in pooled estimand. Do not treat exploratory pooling as confirmation.

## Release and stopping
Keep primary outcomes, protocol and history immutable; verify all outputs, source hashes and tests. No raw or individual export. Stop if input digest mismatch or eligibility impossible; report unavailable, not imputed. No automatic license grant. Human ethics and authorship remain pending. Only reviewed aggregate files/code may be transferred to public snapshot, with noreply metadata and passing CI. New results not a reason to alter protocol. Any deviations recorded before reporting.
