# Scoring methodology

Sources: [implemented engine](../scoring/score.py), [rubric](../scoring/rubric.yaml) and [scorer agent](../agents/scorer.py). The Python implementation is authoritative for actual behavior.

| Criterion key | Weight |
| --- | ---: |
| `daily_life_practicality` | 15% |
| `automation_value` | 13% |
| `practical_usefulness` | 10% |
| `design_quality` | 10% |
| `reliability` | 10% |
| `ease_of_setup` | 10% |
| `reusability` | 8% |
| `documentation` | 5% |
| `integration_quality` | 5% |
| `security` | 5% |
| `cost_efficiency` | 5% |
| `maintenance` | 4% |
| Total | 100% |

Each criterion receives a raw score and weighted contribution. Base score is the sum of weighted contributions. Final score is the base score minus deductions, clamped to 0–10 and rounded to two decimals. The implementation subtracts 0.3 when the stripped description has fewer than 10 characters (penalty key `missing_setup_documentation`), and 1.0 when the static security score is below 6.0 (key `hardcoded_credentials`). The latter key is a heuristic label, not proof that credentials were found. Both deductions can apply. Each weighted contribution is rounded to four decimal places before summation.

| Range | Label |
| --- | --- |
| 9.00–10.00 | Exceptional |
| 8.00–8.99 | Excellent |
| 7.00–7.99 | Very Good |
| 6.00–6.99 | Good |
| 5.00–5.99 | Average |
| 4.00–4.99 | Below Average |
| 0.00–3.99 | Poor |

Metadata Completeness, value, hidden-gem and AI capability metrics are separate from the overall rating. This metric measures the availability of workflow metadata. It does not represent a verified probability of correctness or successful workflow execution. The stored field is still called confidence_score. Evidence is heuristic and may be incomplete; it is not an execution benchmark, safety guarantee or verified return on investment. Inspect the underlying records and test a chosen workflow yourself.
