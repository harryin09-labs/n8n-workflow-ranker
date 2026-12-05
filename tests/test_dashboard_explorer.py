"""Explorer query, pagination and export regressions."""
import csv
import io
import json
from database.db import init_db, get_db
from dashboard.explorer import explorer_page, leaderboard_page, RANKINGS, export_rows
import pytest


def test_explorer_search_sort_and_paging(tmp_path):
    db = str(tmp_path / "explorer.db")
    init_db(db)
    with get_db(db) as conn:
        for wid in range(1, 13):
            conn.execute("""INSERT INTO workflows(workflow_id,title,canonical_url,overall_score,
                         cost_class,security_risk_level,ai_score,status)
                         VALUES (?, ?, 'https://example.invalid/demo', 7,'FREE','LOW',?, 'active')""",
                         (wid, "Literal %_ title" if wid == 1 else "Sample", 0 if wid == 1 else None))
        for name in ("Telegram", "Telegram bot"):
            conn.execute("INSERT INTO workflow_integrations(workflow_id,integration_name,integration_normalized) VALUES (1,?,?)", (name,name.lower()))
        for i in range(1,13):
            conn.execute("INSERT INTO rankings(ranking_list,workflow_id,rank_position,score_value) VALUES ('top_overall',?,?,7)", (i,i))
    total, page, pages, rows = explorer_page(db_path=db, keyword="telegram")
    assert total == 1 and rows[0]["ID"] == 1
    assert explorer_page(db_path=db, integration="Telegram", ai_only=True, risk="LOW", cost="FREE", status="active")[0] == 1
    assert explorer_page(db_path=db, keyword="%_")[0] == 1
    assert explorer_page(db_path=db, keyword="' OR 1=1 --")[0] == 0
    total, page, pages, rows = explorer_page(db_path=db, page=99, size=10)
    assert (total,page,pages) == (12,2,2)
    assert [r["ID"] for r in rows] == [11,12]
    assert explorer_page(db_path=db, sort="Title A–Z")[3][0]["ID"] == 1
    assert len(RANKINGS) == len(dict(RANKINGS)) == 27
    assert leaderboard_page("top_overall", page=2, size=10, db_path=db)[3][0]["Rank"] == 11
    assert leaderboard_page("top_rag", db_path=db)[0] == 0
    with pytest.raises(ValueError):
        explorer_page(db_path=db, sort="DROP TABLE workflows")


def test_page_exports():
    rows = [{"Title": "=1+1", "Other": " @SUM(1)", "Score": 7.5, "ID": 1}]
    decoded = list(csv.DictReader(io.StringIO(export_rows(rows, "csv").decode("utf-8-sig"))))
    assert decoded[0]["Title"] == "'=1+1"
    assert decoded[0]["Other"] == "' @SUM(1)"
    assert decoded[0]["Score"] == "7.5"
    assert json.loads(export_rows(rows, "json")) == rows
