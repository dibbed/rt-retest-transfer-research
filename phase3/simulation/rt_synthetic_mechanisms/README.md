# RT trimming mechanisms: synthetic paired-wave simulation

**Synthetic only.** No empirical participant data were used. This is a demonstration of what can happen under stated assumptions, not an explanation fitted to an actual dataset, clinical evidence, or corroboration of an empirical effect.

## Results

All **10,500 core replications** (21 scenarios × 500) met the common eligibility and agreement constraints; a separately frozen post-core extension contributed **1,500** more (3 × 500). Compare the untrimmed mean and the 10%-each-tail trimmed mean on identical simulated trials after the same 200–2,000 ms window and identical complete-case rule.

| Scenario, N=60 and 50 trials/cell unless stated | Mean synthetic ΔICC, trim − mean | MC precision interval for scenario mean | Middle 95% of synthetic group contrasts |
|---|---:|---|---|
| Baseline, 6% independent upward artifacts | +.1352 | [.1312, .1391] | [.0489, .2268] |
| No artifacts, same baseline skew | +.0086 | [.0075, .0096] | [−.0150, .0309] |
| 12% artifacts, same baseline skew | +.0401 | [.0372, .0431] | [−.0287, .1062] |
| Baseline artifacts, N=30 and 20 trials/cell | +.1429 | [.1354, .1503] | [−.0219, .3149] |
| Post-core extension: near-normal, no artifacts | −.0010 | [−.0014, −.0006] | [−.0099, .0082] |
| Post-core extension: near-normal, 1% artifacts | +.0479 | [.0454, .0503] | [−.0022, .1129] |
| Post-core extension: strongly skewed, no artifacts | +.0255 | [.0235, .0276] | [−.0192, .0730] |

Mean synthetic ICC(A,1) under the 6% baseline was .522 for the mean, .657 for trim, and .791 for the same eligible people's latent oracle. Mean ANOVA subject component changed little (2,582→2,595 ms²), while the residual score component fell 2,107→1,117 ms² (latent oracle ~470 ms²). Score RMSE against the latent wave-specific conflict fell 40.55→25.37 ms. The estimator did not erase the imposed practice shift: both scored-wave means changed by about −20 ms. The combined pattern is consistent with the artifact-noise mechanism stipulated here, not an empirical identification of the mechanism.

At N=60, raising trial count from 20 to 100 improved both estimators and narrowed the average ΔICC from +.139 to +.098 in this design. Raising N from 30 to 120 at 20 trials narrowed the synthetic-group spread, without a corresponding increase in mean benefit. Other rows vary latent between-/within-person SD, correlation of wave deviations (not an empirically calibrated elapsed-lag model), skew and practice separately. Benefits were not monotonic in tail contamination in the three tested levels, and a positive scenario mean did not imply every synthetic dataset would show a gain. The near-normal clean extension gives a very small efficiency cost. This extension was specified only after the core results, and is not confirmatory.

The Monte Carlo precision intervals address simulation error in the reported scenario means, not uncertainty about real people or model parameters. Across-simulation quantiles describe how synthetic group results varied under each fixed setting; they are not sampling confidence intervals for an empirical sample. Conversely, even when 500/500 replicates have a positive contrast, this finite sample does not imply the underlying probability is exactly one.

## Reproduce

Tested on Python 3.12.16 and NumPy 2.3.5. No network or data download is used.

```bash
sha256sum -c freeze.sha256
python -B -m unittest -v
python -B simulate.py
(cd extension && sha256sum -c freeze.sha256)
python -B extension/run.py
```

The two local freeze hashes track original and extension protocol/design bytes separately, not public preregistration. `results.csv` and `extension/results.csv` include method-specific agreement, variance components (in s², multiply by 1,000,000 for ms²), wave change, and error against the synthetic oracle, paired ICC contrasts, Monte Carlo precision, and synthetic replication quantiles. JSON outputs preserve the nested method names. Code generates no participant-level output.
