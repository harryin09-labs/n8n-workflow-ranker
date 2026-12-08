# Proposed v2.0.0 release notes

Status **prepared for owner review**. The proposed tag is v2.0.0.

HSL n8n Workflow Ranker V2.0 brings template comparison, audit evidence and a synthetic offline demo into a single review workflow. It includes an offline-capable product showcase with an interactive ranking preview and an illustrative review-time calculator.

## Highlights

- Eight HSL dashboard workspaces with ranked and filtered views, paginated CSV and JSON exports, native Light, Dark and System appearance, and a compact layout.
- Purpose classification separates scheduled execution from booking, recognizes reminders, honors scoped calendar negation, and uses conservative summaries when inputs conflict.
- The workflow audit shows a separate, read-only integration taxonomy for recognized external services, native operations, triggers, generic connectivity, AI roles and unknown identities.
- Workflow-level Metadata Completeness describes the availability of inputs. It is not a probability of correctness or execution success.
- An eight-workflow offline demo, actual synthetic dashboard captures and a silent gallery tour support hands-on evaluation without an AI provider or a live catalog.

## Compatibility

Python 3.11 and 3.12 are covered by regression CI. No database migration is required for these changes. Existing stored confidence values and CSV/JSON keys remain compatible. Existing complexity, scoring and ranking inputs are preserved. Historical catalog descriptions remain as recorded until an approved targeted correction.

Static scores, cost classes and security findings are indicators for review. Calculator values are illustrative assumptions, with no measured benchmark or guaranteed savings.

## Verification reference

[Post-merge master regression run](https://github.com/harryin09-labs/n8n-workflow-ranker/actions/runs/47996124981) on commit 57e52f00431e5a77d6a43e2695dab10e08566824 passed 118 tests in each Python job. Review the showcase PR's exact-head CI before merging, then verify the release candidate on master before tagging.

See the [launch kit](LAUNCH_KIT.md), [scoring methodology](SCORING.md), [license](../LICENSE) and [third-party notices](../THIRD_PARTY_NOTICES.md).
