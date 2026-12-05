"""
Streamlit Dashboard for n8n Workflow Intelligence & Ranking System.
"""

import sys
import os
from pathlib import Path

# Ensure project root is in sys.path when running via streamlit run dashboard/app.py
ROOT_DIR = str(Path(__file__).parent.parent.resolve())
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import pandas as pd
import json
from database.db import fetch_all, fetch_one, init_db
from dashboard.analytics import catalog_snapshot, category_chart, score_chart
from dashboard.explorer import RANKINGS, SORTS, explorer_page, leaderboard_page, export_rows
from agents.recommendation import RecommendationEngine
from agents.ranking import RankingAgent

from dashboard.audit import safe_catalog_url, evidence_chart, cautious_claim


def source_link(url):
    validated = safe_catalog_url(url)
    if validated:
        st.link_button("Open source workflow", validated)
    else:
        st.caption("Source link unavailable or synthetic.")

def plain(value):
    st.text(str(value if value is not None else ""))


st.set_page_config(
    page_title="n8n Workflow Intelligence & Ranking System",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database if needed
init_db()

rec_engine = RecommendationEngine()
ranking_agent = RankingAgent()

# HSL workspace shell
st.sidebar.title("HSL")
st.sidebar.caption("Harpreet Singh Lab · Workflow intelligence")
SECTIONS = ["Overview & Metrics","Daily-Life Automations","Leaderboards & Rankings","Hidden Gems","Workflow Explorer","Workflow Detail Audit","Recommendation Engine","Duplicate Intelligence"]
section = st.sidebar.radio("Workspace", SECTIONS, key="hsl_section")
st.sidebar.caption("Appearance: use Streamlit's native theme settings.")
st.sidebar.caption("Scores are static indicators, not execution guarantees.")
st.title("n8n Workflow Ranker")
st.caption("HSL · Discover, analyze, score and rank")

# TAB 1: OVERVIEW & ANALYTICS
if section == "Overview & Metrics":
    st.subheader("System Health & Catalog Metrics")
    st.caption("All stored workflow statuses · Static analysis, not execution results")
    summary, distributions, scores = catalog_snapshot()

    def score_text(value):
        return "—" if value is None else f"{value:.2f} / 10"

    def metric_card(column, label, value, help_text):
        with column:
            with st.container(border=True):
                st.metric(label, value, help=help_text)

    cols = st.columns(3)
    metric_card(cols[0], "Discovered", f"{summary['discovered']:,}",
                "Unique records in discovery_records.")
    metric_card(cols[1], "Analyzed", f"{summary['analyzed']:,}",
                "Stored workflow records, including non-active statuses.")
    metric_card(cols[2], "Avg Overall Score", score_text(summary["avg_score"]),
                "Mean stored overall score; no score when the catalog is empty.")
    cols = st.columns(3)
    metric_card(cols[0], "Avg Daily-Life Score", score_text(summary["avg_daily"]),
                "Mean stored daily-life practicality score.")
    metric_card(cols[1], "AI-scored workflows", f"{summary['ai_scored']:,}",
                "Records with a non-null AI score; not a count of model requests.")
    metric_card(cols[2], "Estimated free", f"{summary['free']:,}",
                "Cost class FREE; hosting and external costs may still apply.")
    cols = st.columns(3)
    metric_card(cols[0], "Hidden Gems", f"{summary['gems']:,}",
                "Hidden-gem score at least 7 out of 10.")
    metric_card(cols[1], "Active records", f"{summary['active']:,}",
                "Stored workflow status is active.")
    coverage = summary["coverage"]
    metric_card(cols[2], "Discovery coverage",
                "—" if coverage is None else f"{coverage:.1%}",
                "Discovered workflow IDs with a matching stored workflow record.")

    if coverage is not None:
        st.progress(coverage, text=f"{summary['matched']:,} of {summary['discovered']:,} discovered records analyzed")
    st.caption("Last recorded workflow check: " + (summary["last_checked"] or "Not available"))
    st.divider()

    if not summary["analyzed"]:
        if summary["discovered"]:
            st.info("Discovery records exist, but no analyzed workflows are available. Run the authorized analysis pipeline.")
        else:
            st.info("Your catalog is empty. Start with the offline synthetic demo or an authorized discovery run. See README Quick demo for setup.")
    else:
        st.subheader("Overall score distribution")
        if summary["valid_scores"]:
            st.altair_chart(score_chart(scores), use_container_width=True, theme="streamlit")
            st.caption("One-point bands: lower bound included, upper bound excluded except 10. Hover for counts; use chart zoom/pan. Double-click to reset.")
        else:
            st.info("No valid overall scores in the 0–10 range.")
        if summary["valid_scores"] != summary["analyzed"]:
            st.warning("Some stored scores are outside the valid 0–10 range and are excluded from the histogram.")
        st.subheader("Catalog breakdown")
        items = list(distributions.items())
        for index in range(0, len(items), 2):
            columns = st.columns(2)
            for column, (label, frame) in zip(columns, items[index:index + 2]):
                with column:
                    with st.container(border=True):
                        st.markdown("**" + label + "**")
                        st.altair_chart(category_chart(frame, label),
                                        use_container_width=True, theme="streamlit")
        st.caption("Cost, security and practicality categories are heuristic indicators. Unknown labels are retained rather than dropped.")

# TAB 2: DAILY-LIFE AUTOMATIONS
if section == "Daily-Life Automations":
    st.subheader("🌟 Top Daily-Life Automations & Practical Workflows")
    st.write("Ranked primarily by **Practical Use in Daily Life Score** (15% weight) — measuring genuine everyday usefulness, frequency, and time saved in normal personal or professional routines.")
    
    daily_life_count = fetch_one(
        "SELECT COUNT(*) as total FROM workflows WHERE status = 'active'"
    )["total"]
    dl_page_size = st.slider("Results per page", 10, 50, 25, key="dl_page_size")
    dl_total_pages = max(1, (daily_life_count + dl_page_size - 1) // dl_page_size)
    dl_page = st.number_input("Page", 1, dl_total_pages, 1, key="dl_page")
    dl_offset = (dl_page - 1) * dl_page_size
    
    daily_life_workflows = fetch_all(
        """
        SELECT workflow_id, title, problem_it_solves, canonical_url, creator_name,
               daily_life_practicality_score, daily_life_practicality_label, daily_life_use_frequency,
               overall_score, rating_label, complexity, cost_class, confidence_score, views
        FROM workflows
        WHERE status = 'active'
        ORDER BY daily_life_practicality_score DESC, overall_score DESC, workflow_id ASC
        LIMIT ? OFFSET ?
        """,
        (dl_page_size, dl_offset)
    )
    
    if daily_life_workflows:
        for idx, wf in enumerate(daily_life_workflows, dl_offset + 1):
            with st.container(border=True):
                plain(f"#{idx} {wf['title']}")
                st.metric("Daily practicality", f"{wf['daily_life_practicality_score']:.1f} / 10")
                plain(wf['daily_life_practicality_label'])
                plain(wf['problem_it_solves'] or 'Automates recurring task.')
                plain(f"Overall: {wf['overall_score']:.2f}/10 ({wf['rating_label']}) | Frequency: {wf['daily_life_use_frequency']}")
                plain(f"Complexity: {wf['complexity']} | Cost: {wf['cost_class']} | Confidence: {wf['confidence_score']:.0f}%")
                source_link(wf['canonical_url'])
    else:
        st.info("No daily life workflows indexed yet.")

# TAB 3: HIDDEN GEMS — specially curated high-quality low-visibility workflows
if section == "Hidden Gems":
    st.subheader("💎 Hidden Gems — Underappreciated, High-Quality Workflows")
    st.write("These workflows score well across all quality dimensions but have **low visibility** — perfect for discovering valuable automations the community hasn't widely adopted yet.")
    
    gem_count = fetch_one("SELECT COUNT(*) as cnt FROM workflows WHERE hidden_gem_score >= 7.0 AND status = 'active'")["cnt"]
    st.info(f"**{gem_count} Hidden Gems** identified across the catalog, picked by a combined score of quality vs. view count.")
    
    gem_pages = max(1, (gem_count + 24) // 25)
    gem_page = st.number_input("Page", 1, int(max(gem_pages, 1)), 1, key="gem_page")
    gem_offset = (gem_page - 1) * 25
    
    gems = fetch_all("""
        SELECT workflow_id, title, problem_it_solves, views, overall_score,
               daily_life_practicality_score, daily_life_use_frequency,
               hidden_gem_score, node_count, canonical_url, creator_name,
               cost_class, complexity, rating_label
        FROM workflows
        WHERE hidden_gem_score >= 7.0 AND status = 'active'
        ORDER BY hidden_gem_score DESC, views ASC, workflow_id ASC
        LIMIT 25 OFFSET ?
    """, (gem_offset,))
    
    if gems:
        for idx, gem in enumerate(gems, start=1 + (gem_page-1)*25):
            with st.container(border=True):
                plain(f"#{idx} {gem['title']}")
                st.metric("Gem score", f"{gem['hidden_gem_score']:.1f}/10")
                plain(gem['problem_it_solves'] or 'Description unavailable')
                plain(f"Views: {gem['views']:,} | Overall: {gem['overall_score']:.2f}/10 ({gem['rating_label']})")
                plain(f"Daily-life: {gem['daily_life_practicality_score']:.1f}/10 | Frequency: {gem['daily_life_use_frequency']}")
                plain(f"Nodes: {gem['node_count']} | Cost: {gem['cost_class']} | Complexity: {gem['complexity']}")
                plain(f"Creator: {gem['creator_name'] or 'Unknown'}")
                source_link(gem['canonical_url'])
    else:
        st.info("No hidden gems found on this page.")

# Shared paginated table and export controls.
def render_page(loader, prefix, signature, size):
    state_key = prefix + "_current"
    signature_key = prefix + "_signature"
    if st.session_state.get(signature_key) != signature:
        st.session_state[state_key] = 1
        st.session_state[signature_key] = signature
    total, page, pages, rows = loader(st.session_state.get(state_key, 1))
    st.session_state[state_key] = page
    left, center, right = st.columns(3)
    if left.button("Previous", key=prefix+"_prev", disabled=page <= 1):
        st.session_state[state_key] = page - 1
        st.rerun()
    center.caption(f"Page {page} of {pages} · {total:,} records")
    if right.button("Next", key=prefix+"_next", disabled=page >= pages):
        st.session_state[state_key] = page + 1
        st.rerun()
    if rows:
        st.caption(f"Showing {(page-1)*size+1:,}–{(page-1)*size+len(rows):,} of {total:,}")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        a, b = st.columns(2)
        a.download_button("Download page CSV", export_rows(rows, "csv"),
                          file_name=prefix+".csv", mime="text/csv", key=prefix+"_csv")
        b.download_button("Download page JSON", export_rows(rows, "json"),
                          file_name=prefix+".json", mime="application/json", key=prefix+"_json")
        st.caption("Exports contain the current page only. CSV text is formula-neutralized; JSON preserves original values.")
    return total


# Leaderboards and rankings
if section == "Leaderboards & Rankings":
    st.subheader("Curated leaderboards")
    st.caption("27 ranking categories · Cached ranks and category-specific scores, not execution benchmarks.")
    selected_list = st.selectbox("Select Ranking Leaderboard:",
                                 options=list(dict(RANKINGS)), format_func=dict(RANKINGS).get)
    size = st.selectbox("Results per page", [10, 20, 50, 100], index=1, key="rank_size")
    if not render_page(lambda page: leaderboard_page(selected_list, page, size),
                       "rank", (selected_list, size), size):
        st.info("No cached rankings for this category. Select another leaderboard or generate rankings from an analyzed catalog.")


# Workflow explorer
if section == "Workflow Explorer":
    st.subheader("Explore workflows")
    st.caption("Search titles, descriptions, problems and recorded integration names. Filters combine with AND.")
    search_kw = st.text_input("Search Keyword / Integration", "")
    integration = st.text_input("Integration filter", "", help="Match a recorded integration name.")
    a, b = st.columns(2)
    comp = a.selectbox("Complexity", ["ALL", "BEGINNER", "INTERMEDIATE", "ADVANCED", "EXPERT"])
    cost = b.selectbox("Cost Class", ["ALL", "FREE", "MOSTLY_FREE", "LOW_COST", "PAID", "EXPENSIVE", "UNKNOWN"])
    with st.expander("Advanced filters", expanded=False):
        a, b = st.columns(2)
        min_s = a.slider("Min Overall Score", 0.0, 10.0, 0.0, 0.1)
        min_daily = b.slider("Min Daily-Life Score", 0.0, 10.0, 0.0, 0.1)
        a, b = st.columns(2)
        risk = a.selectbox("Static security risk", ["ALL", "LOW", "MEDIUM", "HIGH", "CRITICAL"])
        status = b.selectbox("Record status", ["ALL", "active", "possibly_removed", "removed"])
        ai = st.checkbox("AI-scored only")
    a, b = st.columns(2)
    sort = a.selectbox("Sort by", list(SORTS))
    size = b.selectbox("Results per page", [10, 25, 50, 100], index=1, key="explorer_size")
    filters = dict(keyword=search_kw, integration=integration, complexity=comp, cost=cost,
                   risk=risk, status=status, ai_only=ai, min_score=min_s, min_daily=min_daily, sort=sort)
    if not render_page(lambda page: explorer_page(**filters, page=page, size=size),
                       "explorer", (tuple(filters.items()), size), size):
        st.info("No workflows match these filters. Clear search terms, relax filters or seed the offline demo if the catalog is empty.")

# TAB 5: WORKFLOW DETAIL VIEW
if section == "Workflow Detail Audit":
    st.subheader("Comprehensive Workflow Audit & Deep Dive")
    
    all_workflows = fetch_all("SELECT workflow_id, title, overall_score FROM workflows ORDER BY overall_score DESC")
    
    if all_workflows:
        wf_choices = {f"#{w['workflow_id']} - {w['title']} ({w['overall_score']:.2f} ⭐)": w["workflow_id"] for w in all_workflows}
        selected_key = st.selectbox("Select Workflow to Audit:", options=list(wf_choices.keys()))
        selected_id = wf_choices[selected_key]
        
        wf = fetch_one("SELECT * FROM workflows WHERE workflow_id = ?", (selected_id,))
        nodes = fetch_all("SELECT * FROM workflow_nodes WHERE workflow_id = ?", (selected_id,))
        integrations = fetch_all("SELECT * FROM workflow_integrations WHERE workflow_id = ?", (selected_id,))
        evidence = fetch_all("SELECT * FROM score_evidence WHERE workflow_id = ? ORDER BY weight DESC", (selected_id,))
        penalties = fetch_all("SELECT * FROM penalties WHERE workflow_id = ?", (selected_id,))
        sec_findings = fetch_all("SELECT * FROM security_findings WHERE workflow_id = ?", (selected_id,))

        # Top Mandatory Summary Box
        with st.container(border=True):
            plain(wf['title'])
            st.markdown("**Problem it solves**")
            plain(wf.get('problem_it_solves') or 'Automates recurring task.')
            plain(f"Creator: {wf['creator_name'] or 'Unknown'} (@{wf['creator_username'] or 'unknown'}) | Views: {wf['views']:,}")
            source_link(wf['canonical_url'])

        # Top Badges Summary
        m1, m2, m3 = st.columns(3)
        m4, m5, m6 = st.columns(3)
        m7, _, _ = st.columns(3)
        m1.metric("Overall Score", f"{wf['overall_score']:.2f} / 10")
        m1.text(wf["rating_label"])
        m2.metric("Daily Practicality", f"{wf.get('daily_life_practicality_score') or 0.0:.1f} / 10")
        m2.text(wf.get("daily_life_use_frequency") or "Unknown frequency")
        m3.metric("Confidence", f"{wf['confidence_score']:.0f}%")
        m4.metric("Value Score", f"{wf['value_score']:.1f} / 10")
        m5.metric("Security Score", f"{wf['security_score']:.1f} / 10")
        m5.text(wf["security_risk_level"])
        m6.metric("Complexity", wf["complexity"])
        m7.metric("Cost Class", wf["cost_class"])

        if wf.get("description"):
            with st.expander("📝 Full Description & Overview", expanded=True):
                plain(wf["description"])

        # Score Breakdown & Evidence Table
        st.write("#### 📊 12-Dimension Evidence-Based Scoring Breakdown")
        st.caption("Stored evidence only · scores describe static analysis, not successful execution.")
        if evidence:
            st.altair_chart(evidence_chart(evidence), use_container_width=True, theme="streamlit")
            st.caption(f"{len(evidence)} recorded criteria. Raw scores and weighted contributions are distinct.")
            ev_df = pd.DataFrame([{
                "Criterion": e["criterion"].replace("_", " ").title(),
                "Raw Score": f"{e['raw_score']:.1f} / 10",
                "Weight": f"{e['weight']*100:.0f}%",
                "Weighted Score": f"{e['weighted_score']:.2f}",
                "Evidence": e["evidence"],
                "Reasoning": e["reasoning"],
                "Confidence": f"{e['confidence']:.0f}%",
                "Type": e["evidence_type"],
            } for e in evidence])
            st.dataframe(ev_df, use_container_width=True, hide_index=True)

        else:
            st.info("No score evidence recorded for this workflow.")
        st.write("#### Score reconciliation")
        a, b, c = st.columns(3)
        a.metric("Base score", f"{wf['base_score']:.2f}")
        b.metric("Recorded deductions", f"{sum(p['penalty_amount'] for p in penalties):.2f}")
        c.metric("Final stored score", f"{wf['overall_score']:.2f}")
        st.caption("Final score may include clamping and rounding. Deductions are heuristic labels.")
        if penalties:
            st.write("#### ⚠️ Penalties Deducted")
            for p in penalties:
                plain(f"{p['penalty_type']} (-{p['penalty_amount']} pts): {p['evidence']}")

        # Security Findings
        st.write("#### 🛡️ Security Audit Findings")
        if sec_findings:
            for sf in sec_findings:
                risk = sf["risk_level"]
                if risk in ("HIGH", "CRITICAL"):
                    st.error("High-priority static finding")
                elif risk == "MEDIUM":
                    st.warning("Medium-priority static finding")
                else:
                    st.info("Recorded static finding")
                plain(f"[{risk}] {sf['finding_type']}: {sf['description']}\nRecommendation: {sf['recommendation']}")
        else:
            st.info("No static findings recorded. Review the workflow before execution.")

        # Architecture & Nodes
        st.write("#### 🧩 Workflow Topology & Integrations")
        plain(f"Integrations ({len(integrations)}): {', '.join([i['integration_name'] for i in integrations]) or 'None'}")
        
        a, b, c = st.columns(3)
        a.metric("Recorded nodes", len(nodes))
        b.metric("Trigger nodes", sum(bool(n["is_trigger"]) for n in nodes))
        c.metric("AI nodes", sum(bool(n["is_ai"]) for n in nodes))
        st.caption("Node inventory, not an execution graph; connections are not inferred.")
        if nodes:
            node_table = pd.DataFrame([{
                "Node Name": n["node_name"],
                "Type": n["node_type_normalized"],
                "Category": n["node_category"],
                "Trigger?": "⚡ Yes" if n["is_trigger"] else "No",
                "AI?": "🤖 Yes" if n["is_ai"] else "No",
                "Credentials": n["credentials_needed"] or "None"
            } for n in nodes])
            st.dataframe(node_table, use_container_width=True, hide_index=True)
            
    else:
        st.info("No workflows indexed yet. Run supervisor pipeline first.")

# TAB 6: RECOMMENDATION ENGINE
if section == "Recommendation Engine":
    st.subheader("💡 Natural Language Recommendation Engine")
    st.write("Ask natural-language questions to discover the best evidence-backed workflows for your specific automation use case.")

    example_queries = [
        "Best n8n workflow for everyday use",
        "Best daily-life automations",
        "Best free Telegram AI agent",
        "Best Gmail workflow without OpenAI",
        "Best Google Sheets workflow using Gemini",
        "Best self-hosted RAG workflow",
        "Best beginner workflow",
        "Best appointment booking automation",
        "Best workflow with no paid API",
    ]
    
    st.caption("Rule-based matching; some preferences are soft ranking signals, not strict guarantees.")
    query_key = "hsl_rec_query"
    if query_key not in st.session_state:
        st.session_state[query_key] = "Best daily-life automations"
    example = st.selectbox("Example goals", example_queries)
    if st.button("Use example", key="rec_example"):
        st.session_state[query_key] = example
    user_q = st.text_input("Enter your automation goal or question:", key=query_key)
    limit = st.selectbox("Number of recommendations", [3, 5, 10], index=1)
    if st.button("Get Evidence-Backed Recommendations 🚀", type="primary"):
        if user_q.strip():
            st.session_state["hsl_rec_result"] = (user_q.strip(), limit, rec_engine.recommend(user_q.strip(), limit=limit))
        else:
            st.session_state.pop("hsl_rec_result", None)
            st.warning("Enter an automation goal first.")
    result = st.session_state.get("hsl_rec_result")
    if result:
        submitted_q, submitted_limit, recs = result
        if submitted_q != user_q.strip() or submitted_limit != limit:
            st.info("Inputs changed. Submit to refresh the displayed results.")
        st.subheader("Top recommendations")
        plain(submitted_q)
        
        if recs:
            for i, r in enumerate(recs, start=1):
                with st.container(border=True):
                    plain(f"#{i} {r['workflow_name']}")
                    plain(r['problem_it_solves'])
                    a, b, c = st.columns(3)
                    a.metric("Overall", f"{r['overall_score']}/10")
                    b.metric("Daily practicality", f"{r['daily_life_practicality_score']}/10")
                    c.metric("Confidence", f"{r['confidence']}%")
                    plain(f"Overall: {r['overall_score']}/10 ({r['rating_label']}) | Daily practicality: {r['daily_life_practicality_score']}/10 ({r['daily_life_use_frequency']})")
                    plain(f"Confidence: {r['confidence']}% | Cost: {r['cost']} | Complexity: {r['complexity']}")
                    plain("Integrations: " + ', '.join(r['integrations']))
                    st.markdown("**Why recommended**")
                    plain(r['why_recommended'])
                    st.markdown("**Strengths**")
                    for strength in r['strengths']:
                        plain(cautious_claim(strength))
                    st.markdown("**Considerations**")
                    for weakness in r['weaknesses']:
                        plain(cautious_claim(weakness))
                    source_link(r['original_url'])
        else:
            st.warning("No matching workflows found for this specific query. Try relaxing constraints.")

# TAB 7: DUPLICATE INTELLIGENCE
if section == "Duplicate Intelligence":
    st.subheader("Multi-Layer Duplicate & Variant Intelligence")
    st.write("Identifies exact structural duplicates, near-duplicates, and creative variants across the template catalog using graph hashing and similarity layers.")
    
    dup_rows = fetch_all(
        """
        SELECT d.duplicate_type, d.similarity_score, d.similarity_reason,
               w1.workflow_id as id1, w1.title as title1, w1.overall_score as score1,
               w2.workflow_id as id2, w2.title as title2, w2.overall_score as score2
        FROM duplicates d
        JOIN workflows w1 ON d.workflow_id = w1.workflow_id
        JOIN workflows w2 ON d.duplicate_of_id = w2.workflow_id
        ORDER BY d.similarity_score DESC
        """
    )
    
    if dup_rows:
        st.write(f"Detected **{len(dup_rows)}** duplicate / variant relationships:")
        d_table = pd.DataFrame([{
            "Type": r["duplicate_type"],
            "Similarity": f"{r['similarity_score']*100:.0f}%",
            "Template A": f"#{r['id1']} {r['title1']} ({r['score1']:.1f}⭐)",
            "Template B": f"#{r['id2']} {r['title2']} ({r['score2']:.1f}⭐)",
            "Reason": r["similarity_reason"]
        } for r in dup_rows])
        st.dataframe(d_table, use_container_width=True, hide_index=True)
    else:
        st.info("No duplicates detected in the current workflow batch.")
