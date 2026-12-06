"""Regression coverage for catalog metrics, chart specifications and empty UI."""
from pathlib import Path

from database.db import init_db, get_db
from dashboard.analytics import catalog_snapshot, category_chart, score_chart
from streamlit.testing.v1 import AppTest


def test_catalog_snapshot_boundaries(tmp_path):
    db = str(tmp_path / "catalog.db")
    init_db(db)
    with get_db(db) as conn:
        for wid in (1, 2, 3):
            conn.execute("INSERT INTO discovery_records(workflow_id,canonical_url) VALUES (?,?)",
                         (wid, "https://example.invalid/demo"))
        for wid, score, ai, status in [(1, 0, None, "active"), (2, 10, 0, "removed"), (4, 7.5, 5, "active")]:
            conn.execute("""
                INSERT INTO workflows(workflow_id,title,canonical_url,overall_score,ai_score,status,
                                      hidden_gem_score,daily_life_practicality_label,cost_class)
                VALUES (?, 'Synthetic', 'https://example.invalid/demo', ?, ?, ?, 7, NULL, 'FREE')
            """, (wid, score, ai, status))
    summary, distributions, scores = catalog_snapshot(db)
    assert summary["discovered"] == 3
    assert summary["analyzed"] == 3
    assert summary["matched"] == 2
    assert summary["coverage"] == 2 / 3
    assert summary["ai_scored"] == 2
    assert summary["active"] == 2
    assert summary["free"] == summary["gems"] == 3
    assert summary["avg_score"] == 17.5 / 3
    assert summary["valid_scores"] == 3
    assert list(scores["count"]) == [1, 0, 0, 0, 0, 0, 0, 1, 0, 1]
    assert all(int(frame["count"].sum()) == 3 for frame in distributions.values())
    assert distributions["Daily-life practicality"].iloc[0]["category"] == "Unknown"
    for label, frame in distributions.items():
        spec = category_chart(frame, label).to_dict()
        assert "tooltip" in spec["encoding"]
        assert spec["mark"]["orient"] == "horizontal"
        assert spec["encoding"]["x2"]["datum"] == 0
    spec = score_chart(scores).to_dict()
    assert spec["encoding"]["x"]["scale"]["domain"] == [0, 10]
    assert spec["encoding"]["x2"]["field"] == "upper"
    assert spec["mark"]["orient"] == "vertical"
    assert spec["encoding"]["y2"]["datum"] == 0


def test_empty_catalog_overview(tmp_path, monkeypatch):
    db = str(tmp_path / "empty.db")
    init_db(db)
    monkeypatch.setenv("DATABASE_PATH", db)
    summary, distributions, scores = catalog_snapshot(db)
    assert summary["coverage"] is None
    assert summary["avg_score"] is None
    assert summary["last_checked"] is None
    assert all(frame.empty for frame in distributions.values())
    assert scores["count"].sum() == 0
    app = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
    at = AppTest.from_file(str(app), default_timeout=30).run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Discovered"] == "0"
    assert metrics["Avg Overall Score"] == "—"
    assert metrics["Discovery coverage"] == "—"
    assert any("catalog is empty" in item.value for item in at.info)
    with get_db(db) as conn:
        conn.execute("INSERT INTO discovery_records(workflow_id,canonical_url) VALUES (1,'https://example.invalid/demo')")
    at.run()
    assert not at.exception
    assert any("no analyzed workflows" in item.value for item in at.info)
    assert {m.label: m.value for m in at.metric}["Discovery coverage"] == "0.0%"
