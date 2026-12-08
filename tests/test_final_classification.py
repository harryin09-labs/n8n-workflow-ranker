"""Production entry-point coverage for the validated classification changes."""
import csv
import io
import json
from pathlib import Path
import tomllib

import pytest
from streamlit.testing.v1 import AppTest

from analysis.problem_solver import ProblemSolver
from dashboard.explorer import export_rows, explorer_page
from database.db import get_db
from demo.seed import seed_demo
from extraction.integration_taxonomy import taxonomy, workflow_services


ROOT = Path(__file__).resolve().parents[1]
COMPLETENESS_HELP = (
    "This metric measures the availability of workflow metadata. "
    "It does not represent a verified probability of correctness or successful workflow execution."
)


@pytest.mark.parametrize(("workflow_id", "title", "expected"), [
    (16016, "Detect dead Shopify inventory and send Gmail + Slack CSV alerts",
     "Monitor or process inventory information."),
    (16013, "Score Shopify customer churn risk and sync results to Klaviyo, Slack, and Gmail",
     "Process customer, churn, or CRM information."),
    (7079, "CYBERPULSE AI GRC: automate compliance audit documentation",
     "Support compliance or security operations."),
    (11, "Automated voice appointment reminders with Google Calendar",
     "Manage calendar information or calendar reminders."),
    (12, "Book client appointments and send calendar reminders", "Manage appointment booking."),
    (13, "Background job without calendar metadata", "Business purpose needs review."),
])
def test_description_generator(workflow_id, title, expected, monkeypatch):
    monkeypatch.delenv("HSL_LEGACY_PROBLEM_DESCRIPTIONS", raising=False)
    workflow = {"workflow_id": workflow_id, "title": title, "description": "Run on a schedule."}
    assert ProblemSolver.generate(workflow) == expected
    assert ProblemSolver.generate({**workflow, "workflow_id": 999999}) == expected


def test_legacy_description_rollback(monkeypatch):
    monkeypatch.setenv("HSL_LEGACY_PROBLEM_DESCRIPTIONS", "1")
    description = ProblemSolver.generate({
        "title": "Check Shopify inventory and notify Gmail",
        "description": "Run on a schedule.",
    })
    assert description.startswith("Automatically schedules appointments")


def test_taxonomy_preserves_names_roles_and_unknowns():
    gmail_trigger = taxonomy("n8n-nodes-base.gmailTrigger")
    assert (gmail_trigger["service"], gmail_trigger["axis_b"]) == ("Gmail", "trigger")
    assert taxonomy("n8n-nodes-base.stickyNote")["axis_b"] == "documentation"
    assert taxonomy("n8n-nodes-base.httpRequest")["axis_a"] == "generic connectivity"
    assert taxonomy("@n8n/n8n-nodes-langchain.agent")["service"] is None
    assert taxonomy("unknown.namespace.gmail")["axis_d"] == "unknown"
    assert workflow_services([
        "n8n-nodes-base.gmail",
        "n8n-nodes-base.gmailTrigger",
        "n8n-nodes-base.gmailTool",
        "n8n-nodes-base.stickyNote",
    ]) == {"Gmail"}


def _scoring_snapshot(db):
    queries = (
        """SELECT workflow_id, complexity, complexity_score, cost_class, overall_score,
                  base_score, rating_label, confidence_score, ai_score, security_score,
                  value_score, hidden_gem_score, daily_life_practicality_score
           FROM workflows ORDER BY workflow_id""",
        """SELECT workflow_id, integration_name, integration_normalized, is_paid
           FROM workflow_integrations ORDER BY workflow_id, integration_normalized""",
        """SELECT workflow_id, criterion, raw_score, weight, weighted_score, confidence, evidence_type
           FROM score_evidence ORDER BY workflow_id, criterion""",
        """SELECT ranking_list, workflow_id, rank_position, score_value
           FROM rankings ORDER BY ranking_list, rank_position""",
    )
    with get_db(str(db)) as connection:
        return [list(map(tuple, connection.execute(query))) for query in queries]


def test_legacy_inputs_scores_and_rankings_with_corrected_descriptions(tmp_path, monkeypatch):
    monkeypatch.setenv("HSL_LEGACY_PROBLEM_DESCRIPTIONS", "1")
    legacy = seed_demo(tmp_path / "legacy.db")
    monkeypatch.delenv("HSL_LEGACY_PROBLEM_DESCRIPTIONS")
    corrected = seed_demo(tmp_path / "corrected.db")

    old, new = _scoring_snapshot(legacy), _scoring_snapshot(corrected)
    assert all(old)
    assert new == old
    with get_db(str(legacy)) as left, get_db(str(corrected)) as right:
        descriptions = "SELECT problem_it_solves FROM workflows ORDER BY workflow_id"
        assert list(map(tuple, left.execute(descriptions))) != list(map(tuple, right.execute(descriptions)))


def test_workflow_completeness_taxonomy_and_exports(tmp_path, monkeypatch):
    db = seed_demo(tmp_path / "final-dashboard.db")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ENABLE_AI_SCORING", "false")

    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=60).run()
    app.sidebar.radio[0].set_value("Workflow Detail Audit").run()
    assert not app.exception
    metric = next(m for m in app.metric if m.label == "Metadata Completeness")
    assert metric.proto.help == COMPLETENESS_HELP
    assert metric.value.endswith("%")
    assert any(e.label == "Integration taxonomy" for e in app.expander)
    assert any("Identified external services" in t.value for t in app.text)
    assert any("Appearance: open the top-right menu and choose System, Light or Dark." in c.value
               for c in app.sidebar.caption)

    rows = explorer_page(db_path=str(db))[-1]
    assert rows and "Confidence" in rows[0]
    assert "Metadata Completeness" not in rows[0]
    assert json.loads(export_rows(rows, "json")) == rows
    csv_rows = list(csv.DictReader(io.StringIO(export_rows(rows, "csv").decode("utf-8-sig"))))
    assert csv_rows[0]["Confidence"] == str(rows[0]["Confidence"])

    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert config["theme"]["light"]["backgroundColor"] != config["theme"]["dark"]["backgroundColor"]
