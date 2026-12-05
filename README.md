<div align="center">

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/banners/hero-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/banners/hero-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/banners/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banners/hero-light.svg">
  <img alt="HSL n8n Workflow Ranker — Stop searching. Start automating." src="assets/banners/hero-light.svg" width="100%">
</picture>

# n8n Workflow Intelligence & Ranking System

**Stop searching. Start automating.**

Workflow discovery · Evidence-based ranking

[![Harpreet Singh Lab](https://img.shields.io/badge/Harpreet%20Singh%20Lab-0D1117?style=flat-square&logo=github&logoColor=white)](https://github.com/harryin09-labs) ![Focus](https://img.shields.io/badge/Focus-Automation-0969DA?style=flat-square)

</div>

---

<p align="center">
  <a href="https://github.com/harryin09-labs/n8n-workflow-ranker/actions/workflows/regression.yml"><img src="https://github.com/harryin09-labs/n8n-workflow-ranker/actions/workflows/regression.yml/badge.svg?branch=master" alt="Regression CI on master"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square" alt="Tested Python versions 3.11 and 3.12"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16804B?style=flat-square" alt="MIT license for HSL-owned software"></a>
  <a href="#-quick-demo"><img src="https://img.shields.io/badge/Demo-Offline-0969DA?style=flat-square" alt="Offline synthetic demo"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/Security-Policy-475569?style=flat-square" alt="Security reporting policy"></a>
</p>

> **An autonomous, evidence-based intelligence and ranking system for n8n workflow templates.** Discovers, crawls, analyzes, scores (12 dimensions), deduplicates, and ranks workflows from [n8n.io](https://n8n.io/workflows/) — with an interactive Streamlit dashboard and FastAPI REST API.

---

**Try the dashboard with original synthetic examples:** see [Quick Demo](#-quick-demo). The previous recording has been withdrawn pending a synthetic-data capture.

---

## 📋 Table of Contents
- [🧩 Problem Solved](#-problem-solved)
- [🚀 Use Cases](#-use-cases)
- [⚡ Quick Demo](#-quick-demo)
- [✨ Key Capabilities](#-key-capabilities)
- [How it works](#how-it-works)
- [📂 Project Structure](#-project-structure)
- [🛠️ Installation & Setup](#️-installation--setup)
- [💻 Running the System](#-running-the-system)
- [📊 Database Schema](#-database-schema)
- [🤝 Contributing](#-contributing)

---

## 🧩 Problem Solved

The official n8n template library has **thousands of workflows** — but no quality ranking system. Finding a reliable, well-designed automation that actually solves your problem is like finding a needle in a haystack.

This project solves:
1. **Find Quality Workflows** — Discover templates that are actually reliable and practical, not just popular.
2. **Assess Security & Reliability** — Automatically flag workflows with hardcoded secrets, dangerous `eval()` calls, or insecure webhooks.
3. **Understand Complexity & Cost** — Instantly distinguish between free/low-cost "quick wins" and complex enterprise integrations.
4. **Identify Duplicates/Variants** — Filter out repetitive templates to find original, high-value automation patterns.

---

## 🚀 Use Cases

| User | How They Benefit |
|------|-----------------|
| **Enterprise Security Teams** | Auto-audit templates pre-deployment for secrets and dangerous patterns |
| **n8n Power Users** | Discover "hidden gem" workflows with high reliability and low complexity |
| **Consultants & Agencies** | Compare workflow solutions for clients by cost footprint and estimated time savings |
| **Automation Builders** | Search templates scored across 12 dimensions — design quality, reusability, maintenance |

---

## ⚡ Quick Demo

Explore eight fictional workflows without crawling the live catalog or calling an LLM. Install dependencies first, then use a new, isolated database:

```bash
python -m pip install -r requirements.txt
python -m demo.seed --database data/hsl_demo.db
DATABASE_PATH=data/hsl_demo.db streamlit run dashboard/app.py
```

Windows PowerShell: set `$env:DATABASE_PATH = "data/hsl_demo.db"` before running Streamlit. The seed command refuses existing files. Use a new filename for repeat runs. Demo identities, popularity and workflow content are fictional; scores are calculated by the existing engine, not evidence of real-world savings. Links use reserved `example.invalid` placeholders.

Live discovery (`python -m agents.supervisor --limit 5`) requires network access and appropriate rights to access and process the source catalog. It is separate from the offline demo.

---

## ✨ Key Capabilities

| Category | Features |
|----------|----------|
| **🔍 Discovery** | Automatically finds templates via official sitemaps and search APIs |
| **🤖 Crawler** | Polite crawling with token bucket rate limiting, disk caching, and retry backoff |
| **🧬 Graph Extraction** | Parses node types, triggers, connections, AI components, credentials, databases |
| **🏷️ Classification** | Complexity (Beginner→Expert), Cost (Free→Expensive), Security audit |
| **📊 12-Dimension Scoring** | Practical usefulness, automation value, design quality, reliability, setup ease, reusability, documentation, integrations, security, maintenance, cost efficiency |
| **🔗 Duplicate Detection** | Exact hash + structural fingerprint + semantic Jaccard similarity |
| **🏆 Leaderboards** | 18+ auto-generated categories — Top AI Agents, Best Free, Hidden Gems, etc. |
| **💬 Recommendation Engine** | Natural language query engine backed by database evidence |
| **🖥️ Interactive Dashboard** | Full Streamlit GUI for browsing, filtering, and ranking workflows |
| **🔄 Incremental Updates** | Continuous monitoring with change detection and version history |

---

## How it works

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/diagrams/workflow-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/diagrams/workflow-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/workflow-light.svg">
  <img src="assets/diagrams/workflow-light.svg" alt="CLI trigger, authorized discovery, extraction, analysis, scoring, deduplication, ranking, SQLite and dashboard or API" width="100%">
</picture>

The manual CLI triggers the Python pipeline locally or on a self-hosted server. Live discovery requires authorized network access. The offline demo instead uses fictional fixtures and bypasses the network. The engine extracts workflow graphs, classifies cost and complexity, reviews security, scores and ranks workflows, and exposes results through the dashboard and API. Scoring is deterministic; no LLM is required.

## 📂 Project Structure

```
n8n-workflow-ranker/
│
├── agents/                      # Autonomous Agents Pipeline
│   ├── supervisor.py            # End-to-end pipeline orchestrator
│   ├── discovery.py             # Discovers templates from sitemaps & search
│   ├── crawler.py               # Polite batch crawler
│   ├── extractor.py             # Normalization and database extraction
│   ├── analyst.py               # Complexity, cost, and usefulness analysis
│   ├── security.py              # Security review and finding generation
│   ├── scorer.py                # 12-dimension scoring and persistence
│   ├── deduplicator.py          # Multi-layer duplicate detection
│   ├── ranking.py               # Generates and caches leaderboards
│   ├── updater.py               # Incremental monitoring and versioning
│   └── recommendation.py       # Natural language query engine
│
├── crawler/                     # Low-Level Crawling Infrastructure
│   ├── client.py                # HTTP client with retry, backoff, disk cache
│   ├── discovery_sources.py     # Sitemap XML and Search API parser
│   ├── workflow_page.py         # Full workflow JSON fetcher
│   └── rate_limiter.py          # Token bucket rate limiter
│
├── extraction/                  # Extraction & Normalization
│   ├── metadata.py              # Top-level template metadata
│   ├── workflow_json.py         # Node graph, connections, credentials
│   └── normalization.py         # Type aliases and fingerprint hashes
│
├── analysis/                    # Specialized Analyzers
│   ├── complexity.py            # Complexity classification (Beginner to Expert)
│   ├── cost.py                  # Paid vs Free dependencies & cost notes
│   ├── security.py              # Embedded secrets & vulnerability scanner
│   └── usefulness.py            # Business domain & time saved
│
├── scoring/                     # Scoring Rubric & Metrics
│   ├── rubric.yaml              # Weights and rating label bounds
│   ├── penalties.yaml           # Penalty rules and deductions
│   ├── score.py                 # 12-criterion deterministic score engine
│   ├── confidence.py            # 0-100% evidence completeness score
│   ├── ai_capability.py         # 0-10 AI agent capability score
│   └── value_gem.py             # Value Score and Hidden Gem Score
│
├── database/                    # SQLite Storage & Models
│   ├── schema.sql               # PostgreSQL-compatible SQL schema
│   ├── db.py                    # Connection manager, transactions, WAL mode
│   └── models.py                # Pydantic data models
│
├── embeddings/                  # Similarity & Deduplication
│   └── similarity.py            # Multi-layer duplicate detection
│
├── ai/                          # AI Provider Layer
│   └── provider.py              # OpenAI-compatible API abstraction
│
├── dashboard/                   # Streamlit GUI
│   └── app.py                   # Interactive web dashboard
│
├── api/                         # FastAPI Internal API
│   └── app.py                   # REST endpoints
│
├── tests/                       # Pytest Test Suite
│   ├── conftest.py              # Shared fixtures and mock workflows
│   ├── test_discovery.py
│   ├── test_extraction.py
│   ├── test_analysis.py
│   ├── test_scoring.py
│   └── test_database.py
│
├── data/                        # Local Storage (gitignored)
│   ├── raw/                     # Raw JSON payloads
│   ├── normalized/              # Clean normalized workflow JSON
│   ├── cache/                   # HTTP response disk cache
│   └── n8n_workflows.db         # SQLite database
│
├── config.yaml                  # System configuration
├── .env.example                 # Environment template
├── requirements.txt             # Python dependencies
├── CONTRIBUTING.md              # Contribution guidelines
└── README.md                    # This file
```

---

## 🛠️ Installation & Setup

**Prerequisites:** Python 3.11+

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
The default configuration works out of the box. To enable AI-assisted scoring via a local LLM endpoint:

```env
AI_PROVIDER=openai_compatible
AI_BASE_URL=http://127.0.0.1:20128/v1
ENABLE_AI_SCORING=false
```

---

## 💻 Running the System

### 🏃 Complete Pipeline (20 Workflows)
```bash
python -m agents.supervisor --limit 20
```

### 🖥️ Interactive Dashboard
```bash
streamlit run dashboard/app.py
```

### 🔄 Incremental Update Cycle
```bash
python -m agents.updater
```

### 🧪 Run Tests
```bash
python -m pytest -v
```

### 🌐 FastAPI Backend
```bash
uvicorn api.app:app --reload --port 8000
```

---

## 📊 Database Schema

13 relational tables in a single SQLite database (`data/n8n_workflows.db`):

| Table | Purpose |
|-------|---------|
| `discovery_records` | Discovered URLs, sources, crawl status |
| `workflows` | Main catalog — scores, complexity, cost, security, hashes |
| `workflow_nodes` | Extracted nodes, triggers, AI flags, credentials |
| `workflow_integrations` | Connected apps and services |
| `workflow_categories` | Taxonomy categories |
| `score_evidence` | 12-dimension breakdown with exact evidence |
| `penalties` | Deductions with cited evidence |
| `security_findings` | Static audit findings with severity |
| `duplicates` | Multi-layer duplicate and variant links |
| `rankings` | Cached category leaderboards |
| `workflow_versions` | Historical snapshots for change detection |
| `crawl_runs` | Crawl session execution logs |
| `crawl_errors` | Failed URL error queue |

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance. Original HSL-owned software and documentation are licensed under the [MIT License](LICENSE). Third-party catalog data, workflow content and other materials are excluded from that grant; see [third-party notices](THIRD_PARTY_NOTICES.md).

[Security reporting](SECURITY.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

---

<p align="center">
  <b>Built with ❤️ for the n8n community</b><br>
  <a href="https://github.com/harryin09-labs/n8n-workflow-ranker">⭐ Star on GitHub</a> •
  <a href="https://github.com/harryin09-labs/n8n-workflow-ranker/issues">🐛 Report a Bug</a> •
  <a href="https://github.com/harryin09-labs/n8n-workflow-ranker/discussions">💬 Start a Discussion</a>
</p>