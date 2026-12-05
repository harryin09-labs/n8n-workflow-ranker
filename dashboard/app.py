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
from agents.recommendation import RecommendationEngine
from agents.ranking import RankingAgent

from urllib.parse import urlsplit


def source_link(url):
    try:
        parsed = urlsplit(str(url or ""))
        allowed = (parsed.scheme == "https" and parsed.netloc == "n8n.io"
                   and parsed.path.startswith("/workflows/")
                   and not any(ord(ch) < 33 for ch in str(url)))
    except ValueError:
        allowed = False
    if allowed:
        st.link_button("Open source workflow", str(url))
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
        ORDER BY daily_life_practicality_score DESC, overall_score DESC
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
    
    gem_pages = fetch_one("SELECT CEIL(COUNT(*)/25.0) as total FROM workflows WHERE hidden_gem_score >= 7.0 AND status = 'active'")["total"] or 1
    gem_page = st.number_input("Page", 1, int(max(gem_pages, 1)), 1, key="gem_page")
    gem_offset = (gem_page - 1) * 25
    
    gems = fetch_all("""
        SELECT workflow_id, title, problem_it_solves, views, overall_score,
               daily_life_practicality_score, daily_life_use_frequency,
               hidden_gem_score, node_count, canonical_url, creator_name,
               cost_class, complexity, rating_label
        FROM workflows
        WHERE hidden_gem_score >= 7.0 AND status = 'active'
        ORDER BY hidden_gem_score DESC, views ASC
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

# TAB 2 (cont): LEADERBOARDS & RANKINGS
if section == "Leaderboards & Rankings":
    st.subheader("Curated Leaderboards & Multi-Category Rankings")
    
    rankings_available = [
        ("top_overall", "🏆 Top Overall Workflows"),
        ("top_daily_life", "🌟 Most Practical for Daily Life"),
        ("most_practical", "⚡ Most Practical Overall"),
        ("best_quick_wins", "🌱 Best Quick Wins (Beginner + High Value)"),
        ("hidden_gems", "💎 Hidden Gems (High Quality, Low Views)"),
        ("best_roi_value", "📈 Best ROI / Value Score"),
        ("top_ai_agents", "🤖 Top AI Agents"),
        ("top_rag", "📚 Top RAG & Vector Knowledge"),
        ("top_completely_free", "💚 Top 100% Free (Zero API Cost)"),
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

    selected_list = st.selectbox(
        "Select Ranking Leaderboard:",
        options=[r[0] for r in rankings_available],
        format_func=lambda x: next((r[1] for r in rankings_available if r[0] == x), x)
    )

    leaderboard_data = ranking_agent.get_ranking_list(selected_list, limit=20)
    
    if leaderboard_data:
        display_data = []
        for row in leaderboard_data:
            display_data.append({
                "Rank": f"#{row['rank_position']}",
                "Score": f"{row['score_value']:.2f} ⭐",
                "Daily-Life Score": f"{row.get('daily_life_practicality_score') or 0.0:.1f} / 10",
                "Frequency": row.get("daily_life_use_frequency") or "Weekly",
                "Title": row["title"],
                "Problem It Solves": row.get("problem_it_solves") or "N/A",
                "Complexity": row["complexity"],
                "Cost": row["cost_class"],
                "Confidence": f"{row['confidence_score']:.0f}%",
                "URL": row["canonical_url"],
            })
        st.dataframe(pd.DataFrame(display_data), use_container_width=True, hide_index=True)
    else:
        st.info("No rankings cached for this category yet. Run ranking agent to populate.")

# TAB 4: WORKFLOW EXPLORER
if section == "Workflow Explorer":
    st.subheader("Filter, Search, and Explore Workflows")
    
    f1, f2 = st.columns(2)
    f3, f4 = st.columns(2)
    f5 = st.container()
    with f1:
        min_s = st.slider("Min Overall Score", 0.0, 10.0, 0.0, 0.1)
    with f2:
        min_daily = st.slider("Min Daily-Life Score", 0.0, 10.0, 0.0, 0.1)
    with f3:
        comp_filter = st.selectbox("Complexity", ["ALL", "BEGINNER", "INTERMEDIATE", "ADVANCED", "EXPERT"])
    with f4:
        cost_filter = st.selectbox("Cost Class", ["ALL", "FREE", "MOSTLY_FREE", "LOW_COST", "PAID", "EXPENSIVE"])
    with f5:
        search_kw = st.text_input("Search Keyword / Integration", "")

    query = "SELECT * FROM workflows WHERE overall_score >= ? AND daily_life_practicality_score >= ?"
    params = [min_s, min_daily]

    if comp_filter != "ALL":
        query += " AND complexity = ?"
        params.append(comp_filter)
    if cost_filter != "ALL":
        query += " AND cost_class = ?"
        params.append(cost_filter)
    if search_kw.strip():
        query += " AND (title LIKE ? OR description LIKE ? OR problem_it_solves LIKE ?)"
        params.extend([f"%{search_kw}%", f"%{search_kw}%", f"%{search_kw}%"])

    # Database-backed pagination
    count_query = query.replace("SELECT *", "SELECT COUNT(*) as total")
    total_count = fetch_one(count_query, tuple(params))["total"]
    
    page_size = st.slider("Results per page", 10, 100, 25, key="page_size")
    total_pages = max(1, (total_count + page_size - 1) // page_size)
    page = st.number_input("Page", 1, total_pages, 1, key="page_num")
    
    offset = (page - 1) * page_size
    query += f" ORDER BY overall_score DESC LIMIT ? OFFSET ?"
    results = fetch_all(query, tuple(params + [page_size, offset]))

    st.write(f"Found **{total_count:,}** workflows matching filters (Page {page}/{total_pages}):")
    if results:
        table_rows = []
        for r in results:
            table_rows.append({
                "ID": r["workflow_id"],
                "Title": r["title"],
                "Problem It Solves": r.get("problem_it_solves") or "N/A",
                "Overall Score": f"{r['overall_score']:.2f}",
                "Daily-Life Score": f"{r.get('daily_life_practicality_score') or 0.0:.1f}",
                "Frequency": r.get("daily_life_use_frequency") or "Weekly",
                "Rating": r["rating_label"],
                "Complexity": r["complexity"],
                "Cost": r["cost_class"],
                "Security": f"{r['security_score']:.1f}",
                "Value": f"{r['value_score']:.1f}",
                "Views": f"{r['views']:,}",
            })
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)
    else:
        st.info("No workflows found matching the specified criteria.")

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
        m1.metric("Overall Score", f"{wf['overall_score']:.2f} / 10", wf["rating_label"])
        m2.metric("Daily Practicality", f"{wf.get('daily_life_practicality_score') or 0.0:.1f} / 10", wf.get("daily_life_use_frequency") or "Weekly")
        m3.metric("Confidence", f"{wf['confidence_score']:.0f}%")
        m4.metric("Value Score", f"{wf['value_score']:.1f} / 10")
        m5.metric("Security Score", f"{wf['security_score']:.1f} / 10", wf['security_risk_level'])
        m6.metric("Complexity", wf["complexity"])
        m7.metric("Cost Class", wf["cost_class"])

        if wf.get("description"):
            with st.expander("📝 Full Description & Overview", expanded=True):
                plain(wf["description"])

        # Score Breakdown & Evidence Table
        st.write("#### 📊 12-Dimension Evidence-Based Scoring Breakdown")
        if evidence:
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

        if penalties:
            st.write("#### ⚠️ Penalties Deducted")
            for p in penalties:
                plain(f"{p['penalty_type']} (-{p['penalty_amount']} pts): {p['evidence']}")

        # Security Findings
        st.write("#### 🛡️ Security Audit Findings")
        if sec_findings:
            for sf in sec_findings:
                risk = sf["risk_level"]
                color = "red" if risk in ("HIGH", "CRITICAL") else "orange" if risk == "MEDIUM" else "green"
                plain(f"[{risk}] {sf['finding_type']}: {sf['description']}\nRecommendation: {sf['recommendation']}")
        else:
            st.info("No static findings recorded. Review the workflow before execution.")

        # Architecture & Nodes
        st.write("#### 🧩 Workflow Topology & Integrations")
        plain(f"Integrations ({len(integrations)}): {', '.join([i['integration_name'] for i in integrations]) or 'None'}")
        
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
    
    col_ex1, col_ex2 = st.columns([1, 3])
    with col_ex1:
        st.write("**Try Example Queries:**")
        for eq in example_queries[:5]:
            if st.button(eq, key=f"ex_{eq}"):
                st.session_state["query_input"] = eq
                
    with col_ex2:
        user_q = st.text_input("Enter your automation goal or question:", value=st.session_state.get("query_input", "Best daily-life automations"))
        submit_btn = st.button("Get Evidence-Backed Recommendations 🚀", type="primary")

    if user_q and (submit_btn or "query_input" in st.session_state):
        recs = rec_engine.recommend(user_q, limit=5)
        st.subheader("Top recommendations")
        plain(user_q)
        
        if recs:
            for i, r in enumerate(recs, start=1):
                with st.container(border=True):
                    plain(f"#{i} {r['workflow_name']}")
                    plain(r['problem_it_solves'])
                    plain(f"Overall: {r['overall_score']}/10 ({r['rating_label']}) | Daily practicality: {r['daily_life_practicality_score']}/10 ({r['daily_life_use_frequency']})")
                    plain(f"Confidence: {r['confidence']}% | Cost: {r['cost']} | Complexity: {r['complexity']}")
                    plain("Integrations: " + ', '.join(r['integrations']))
                    st.markdown("**Why recommended**")
                    plain(r['why_recommended'])
                    st.markdown("**Strengths**")
                    for strength in r['strengths']:
                        plain(strength)
                    st.markdown("**Considerations**")
                    for weakness in r['weaknesses']:
                        plain(weakness)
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
