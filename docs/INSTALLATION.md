# Installation and operation

Use the [offline quick demo](../README.md#quick-demo) first. Python 3.11 and 3.12 are tested; use an isolated virtual environment and install [requirements](../requirements.txt). Installation requires network access. The offline demo does not require an API key.

Run the following from the repository root with your virtual environment's Python on PATH. Keep DATABASE_PATH pointed at the intended database. Stop the demo server and use a separate database before running live discovery. The quick demo uses explicit interpreter paths rather than activating the environment; to use the shorter commands below, activate it first (or substitute the explicit interpreter path). On Windows PowerShell: `.\.venv\Scripts\Activate.ps1` if permitted by local policy; on Linux/macOS: `source .venv/bin/activate`. No policy changes are required if you use the explicit interpreter.

## Live operation

Only access the live catalog if authorized under applicable terms. Review [third-party notices](../THIRD_PARTY_NOTICES.md) before caching or redistributing data.

Windows PowerShell: `$env:DATABASE_PATH = "data/n8n_workflows.db"`. Linux/macOS: `export DATABASE_PATH=data/n8n_workflows.db`. Select an appropriate separate database path; do not reuse the synthetic demo database.

```bash
python -m agents.supervisor --limit 20
python -m agents.updater --limit 20
```

The updater runs an incremental cycle on demand, not a continuously running service by default.

## Configuration

See [.env.example](../.env.example) and [config.yaml](../config.yaml). Copy the example to a local .env if needed; do not commit secrets. Set DATABASE_PATH explicitly. The default is data/n8n_workflows.db. ENABLE_AI_SCORING defaults to false. An optional OpenAI-compatible provider abstraction accepts AI_BASE_URL, AI_MODEL and AI_API_KEY; enabling it does not establish that every pipeline step calls a model. Verify provider costs and data handling first.

## Dashboard and API

```bash
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

Run in separate terminals with the same intended DATABASE_PATH and an initialized database. For an empty live database, `python -m agents.supervisor --init-db` initializes the schema without starting discovery. Open http://127.0.0.1:8501 and http://127.0.0.1:8000/docs. The API is internal; do not expose it publicly without suitable authentication and network controls.

## Troubleshooting

- Existing demo database: choose a new filename for both seeding and DATABASE_PATH; do not overwrite real data.
- Import error: run from repository root with the environment that installed requirements.
- Empty dashboard: confirm DATABASE_PATH and successful seed output.
- Port conflict: stop the other process or choose an unused port.
- Network failure during live discovery: check permission, connectivity and source limits; do not bypass restrictions.

Run regression tests with `python -m pytest -v`. Windows and Linux setup commands are documented; fresh installation on Windows/macOS has not been independently exercised in this phase.
