# Security and release screening (2026-12-04)

- Original reachable Git history screened privately: 22 commits, 277 historical blobs, 7 PDF versions, 3 DOCX versions. Pattern-based scanning and extractable PDF text/metadata and DOCX XML found email and local-path indicators; no recognized credential pattern was reported. This was not a comprehensive third-party secret scanner, OCR audit, or guarantee that no secret exists. No private scan report, raw metadata, or original history is shipped here.
- Independent initial Git history; no copied private Git objects, review emails, reviewer lists, private ZIP export mechanism, manuscript PDFs/DOCX, trial tables, or participant-linked source manifest.
- Runtime/test dependency pins: 17 packages, checked against OSV on 2026-12-04; zero returned advisories. See [record](dependency-audit.json). A new Python 3.12.8 environment resolved all 17 and passed dependency consistency checks. No guarantee about future vulnerabilities.
- 36 repository tests + 4 standalone simulation tests, scoped Ruff, 16 reconstructed ICCs, and internal Markdown links passed locally. Enkavi and EPIC replays matched stored results within the existing numeric tolerance in the independent checkout.
- Bibliography checked against Crossref and publisher records; four initial registry queries were rate-limited, with publication pages used for the EPIC paper, Hedge 2019, split-half paper, and EPIC data DOI. This is a targeted bibliography check, not an exhaustive literature or legal review.
- Release files and preserved source bytes are recorded by [integrity manifest](../release-integrity.json) and [source provenance](source-provenance.json). Hash checks establish byte integrity, not scientific validity or licensing clearance.

The historical source and review candidate remain private. The public snapshot is a separate repository with a fresh root commit and its own CI history; see the [updated security review](FINAL_SECURITY_REVIEW.md). No legal rights, institutional ethics determination or scholarly approval inferred.

Historical source artifacts retain original whitespace and line endings, including CSV CRLF and protocol trailing spaces. These are intentionally preserved to maintain recorded source digests. Newly authored files are checked separately.
