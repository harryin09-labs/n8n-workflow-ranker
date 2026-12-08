# HSL dashboard design system — Phase 4B

Native Streamlit widgets, system typography, HSL product title and grouped metrics. Sidebar radio selects one of eight existing sections; only that section runs on rerun. Groups of at most three KPI columns and two chart columns reduce crowding. Native theme settings remain the source of truth; custom persistent theme switching is not implemented. No forced background colors or dynamic unsafe HTML. Card links are limited to HTTPS n8n.io workflow paths; synthetic card links are not clickable. No scoring, API or schema changes.

Acceptance: offline AppTest visits all eight sections, checks overview counts, exercises explorer search and blocks network connections. Browser/mobile visual QA, integration search, exports and additional security/performance tests are later milestones.

## Phase 4C — Analytics

Overview uses a consistent SQLite read snapshot, nine native metric cards, ID-matched discovery coverage and last stored check. Counts include all statuses; active records are separately shown. AI-scored means non-null AI score, FREE is an estimated cost class. Five category breakdowns preserve unknown labels; the histogram includes scores 0 and 10, excludes out-of-range values and warns about exclusions. Altair charts use Streamlit theme, tooltips and interactive scales; actual browser interactions and responsive behavior remain unverified. Empty and discovery-only catalogs show actionable guidance. No schema or engine changes.

## Phase 4D — Explorer and rankings

Parameterized literal substring search includes integration records via EXISTS; advanced filters combine with AND. Six allowlisted sorts use deterministic ID tie-breaking. Count and page rows share a read transaction. Page state resets on filter/category changes and clamps to available pages. All 27 cached ranking categories preserved. CSV/JSON downloads are current-page only; CSV protects formula-like strings and JSON preserves values. No full-catalog export, no engine/schema changes. Browser download and responsive QA remain pending.

## Phase 4E — Audit and recommendation presentation

Static evidence chart, base/deduction/final score reconciliation, severity guidance and node inventory. Recommendation example selection and explicit submission retain last results and identify stale inputs. Safe catalog URL helper and cautious wording for unsupported execution/cost claims. Recommendation engine remains heuristic; preferences may be soft signals. Browser QA and broader security/performance testing remain outstanding.

## Phase 4F — Performance and security

Recommendation candidate and integration retrieval uses one transaction and at most two SELECTs, retaining the original match scoring and result schema; query text is no longer logged by the engine. Audit selector capped at 100 matches with title/ID search; audit detail uses one transaction. Duplicate relationships paginated. Database initialization is scoped to session/path and recommendation state clears on database switch. UI inputs bounded and result clearing available. CSV formula mitigation includes full-width prefixes. No schema/dependency changes. This is structural optimization, not a measured latency or RAM benchmark; catalog scanning, per-workflow detail size and browser QA remain limitations.

## Phase 4G — Acceptance and visual verification

Native Streamlit appearance remains the theme source of truth; no custom persistent selector or forced CSS. Sidebar uses auto expansion. Compact layout toggle stacks column groups into single-column native containers for narrow screens; session preference only. Final tests exercise all 27 ranking selectors, all eight compact workspaces, empty search, recommendation submit/clear, export serialization and stricter canonical catalog URLs. Browser testing is separate from AppTest.

### Manual visual acceptance

Seed a fresh synthetic database using README Quick demo. Open the actual app in a browser at desktop (1440x900) and mobile (390x844) widths. Use the Streamlit settings menu to check available light/dark/system appearance; reload and verify native preference behavior. Toggle compact layout, navigate every workspace, test charts, search, pagination and downloads. Capture screenshots of overview, explorer and audit in both themes; ensure no real catalog data or credentials appear. Do not claim browser or persistent-theme verification from automated AppTest alone.

## Phase 4H.1/H.2 — Browser-evidence corrections

User screenshots showed line-like histogram marks and invisible categorical bars in both themes. Explicit orientation and zero endpoints now define filled bar geometry; scale-bound zoom is removed to keep count axes stable; hover tooltips retained. HSL logo, coral theme configuration, compact card summaries and focused default table columns with full-field expanders are added. Native System/Light/Dark is retained; persistence and actual browser rendering require retesting. No catalog edits or reanalysis. Stored problem descriptions are heuristic and require source review.

The workflow audit includes a read-only integration taxonomy derived from recorded node types. It shows named services, execution roles, capabilities and classification confidence, including unknown categories. Existing integration columns, filters and CSV/JSON field names retain their prior contracts. The existing workflow confidence value is displayed as Metadata Completeness. New classifications can be reverted to the previous description generator with HSL_LEGACY_PROBLEM_DESCRIPTIONS=1.
