"""Bounded dashboard queries and consistent audit reads."""
from database.db import get_db
from dashboard.explorer import like_pattern, page_bounds


def audit_choices(query="", db_path=None):
    pattern = like_pattern(query)
    where = "WHERE title LIKE ? ESCAPE '\\' OR CAST(workflow_id AS TEXT) LIKE ? ESCAPE '\\'"
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        total = conn.execute("SELECT COUNT(*) FROM workflows " + where, (pattern, pattern)).fetchone()[0]
        rows = conn.execute("SELECT workflow_id,title,overall_score FROM workflows " + where +
                            " ORDER BY overall_score DESC, workflow_id LIMIT 100", (pattern, pattern))
        return total, [dict(row) for row in rows]


def audit_snapshot(workflow_id, db_path=None):
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        row = conn.execute("SELECT * FROM workflows WHERE workflow_id=?", (workflow_id,)).fetchone()
        if row is None:
            return None
        parts = []
        for table, order in (("workflow_nodes", "id"), ("workflow_integrations", "id"),
                             ("score_evidence", "weight DESC,id"), ("penalties", "id"), ("security_findings", "id")):
            parts.append([dict(item) for item in conn.execute(
                f"SELECT * FROM {table} WHERE workflow_id=? ORDER BY {order}", (workflow_id,))])
        return (dict(row), *parts)


def duplicate_page(page=1, size=25, db_path=None):
    source = """ FROM duplicates d JOIN workflows w1 ON d.workflow_id=w1.workflow_id
                 JOIN workflows w2 ON d.duplicate_of_id=w2.workflow_id"""
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        total = conn.execute("SELECT COUNT(*)" + source).fetchone()[0]
        page, pages = page_bounds(total, page, size)
        rows = conn.execute("""SELECT d.duplicate_type AS Type, d.similarity_score AS Similarity,
                    w1.workflow_id AS "ID A", w1.title AS "Template A", w1.overall_score AS "Score A",
                    w2.workflow_id AS "ID B", w2.title AS "Template B", w2.overall_score AS "Score B",
                    d.similarity_reason AS Reason""" + source +
                    " ORDER BY d.similarity_score DESC,d.id LIMIT ? OFFSET ?", (size,(page-1)*size))
        return total,page,pages,[dict(row) for row in rows]
