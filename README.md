<div align="center">

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/banners/hero-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/banners/hero-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/banners/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banners/hero-light.svg">
  <img alt="HSL n8n Workflow Ranker — Stop searching. Start automating." src="assets/banners/hero-light.svg" width="100%">
</picture>

# n8n Workflow Ranker

**Stop searching. Start automating.**

Workflow discovery · Evidence-based ranking

[![Harpreet Singh Lab](https://img.shields.io/badge/Harpreet%20Singh%20Lab-0D1117?style=flat-square&logo=github&logoColor=white)](https://github.com/harryin09-labs) ![Focus](https://img.shields.io/badge/Focus-Automation-0969DA?style=flat-square)

</div>

---

<p align="center">
  <a href="https://github.com/harryin09-labs/n8n-workflow-ranker/actions/workflows/regression.yml"><img src="https://github.com/harryin09-labs/n8n-workflow-ranker/actions/workflows/regression.yml/badge.svg?branch=master" alt="Regression CI on master"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square" alt="Tested Python versions 3.11 and 3.12"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16804B?style=flat-square" alt="MIT license for HSL-owned software"></a>
  <a href="#quick-demo"><img src="https://img.shields.io/badge/Demo-Offline-0969DA?style=flat-square" alt="Offline synthetic demo"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/Security-Policy-475569?style=flat-square" alt="Security reporting policy"></a>
</p>

**Discover, audit and rank n8n workflow templates using evidence rather than popularity alone.** Built for developers, automation agencies, AI builders and teams choosing their next automation.

[Try the offline demo](#quick-demo) · [Preview the showcase](#v20-showcase) · [Scoring methodology](docs/SCORING.md) · [Technical docs](#documentation)

| 12 scoring dimensions | 8 dashboard sections | 8 synthetic demo workflows |
| :---: | :---: | :---: |
| Weighted scores and evidence | Explore, compare and shortlist | No live catalog or LLM needed |

## V2.0 showcase

The [static showcase source](docs/showcase/index.html) includes an interactive synthetic explorer, evidence and taxonomy explanations, and an illustrative ROI calculator. To preview it offline, open docs/showcase/index.html in a browser from a local checkout. **Public GitHub Pages deployment is pending owner approval.**

| Overview · Light | Workflow audit |
| --- | --- |
| ![Synthetic dashboard overview with eight discovered and analyzed workflows](docs/showcase/assets/overview-light.webp) | ![Synthetic workflow audit with Metadata Completeness and score summary](docs/showcase/assets/workflow-audit.webp) |

[Leaderboards](docs/showcase/assets/leaderboards.webp) · [Workflow Explorer](docs/showcase/assets/explorer.webp) · [Recommendations](docs/showcase/assets/recommendations.webp) · [Dark overview](docs/showcase/assets/overview-dark.webp) · [Compact mobile](docs/showcase/assets/overview-mobile.webp) · [Silent dashboard tour](docs/showcase/assets/dashboard-tour.mp4)

These are real dashboard captures generated from the project's original fictional fixtures. V2.0 adds a separate read-only integration taxonomy for recognized services, execution roles, capabilities and unknown node identities. Purpose rules distinguish scheduled execution, reminders and genuine appointment booking.

**Metadata Completeness** measures the availability of workflow metadata. It does not represent a verified probability of correctness or successful workflow execution. The stored score and CSV/JSON field contracts are preserved. The derived taxonomy does not change the legacy integration inputs used for complexity, scoring and rankings. Existing catalog descriptions remain as recorded. No schema migration is required.

See the [proposed v2.0.0 notes](docs/RELEASE_NOTES.md) and [publication checklist](docs/LAUNCH_KIT.md#publication-checklist).

## The problem and solution

| Question | Answer |
| --- | --- |
| Main problem | Finding the right workflow takes manual research. |
| Why it exists | Popularity alone cannot establish quality, security or usefulness. |
| How HSL addresses it | Discover, extract, analyze, audit, score, deduplicate and rank templates. |
| Practical benefit | Reduce repetitive comparison work and focus human review on promising candidates. |

## Use cases

| Who it helps | Practical one-liner |
| --- | --- |
| n8n developers | Compare workflow candidates before building or adapting an automation. |
| AI agent builders | Find candidates with agent and RAG components. |
| Automation agencies | Compare setup complexity and cost indicators for client projects. |
| Small businesses | Identify everyday automation opportunities worth evaluating. |
| Security reviewers | Prioritize templates with static security findings for manual inspection. |
| Beginners | Find simpler examples to learn from before tackling complex integrations. |
| Cost-conscious users | Filter candidates by estimated dependency cost. |
| Advanced builders | Explore hidden gems and detect similar workflow patterns. |

## Quick demo

Start with eight original fictional workflows. Python 3.11 and 3.12 are covered by CI. Git and internet access are needed to obtain the source and install dependencies; the seeded demo itself is offline.

**Windows PowerShell**

```powershell
git clone https://github.com/harryin09-labs/n8n-workflow-ranker.git
cd n8n-workflow-ranker
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m demo.seed --database data/hsl_demo.db
$env:DATABASE_PATH = "data/hsl_demo.db"
$env:ENABLE_AI_SCORING = "false"
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

**Linux / macOS**

```bash
git clone https://github.com/harryin09-labs/n8n-workflow-ranker.git
cd n8n-workflow-ranker
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m demo.seed --database data/hsl_demo.db
DATABASE_PATH=data/hsl_demo.db ENABLE_AI_SCORING=false .venv/bin/python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open http://127.0.0.1:8501. For subsequent runs, choose a new database filename in both the seed command and DATABASE_PATH; existing files are refused. If using Python 3.12, substitute the corresponding interpreter. Demo IDs, creators, views and content are fictional; scores are calculated by the engine. Links use reserved example.invalid placeholders, not actual templates.

Expected result: eight discovered and eight analyzed fictional workflows in the dashboard. The offline pipeline and Streamlit AppTest are regression-tested. See the [authentic synthetic dashboard captures](#v20-showcase). The separate architecture graphics illustrate the pipeline. See [installation and live operation](docs/INSTALLATION.md) for API, updates and configuration.

## How it works

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/diagrams/workflow-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/diagrams/workflow-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/workflow-light.svg">
  <img src="assets/diagrams/workflow-light.svg" alt="CLI trigger, authorized discovery, extraction, analysis, scoring, deduplication, ranking, SQLite and dashboard or API" width="100%">
</picture>

| Stage | What happens |
| --- | --- |
| 1. Trigger | Run the Python CLI manually; the separate offline seed command starts a local demo. |
| 2. Runtime | Python on a local computer or self-hosted server, storing results in SQLite. |
| 3. Processing / AI | Authorized live discovery and crawling, graph extraction, classification, static security review, deterministic scoring and deduplication. The AI provider is optional; the core scoring engine does not require an LLM. |
| 4. Result | Ranked workflows, evidence and recommendations in Streamlit and the FastAPI REST interface. |

The offline path bypasses live discovery. Live access, caching and redistribution require appropriate rights and compliance with applicable terms.

## What you can explore

- Compare ranked candidates and inspect the evidence behind their scores.
- Filter workflows by complexity, dependency cost and integrations; explore static security findings and duplicate relationships.
- Use the recommendation engine to shortlist candidates, then validate suitability yourself.

## How scoring works

The engine combines 12 weighted criteria into a 0–10 score, subtracts applicable penalties and clamps the result to 0–10.

| Dimension | Weight |
| --- | ---: |
| Daily-life practicality | 15% |
| Automation value | 13% |
| Practical usefulness | 10% |
| Design quality | 10% |
| Reliability | 10% |
| Ease of setup | 10% |
| Reusability | 8% |
| Documentation | 5% |
| Integration quality | 5% |
| Security | 5% |
| Cost efficiency | 5% |
| Maintenance | 4% |
| **Total** | **100%** |

Scores of 9–10 are Exceptional; 8–8.99 Excellent; 7–7.99 Very Good. Lower bands and penalties are explained in the [scoring methodology](docs/SCORING.md). Scores are static-analysis estimates, not proof that a workflow is safe, reliable in execution or profitable.

## Measurable benefits

**Illustrative scenario — not a measured benchmark or guaranteed savings.**

| Assumption | Example |
| --- | ---: |
| Workflows reviewed per week | 50 |
| Manual review time per workflow | 8 minutes |
| Assisted review time per workflow | 1 minute |
| Manual review total | 400 minutes |
| Assisted review total | 50 minutes |
| Potential time saved | 350 minutes (5 h 50 min/week) |
| Assumed value of time | INR 500/hour |
| Potential weekly time value | INR 2,917 (rounded) |

Formula: weekly hours saved = workflows × (manual minutes − assisted minutes) ÷ 60. Time value = hours saved × hourly value. Include setup, crawling, validation and ongoing costs in a real comparison. Time value is not cash savings. For five review days per week, the same hypothetical workload averages 70 minutes saved per day. No actual user-time benchmark has been performed; see [benchmark plan](docs/BENCHMARKS.md).

## Tools used

| Tool | Role |
| --- | --- |
| Python | Discovery, analysis, scoring and orchestration |
| n8n | Workflow ecosystem being analyzed; not required for the offline demo |
| HTTPX / Requests / Beautiful Soup | HTTP and parsing infrastructure |
| SQLite | Local workflow records, evidence and rankings |
| Streamlit / Pandas / Altair | Interactive dashboard and data presentation |
| FastAPI / Uvicorn / Pydantic | API server and data models |
| Pytest / GitHub Actions | Regression and asset verification |
| OpenAI-compatible provider | Optional integration; default disabled |

## FAQ

**Do I need an API key or n8n installation?** Not for the offline demo or deterministic scoring.

**How do I know the demo worked?** The overview should report eight discovered and eight analyzed workflows. The examples are fictional and their links are intentionally nonfunctional.

**Does it execute imported workflows?** No. It analyzes metadata and graph structure; it is not an n8n execution service.

**Can it guarantee a safe workflow?** No. Static indicators require human review before deployment.

**Can I self-host it?** Yes, the Python application can run on a suitable local or cloud machine. Keep the internal API and dashboard private unless access controls are configured.

**Is everything free?** HSL-owned code is MIT-licensed. Hosting, paid integrations and optional model usage may incur costs; third-party rights remain separate.

**Can I download live catalog data?** Only with appropriate authorization and compliance with applicable access, caching and redistribution terms.

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/INSTALLATION.md) | Setup, CLI, API and troubleshooting |
| [Architecture](docs/ARCHITECTURE.md) | Modules and data flow |
| [Scoring methodology](docs/SCORING.md) | Weights, penalties, rating bands and limitations |
| [Database schema](docs/DATABASE.md) | Fourteen tables and storage |
| [API reference](docs/API.md) | Internal REST endpoints |
| [Benchmark plan](docs/BENCHMARKS.md) | How to measure actual time and cost |
| [Launch toolkit](docs/LAUNCH_KIT.md) | Draft captions, trailer and publication gates |
| [Brand guidelines](docs/BRAND_GUIDELINES.md) | HSL design system |

## Contributing and trust

[Contributing](CONTRIBUTING.md) · [Security reporting](SECURITY.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

Original HSL-owned software and documentation are licensed under [MIT](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md) for exclusions. This is an independent project, not an official n8n product.

If this helps you evaluate workflows, consider starring the repository or sharing feedback through [GitHub Issues](https://github.com/harryin09-labs/n8n-workflow-ranker/issues).
