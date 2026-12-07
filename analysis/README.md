# Exploratory extension (not confirmation)

The archived aggregate report is executable with `python -m analysis.aggregate_diagnostics`. It re-expresses existing results, not new participant evidence. The trial-level tool is tested on synthetic fixtures and has been applied through the Enkavi adapter. A separate EPIC adapter executes the fixed independent exploratory check.

For an authorized, externally stored normalized CSV, use:

    python -m analysis.validation --trials /external/trials.csv --sha256 DIGEST --out /external/new-result.json

Required fields: id (within-study pseudonym), task (flanker/stroop), wave (1/2), condition (congruent/incongruent), trial (original key unique within person/task/wave/condition), correct (0/1), rt_ms (milliseconds). Confirm that the waves are genuine separate sessions, not blocks, and that participant IDs are correctly linked. No guessing units, no pseudo-trials, no raw data uploads. An optional independent criterion CSV with id and criterion columns requires a separate SHA-256 and a prospectively defined interpretation and direction. Correlation with a criterion is not proof of validity. Do not select favorable settings from these diagnostics.

The random-intercept Gaussian model uses arithmetic score estimates and plug-in trial sampling variances, allowing person and session variance and fixed wave means. It estimates latent stability, not the ICC(A,1) of a trimmed observed score. It assumes independent conditional trial errors and no cross-wave residual covariance; it does not model trial order, item effects, or full RT distributions. Boundary estimates and convergence must be inspected; no interval is provided. It is an exploratory benchmark, not a fully validated hierarchical cognitive model.

The optional trial-count diagnostics use 20 repeated subsamples; ranges are not confidence intervals and changing sample eligibility complicates budget comparisons. No individual scores are written. Lag effects cannot be identified from four heterogeneous cohort-level settings; participant-level interval data and a separate protocol are required.

Optional lag_days must represent the actual positive between-session elapsed days for each person/task, consistently recorded on every row; the tool reports descriptive rank associations with absolute retest differences. No lag effect is identified causally. The lower and upper 10% contributions are separated algebraically and summarized with quantiles across people; their sum equals the arithmetic-minus-trimmed contrast for each person/wave. No individual outputs are written.

[Synthetic precision scenario output](planning-results.json) records an actual independent execution of the simulation logic. Re-run `python -m analysis.planning` to compare; the output is not participant evidence.

### Replaying the Enkavi holdout

Supply a directory outside the checkout containing the three exact frozen source files, using the existing source-fetch procedures. Run:

    python -m analysis.enkavi_extension --data /external/inputs --out /external/new-enkavi.json

The [aggregate output](enkavi-extension-results.json) was actually generated from the downloaded, hash-verified files, not a synthetic fixture. Original trial keys are validated as the source composite item/position per person and wave. The analysis retains the frozen 60-person holdout. The Flanker hierarchical model is at a variance boundary and must not be interpreted as perfect reliability.

### Replaying the independent EPIC check

Read [the fixed protocol](EPIC_PROTOCOL.md) and source terms first. The fetcher downloads only the selected public behavioral files and author session mapping, not survey or demographic data. Use new external directories:

    python -m pip install -r requirements-epic.txt
    python -m analysis.epic_fetch --out /external/new-epic
    python -m analysis.epic_extension --data /external/new-epic --out /external/new-epic-result.json

The [pinned fingerprint](epic-source-pin.json) verifies the canonical local manifest without publishing participant file paths; [aggregate results](epic-extension-results.json) contain no individual-level results. The sample is nine people, not a population reliability estimate. Regenerate the external-check plots in a separate disposable copy with:

    python -m analysis.plot_extension

No raw trial files may enter the checkout.
