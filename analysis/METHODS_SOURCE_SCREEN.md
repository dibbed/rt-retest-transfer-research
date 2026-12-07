# Bounded independent-source screen (2026-12-07)

This screen considers only the Flanker-versus-Stroop paired retest question. Supplied search reports mainly concerned a separate ADHD temporal-clustering project; those data and findings were not combined with this study. No new outcome estimates were computed during this screen.

## Most relevant lead: Barzykowski et al. (2022)

The [published data descriptor](https://doi.org/10.1016/j.dib.2022.108398) describes 485 online participants, 220 with one additional laboratory session and 100 with two additional laboratory sessions, both Stroop and Flanker and session dates. The same-mode two-laboratory-session subset is particularly relevant. This source is not a verified additional paired analytic cohort yet.

The official OSF node 2gxhy is not public by the API flag and lacks a project license. A view-only URL published in the article permitted file listing and download. Three files were actually downloaded to an external private screening folder:

| File | SHA-256 | Screen |
|---|---|---|
| Raw_Stroop.xlsx | 7b5dc8ebaae9f498b9d7b83116dbafe4582f0a2ca9301959193df6cc3862464e | 111,300 rows, 466 distinct recorded IDs; documented congruency, accuracy, RT in ms, date and trial number |
| Raw_Flanker.xlsx | 80701562c8d9fcd1df9e418e2c1a237a126fedf7eaa0812132cc1bd2c324d82e | 123,084 rows, 466 distinct recorded IDs; practice and main blocks, condition, accuracy, RT and date |
| STROOP_FLANKERS_SART_web_and_lab.xls | 884ba8bbae097e81f826fa247c2a0bb785302eb88173fbf88dfb5d3c76b8cd5b | session summary downloaded; legacy xls reader not installed in the isolated environment |

Candidate key (subjectid, date, blocknum, trialnum) has 980 repeated rows for Stroop and 304 for Flanker (duplicates counted after first occurrence, across the raw tables). These may reflect repeated starts or insufficient key granularity, not necessarily duplicate observations. Need author-documented session mapping, actual distinct dates, practice/prefatory exclusion and unique trial keys; do not silently deduplicate. The publication license is not automatically a grant for every file. Data rights and independent same-mode eligibility remain unresolved; the separate article and its stated intended use justify the bounded metadata/schema screen, not raw redistribution or inclusion here. No RT outcome was computed. No files, IDs, dates, view-only link or row data are committed.

Other leads in the ADHD reports (HYPERAKTIV CPT, ATTLAPSE SART, UCLA/Stanford SST, ABCD SST, medication crossover, CALM-1 Flanker/Go-NoGo) do not establish the paired two-task/two-session criterion. Hedge appears in both projects' research context, but no ADHD clustering score or participant record is reused. Liu et al.'s Flanker/simple RT is not the same paired contrast. This is a bounded screen, not a comprehensive systematic search. No new independent cohort or construct criterion is verified.

The new source is promising enough to retain for future separate review, but no new analysis is justified until its source rights, linkage and session schema are established and a separate protocol fixed.
