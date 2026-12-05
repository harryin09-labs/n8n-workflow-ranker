# Phase 1E — provenance and redistribution review

Review date: 2026-12-05. Baseline: 55badc46b63ef3d797c9daa6d55a702515a2959c. Status: remediation proposal; owner gates remain open.

## Evidence and scope

Five visible production commits are attributed to harryin09-labs. Prior inspection found no conflicting license markers in the inspected core modules. This supports provenance, not proof of legal ownership. Keep LICENSE unchanged; MIT covers only original HSL-owned software/documentation. Confirm authority to grant that license.

| Material | Evidence | Proposed disposition |
| --- | --- | --- |
| sitemap.xml | 1,500,512-byte n8n catalog snapshot | Remove from tracked current tree once reference checks pass. Use runtime discovery only if permitted; otherwise use user-supplied authorized data or synthetic offline samples. |
| docs/dashboard_demo.gif | 1,153,808-byte recording; capture script uses local dashboard and does not establish dataset provenance | Replace with a capture from a freshly seeded synthetic database; until then remove README embed in remediation PR. Inspect every replacement frame for third-party data and secrets. |
| tests/conftest.py | Named creator identities, catalog titles and metadata | Replace with independently authored fictional workflows and synthetic creator metadata. Preserve graph topology requirements and test coverage. |
| tests/test_discovery.py, tests/test_extraction.py | Catalog IDs, title slugs and creator assertions | Update expectations to fictional records; preserve parse, metadata, graph and normalization assertions. |
| Other tests and documentation | Integration names and example URLs | Review individually; retain factual descriptive identifiers where appropriate; replace copied expressive material or personal metadata. |
| requirements.txt | Third-party dependencies | Keep dependencies under their own licenses; inventory resolved direct/transitive licenses before distribution. |
| Product names/marks | n8n and other integration names | Descriptive use only; no endorsement claim or unapproved logos. |

## Source and usage considerations

n8n's published [Self-Serve Terms](https://n8n.io/legal/self-serve-terms/) reserve rights in website content. Public accessibility does not establish permission to republish the catalog or workflow descriptions. Review the applicable terms and obtain permission or another lawful basis for access, caching, indexing and redistribution before running live discovery. Respect rate limits and access controls; do not circumvent restrictions. This is a conservative engineering review, not a legal determination.

The discovery implementation already fetches a remote sitemap and search endpoint (crawler/discovery_sources.py and agents/discovery.py); config.yaml points to remote URLs. A complete reference check is still required before removing the snapshot. The dashboard capture script reads a local running dashboard and has no synthetic-data guarantee.

## Acceptance gates for remediation

- Owner confirms authority over original HSL code and identifies any imported code or obligations.
- Obtain documented rights for retained third-party content or replace/remove it from the proposed tree.
- Check all references to removed assets; retain local and authorized discovery functionality.
- Run the existing regression suite on Python 3.11 and 3.12, plus synthetic fixture and offline demo smoke tests. Do not weaken existing assertions.
- Review Git history separately: deleting a current file does not remove prior commits or forks. No history rewrite without explicit approval.
- Enable and verify GitHub private vulnerability reporting; no test vulnerability submission is required.
- Review final diff and obtain merge approval; keep PR #1 draft.

No asset deletions, runtime changes, external crawling, history rewriting, security settings changes or merge are authorized by this proposal alone.

## Phase 1F implementation

Reference scan of tracked nonempty text files found no runtime dependency on the bundled sitemap. The old snapshot and GIF are removed from the proposed tree; README uses an offline demo, and capture output is local/ignored. Original fixtures replace named creator metadata and catalog-specific test identifiers. Eight synthetic records are scored by the existing extractor, analyst, scorer and ranking agents in a new database. No live crawling, source-engine changes or history rewrite. CI and owner gates remain to be verified.
