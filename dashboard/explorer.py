"""Read-only explorer and cached leaderboard queries."""
import csv
import io
import json
from database.db import get_db

RANKINGS = [
    ("top_overall", "🏆 Top Overall Workflows"),
    ("top_daily_life", "🌟 Most Practical for Daily Life"),
    ("most_practical", "⚡ Most Practical Overall"),
    ("best_quick_wins", "🌱 Best Quick Wins (Beginner + High Value)"),
    ("hidden_gems", "💎 Hidden Gems (High Quality, Low Views)"),
    ("best_roi_value", "📈 Best Estimated Value Score"),
    ("top_ai_agents", "🤖 Top AI Agents"),
    ("top_rag", "📚 Top RAG & Vector Knowledge"),
    ("top_completely_free", "💚 Estimated Free Workflows"),
    ("top_mostly_free", "🌿 Top Mostly Free"),
    ("top_self_hosted", "🏠 Top Self-Hostable"),
    ("top_privacy_friendly", "🛡️ Top Privacy-Friendly"),
    ("top_business_automation", "💼 Top Business Automation"),
    ("top_sales", "🤝 Top Sales & CRM"),
    ("top_marketing", "📢 Top Marketing & Social"),
    ("top_customer_support", "🎧 Top Customer Support"),
    ("top_document_automation", "📄 Top Document Automation"),
    ("top_appointment_booking", "📅 Top Appointment Booking"),
    ("top_developer_workflows", "💻 Top Developer Workflows"),
    ("top_gmail", "✉️ Top Gmail Workflows"),
    ("top_google_sheets", "📊 Top Google Sheets Workflows"),
    ("top_google_drive", "📁 Top Google Drive Workflows"),
    ("top_telegram", "💬 Top Telegram Workflows"),
    ("top_slack", "🗣️ Top Slack Workflows"),
    ("top_postgres", "🐘 Top PostgreSQL Workflows"),
    ("best_security", "🔒 Top Security Rated"),
    ("best_documentation", "📖 Best Documentation"),
]

SORTS = {
    "Overall score": "w.overall_score DESC",
    "Daily-life score": "w.daily_life_practicality_score DESC",
    "Security score": "w.security_score DESC",
    "Value score": "w.value_score DESC",
    "Most viewed": "w.views DESC",
    "Title A–Z": "w.title COLLATE NOCASE ASC",
}
FIELDS = """w.workflow_id AS ID, w.title AS Title,
w.problem_it_solves AS "Problem It Solves", w.overall_score AS "Overall Score",
w.daily_life_practicality_score AS "Daily-Life Score",
w.daily_life_use_frequency AS Frequency, w.rating_label AS Rating,
w.complexity AS Complexity, w.cost_class AS Cost, w.security_score AS Security,
w.value_score AS Value, w.views AS Views, w.security_risk_level AS "Risk",
w.status AS Status, w.confidence_score AS Confidence"""


def like_pattern(value):
    return "%" + value.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def page_bounds(total, page, size):
    if size not in (10, 20, 25, 50, 100):
        raise ValueError("Unsupported page size")
    pages = max(1, (total + size - 1) // size)
    return min(max(1, int(page)), pages), pages


def explorer_page(*, keyword="", integration="", complexity="ALL", cost="ALL",
                  risk="ALL", status="ALL", ai_only=False, min_score=0,
                  min_daily=0, sort="Overall score", page=1, size=25, db_path=None):
    if sort not in SORTS:
        raise ValueError("Unsupported sort")
    clauses = ["w.overall_score >= ?", "w.daily_life_practicality_score >= ?"]
    params = [min_score, min_daily]
    for column, value in (("complexity", complexity), ("cost_class", cost),
                          ("security_risk_level", risk), ("status", status)):
        if value != "ALL":
            clauses.append(f"w.{column} = ?")
            params.append(value)
    if ai_only:
        clauses.append("w.ai_score IS NOT NULL")
    integration_clause = """EXISTS (SELECT 1 FROM workflow_integrations i
        WHERE i.workflow_id = w.workflow_id AND
        (i.integration_name LIKE ? ESCAPE '\\' OR i.integration_normalized LIKE ? ESCAPE '\\'))"""
    if keyword.strip():
        clauses.append("""(w.title LIKE ? ESCAPE '\\' OR w.description LIKE ? ESCAPE '\\'
            OR w.problem_it_solves LIKE ? ESCAPE '\\' OR """ + integration_clause + ")")
        params.extend([like_pattern(keyword)] * 5)
    if integration.strip():
        clauses.append(integration_clause)
        params.extend([like_pattern(integration)] * 2)
    where = " AND ".join(clauses)
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        total = conn.execute("SELECT COUNT(*) FROM workflows w WHERE " + where, params).fetchone()[0]
        page, pages = page_bounds(total, page, size)
        rows = conn.execute(f"SELECT {FIELDS} FROM workflows w WHERE {where} "
                            f"ORDER BY {SORTS[sort]}, w.workflow_id ASC LIMIT ? OFFSET ?",
                            [*params, size, (page - 1) * size]).fetchall()
    return total, page, pages, [dict(row) for row in rows]


def leaderboard_page(name, page=1, size=20, db_path=None):
    if name not in dict(RANKINGS):
        raise ValueError("Unknown leaderboard")
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        source = " FROM rankings r JOIN workflows w ON r.workflow_id=w.workflow_id WHERE r.ranking_list=?"
        total = conn.execute("SELECT COUNT(*)" + source, (name,)).fetchone()[0]
        page, pages = page_bounds(total, page, size)
        rows = conn.execute('SELECT r.rank_position AS Rank, r.score_value AS "Ranking Score", '
                            + FIELDS + source + " ORDER BY r.rank_position LIMIT ? OFFSET ?",
                            (name, size, (page - 1) * size)).fetchall()
    return total, page, pages, [dict(row) for row in rows]


def export_rows(rows, fmt):
    """Only visible-page fields; CSV formula neutralization for untrusted strings."""
    if fmt == "json":
        return json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
    if fmt != "csv":
        raise ValueError("Unknown export format")
    if not rows:
        return b""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        writer.writerow({k: "'" + v if isinstance(v, str) and
                         (v.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")) or
                          v.startswith(("\t", "\r", "\n"))) else v
                         for k, v in row.items()})
    return stream.getvalue().encode("utf-8-sig")
