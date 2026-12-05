# Architecture

The [README diagram](../README.md#how-it-works) illustrates the live pipeline. [Supervisor](../agents/supervisor.py) runs discovery, crawler, extraction, analyst, security, scorer, deduplication and ranking. [Offline seed](../demo/seed.py) uses original fixtures and an isolated database instead of live discovery.

| Module | Responsibility |
| --- | --- |
| agents | Orchestration, update cycles and recommendations |
| crawler | HTTP, retry, cache, rate limiting and discovery sources |
| extraction | Metadata, graph normalization and fingerprints |
| analysis | Complexity, cost, usefulness, daily-life and security indicators |
| scoring | Deterministic scoring, confidence, AI capability and value/gem metrics |
| embeddings | Similarity and duplicate detection |
| database | SQLite schema, connections and models |
| ai | Optional OpenAI-compatible provider abstraction |
| dashboard | Streamlit application |
| api | Internal FastAPI endpoints |
| demo | Original fictional fixtures and isolated seed |
| tests | Regression, offline UI and branding validation |

Raw, normalized, cache and exported data are local storage. Avoid publishing confidential or unlicensed records. The system analyzes workflows, not their execution. See [database](DATABASE.md) and [scoring](SCORING.md).
