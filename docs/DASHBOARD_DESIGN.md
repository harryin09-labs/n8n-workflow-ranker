# HSL dashboard design system — Phase 4B

Native Streamlit widgets, system typography, HSL product title and grouped metrics. Sidebar radio selects one of eight existing sections; only that section runs on rerun. Groups of at most three KPI columns and two chart columns reduce crowding. Native theme settings remain the source of truth; custom persistent theme switching is not implemented. No forced background colors or dynamic unsafe HTML. Card links are limited to HTTPS n8n.io workflow paths; synthetic card links are not clickable. No scoring, API or schema changes.

Acceptance: offline AppTest visits all eight sections, checks overview counts, exercises explorer search and blocks network connections. Browser/mobile visual QA, integration search, exports and additional security/performance tests are later milestones.
