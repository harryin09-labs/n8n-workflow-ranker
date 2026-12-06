"""Read-only catalog analytics. Counts include all stored workflow statuses."""
from database.db import get_db
import pandas as pd
import altair as alt

DIMENSIONS = {
    "Daily-life practicality": "daily_life_practicality_label",
    "Complexity": "complexity",
    "Estimated cost": "cost_class",
    "Rating": "rating_label",
    "Static security risk": "security_risk_level",
}


def catalog_snapshot(db_path=None):
    # One read transaction: summary and charts describe the same snapshot.
    with get_db(db_path) as conn:
        conn.execute("BEGIN")
        summary = dict(conn.execute("""
            SELECT COUNT(*) AS analyzed,
                   AVG(overall_score) AS avg_score,
                   AVG(daily_life_practicality_score) AS avg_daily,
                   COUNT(ai_score) AS ai_scored,
                   COUNT(CASE WHEN cost_class = 'FREE' THEN 1 END) AS free,
                   COUNT(CASE WHEN hidden_gem_score >= 7 THEN 1 END) AS gems,
                   MAX(last_checked) AS last_checked,
                   COUNT(CASE WHEN status = 'active' THEN 1 END) AS active
            FROM workflows
        """).fetchone())
        coverage = dict(conn.execute("""
            SELECT COUNT(*) AS discovered,
                   COUNT(w.workflow_id) AS matched
            FROM discovery_records d
            LEFT JOIN workflows w ON d.workflow_id = w.workflow_id
        """).fetchone())
        summary.update(coverage)
        summary["coverage"] = (coverage["matched"] / coverage["discovered"]
                               if coverage["discovered"] else None)
        distributions = {}
        for label, column in DIMENSIONS.items():
            # column names are from the fixed allowlist above, never user input.
            rows = conn.execute(f"""
                SELECT COALESCE(NULLIF(TRIM({column}), ''), 'Unknown') AS category,
                       COUNT(*) AS count FROM workflows
                GROUP BY 1 ORDER BY count DESC, category
            """).fetchall()
            distributions[label] = pd.DataFrame([dict(row) for row in rows],
                                                columns=["category", "count"])
        bins = conn.execute("""
            SELECT CASE WHEN overall_score = 10 THEN 9
                        ELSE CAST(overall_score AS INTEGER) END AS bucket,
                   COUNT(*) AS count
            FROM workflows WHERE overall_score BETWEEN 0 AND 10
            GROUP BY 1
        """).fetchall()
        counts = {row["bucket"]: row["count"] for row in bins}
        scores = pd.DataFrame([
            {"lower": i, "upper": i + 1, "count": counts.get(i, 0),
             "range": f"{i}–{i+1}" + (" inclusive" if i == 9 else "")}
            for i in range(10)
        ])
        summary["valid_scores"] = int(scores["count"].sum())
    return summary, distributions, scores


def category_chart(frame, label):
    return (alt.Chart(frame).mark_bar(orient="horizontal", cornerRadiusEnd=4, size=19).encode(
        y=alt.Y("category:N", title=None, sort="-x", axis=alt.Axis(labelLimit=180)),
        x2=alt.X2(datum=0),
        x=alt.X("count:Q", title="Workflows", axis=alt.Axis(tickMinStep=1), scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("category:N", title=label),
                 alt.Tooltip("count:Q", title="Workflows", format=",d")],
    ).properties(height=max(180, 31 * len(frame))))


def score_chart(frame):
    return (alt.Chart(frame).mark_bar(orient="vertical", cornerRadiusEnd=3).encode(
        x=alt.X("lower:Q", title="Overall score / 10",
                scale=alt.Scale(domain=[0, 10]), axis=alt.Axis(tickMinStep=1)),
        x2="upper:Q",
        y2=alt.Y2(datum=0),
        y=alt.Y("count:Q", title="Workflows", axis=alt.Axis(tickMinStep=1), scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("range:N", title="Score band"),
                 alt.Tooltip("count:Q", title="Workflows", format=",d")],
    ).properties(height=260))
