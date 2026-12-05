"""Audit and recommendation interaction checks."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
from demo.seed import seed_demo
from dashboard.audit import safe_catalog_url, evidence_chart, cautious_claim


def test_audit_helpers():
    assert safe_catalog_url("https://n8n.io/workflows/123-demo/")
    for url in ["javascript:alert(1)", "http://n8n.io/workflows/1", "https://n8n.io.evil.test/workflows/1",
                "https://n8n.io@evil.test/workflows/1", "https://example.invalid/demo", "https://n8n.io/other"]:
        assert safe_catalog_url(url) is None
    spec = evidence_chart([dict(criterion="security", raw_score=7, weight=.05,
                               weighted_score=.35, confidence=90)]).to_dict()
    assert spec["encoding"]["x"]["scale"]["domain"] == [0, 10]
    assert "tested" not in cautious_claim("Standard tested n8n template")


def test_recommendation_interaction(tmp_path, monkeypatch):
    db = seed_demo(tmp_path / "recommendation.db")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ENABLE_AI_SCORING", "false")
    app = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
    at = AppTest.from_file(str(app), default_timeout=30).run()
    at.sidebar.radio[0].set_value("Workflow Detail Audit").run()
    assert not at.exception
    assert any(m.label == "Base score" for m in at.metric)
    at.sidebar.radio[0].set_value("Recommendation Engine").run()
    assert not at.exception
    at.selectbox[0].select("Best beginner workflow").run()
    next(b for b in at.button if b.label == "Use example").click().run()
    assert at.text_input[0].value == "Best beginner workflow"
    next(b for b in at.button if b.label.startswith("Get Evidence")).click().run()
    assert not at.exception
    assert at.session_state["hsl_rec_result"][0] == "Best beginner workflow"
    at.text_input[0].set_value("Another goal").run()
    assert not at.exception
    assert at.session_state["hsl_rec_result"][0] == "Best beginner workflow"
    assert any("Inputs changed" in i.value for i in at.info)
