"""Final dashboard acceptance checks without a browser."""
from pathlib import Path
import csv
import io
import json
from streamlit.testing.v1 import AppTest
from demo.seed import seed_demo
from dashboard.explorer import RANKINGS, leaderboard_page, export_rows
from dashboard.audit import safe_catalog_url
from database.db import get_db

APP = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"


def test_all_leaderboards_and_compact_navigation(tmp_path, monkeypatch):
    db = seed_demo(tmp_path / "acceptance.db")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ENABLE_AI_SCORING", "false")
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    at.sidebar.radio[0].set_value("Leaderboards & Rankings").run()
    assert len(RANKINGS) == 27
    for key, label in RANKINGS:
        at.selectbox[0].select(key).run()
        assert not at.exception, key
        total, page, pages, rows = leaderboard_page(key, db_path=str(db))
        assert any(f"{total:,} records" in c.value for c in at.caption)
        if rows:
            assert json.loads(export_rows(rows, "json")) == rows
    at.sidebar.toggle[0].set_value(True).run()
    for section in at.sidebar.radio[0].options:
        at.sidebar.radio[0].set_value(section).run()
        assert not at.exception, section
    assert at.sidebar.toggle[0].value


def test_explorer_and_recommendation_acceptance(tmp_path, monkeypatch):
    db = seed_demo(tmp_path / "interactions.db")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ENABLE_AI_SCORING", "false")
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    at.sidebar.radio[0].set_value("Workflow Explorer").run()
    at.text_input[0].set_value("nonexistent-test-phrase").run()
    assert any("No workflows match" in x.value for x in at.info)
    at.text_input[0].set_value("").run()
    assert not at.exception
    assert any("8 records" in x.value for x in at.caption)
    at.sidebar.radio[0].set_value("Recommendation Engine").run()
    at.text_input[0].set_value("").run()
    next(b for b in at.button if b.label.startswith("Get Evidence")).click().run()
    assert any("Enter an automation goal" in w.value for w in at.warning)
    at.text_input[0].set_value("Best daily-life automations").run()
    next(b for b in at.button if b.label.startswith("Get Evidence")).click().run()
    assert at.session_state["hsl_rec_result"][2]
    next(b for b in at.button if b.label == "Clear results").click().run()
    assert "hsl_rec_result" not in at.session_state
    assert not at.exception


def test_export_and_url_edges():
    rows = [{"Title": s} for s in ["＝1+1", "＋1", "－1", "＠test", "\tvalue", "normal"]]
    result = list(csv.DictReader(io.StringIO(export_rows(rows, "csv").decode("utf-8-sig"))))
    assert all(r["Title"].startswith("'") for r in result[:-1])
    assert result[-1]["Title"] == "normal"
    assert json.loads(export_rows(rows, "json")) == rows
    for url in ["https://n8n.io/workflows/../other", "https://n8n.io/workflows/%2e%2e/other",
                "https://n8n.io/workflows/123?next=https://example.invalid", "https://n8n.io/workflows/123#x"]:
        assert safe_catalog_url(url) is None
    assert safe_catalog_url("https://n8n.io/workflows/123-demo/")
