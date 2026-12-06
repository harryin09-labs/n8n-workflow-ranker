"""Bounded queries and recommendation database round-trip checks."""
from contextlib import contextmanager
from database.db import get_db, init_db
from dashboard.bounded import audit_choices, audit_snapshot, duplicate_page
from agents import recommendation
from demo.seed import seed_demo


def test_bounded_dashboard_queries(tmp_path):
    db = str(tmp_path / "large.db")
    init_db(db)
    with get_db(db) as conn:
        conn.executemany("INSERT INTO workflows(workflow_id,title,canonical_url) VALUES (?,?,'https://example.invalid/demo')",
                         [(i, f"Workflow {i}") for i in range(1, 126)])
        conn.executemany("INSERT INTO duplicates(workflow_id,duplicate_of_id,duplicate_type,similarity_score) VALUES (?,1,'VARIANT',.8)",
                         [(i,) for i in range(2,126)])
    total, rows = audit_choices(db_path=db)
    assert total == 125 and len(rows) == 100
    assert audit_choices("Workflow 125", db)[1][0]["workflow_id"] == 125
    assert audit_snapshot(125, db)[0]["workflow_id"] == 125
    assert audit_snapshot(999, db) is None
    total,page,pages,rows = duplicate_page(99,25,db)
    assert (total,page,pages,len(rows)) == (124,5,5,24)


def test_recommendation_constant_query_count(tmp_path, monkeypatch, caplog):
    db = seed_demo(tmp_path / "rec.db")
    calls = []
    @contextmanager
    def traced_db():
        with get_db(str(db)) as conn:
            conn.set_trace_callback(calls.append)
            yield conn
    monkeypatch.setattr(recommendation, "get_db", traced_db)
    with caplog.at_level("INFO"):
        results = recommendation.RecommendationEngine().recommend("private-test-marker", limit=5)
    assert results
    assert len([q for q in calls if q.lstrip().upper().startswith("SELECT")]) == 2
    assert "private-test-marker" not in caplog.text
