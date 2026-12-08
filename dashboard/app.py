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
from database.db import fetch_all, fetch_one, init_db, get_db_path
from dashboard.bounded import audit_choices, audit_snapshot, duplicate_page
from dashboard.analytics import catalog_snapshot, category_chart, score_chart
from dashboard.explorer import RANKINGS, SORTS, explorer_page, leaderboard_page, export_rows
from agents.recommendation import RecommendationEngine
from extraction.integration_taxonomy import safe_identity, taxonomy, workflow_services

from dashboard.audit import safe_catalog_url, evidence_chart, cautious_claim


METADATA_COMPLETENESS_LABEL = "Metadata Completeness"
METADATA_COMPLETENESS_HELP = (
    "This metric measures the availability of workflow metadata. "
    "It does not represent a verified probability of correctness or successful workflow execution."
)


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
    initial_sidebar_state="auto"
)

# Initialize database if needed
# Initialize once per session/database path; no shared global cache.
db_identity = os.path.realpath(get_db_path())
if st.session_state.get('hsl_initialized_db') != db_identity or not os.path.isfile(db_identity):
    init_db()
    st.session_state['hsl_initialized_db'] = db_identity
    st.session_state.pop('hsl_rec_result', None)
    for prefix in ("rank", "explorer", "duplicates"):
        for suffix in ("_current", "_signature"):
            st.session_state.pop(prefix + suffix, None)


# HSL workspace shell
st.sidebar.image(str(Path(ROOT_DIR) / "assets/branding/hsl-logo.svg"), width=64)
st.sidebar.title("HSL")
st.sidebar.caption("Harpreet Singh Lab · Workflow intelligence")
SECTIONS = ["Overview & Metrics","Daily-Life Automations","Leaderboards & Rankings","Hidden Gems","Workflow Explorer","Workflow Detail Audit","Recommendation Engine","Duplicate Intelligence"]
section = st.sidebar.radio("Workspace", SECTIONS, key="hsl_section")
st.sidebar.caption("Appearance: open the top-right menu and choose System, Light or Dark.")
st.sidebar.toggle("Compact layout (single column)", key="hsl_compact", help="Use on narrow screens or for larger text.")


def layout_columns(spec):
    if st.session_state.get("hsl_compact", False):
        return [st.container() for _ in range(spec if isinstance(spec, int) else len(spec))]
    return st.columns(spec)

st.sidebar.caption("Scores are static indicators, not execution guarantees.")
st.title("n8n Workflow Ranker")
st.caption("Harpreet Singh Lab · Discover, analyze, score and rank")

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

    cols = layout_columns(3)
    metric_card(cols[0], "Discovered", f"{summary['discovered']:,}",
                "Unique records in discovery_records.")
    metric_card(cols[1], "Analyzed", f"{summary['analyzed']:,}",
                "Stored workflow records, including non-active statuses.")
    metric_card(cols[2], "Avg Overall Score", score_text(summary["avg_score"]),
                "Mean stored overall score; no score when the catalog is empty.")
    cols = layout_columns(3)
    metric_card(cols[0], "Avg Daily-Life Score", score_text(summary["avg_daily"]),
                "Mean stored daily-life practicality score.")
    metric_card(cols[1], "AI-scored workflows", f"{summary['ai_scored']:,}",
                "Records with a non-null AI score; not a count of model requests.")
    metric_card(cols[2], "Estimated free", f"{summary['free']:,}",
                "Cost class FREE; hosting and external costs may still apply.")
    cols = layout_columns(3)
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
            st.caption("One-point bands: lower bound included, upper bound excluded except 10. Hover for counts.")
        else:
            st.info("No valid overall scores in the 0–10 range.")
        if summary["valid_scores"] != summary["analyzed"]:
            st.warning("Some stored scores are outside the valid 0–10 range and are excluded from the histogram.")
        st.subheader("Catalog breakdown")
        items = list(distributions.items())
        for index in range(0, len(items), 2):
            columns = layout_columns(2)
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
    st.write("Ranked primarily by **Practical Use in Daily Life Score** (15% weight) — estimating everyday usefulness, frequency, and potential time savings in normal personal or professional routines.")
    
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
                title, score = layout_columns([4, 1])
                title.text(f"#{idx} {wf['title']}")
                title.text(f"{wf['daily_life_practicality_label']} · {wf['daily_life_use_frequency']} · {wf['complexity']}")
                score.metric("Daily practicality", f"{wf['daily_life_practicality_score']:.1f}/10")
                plain(f"Overall {wf['overall_score']:.2f}/10 · Estimated cost {wf['cost_class']} · {METADATA_COMPLETENESS_LABEL} {wf['confidence_score']:.0f}%")
                with st.expander("Stored problem description"):
                    plain(wf['problem_it_solves'] or 'Description unavailable')
                    st.caption("Heuristic description; verify against source.")
                source_link(wf['canonical_url'])
    else:
        st.info("No daily life workflows indexed yet.")

# TAB 3: HIDDEN GEMS — specially curated high-quality low-visibility workflows
if section == "Hidden Gems":
    st.subheader("💎 Hidden Gems — Underappreciated, High-Quality Workflows")
    st.write("Candidates with high stored hidden-gem scores; review their quality and visibility evidence before use.")
    
    gem_count = fetch_one("SELECT COUNT(*) as cnt FROM workflows WHERE hidden_gem_score >= 7.0 AND status = 'active'")["cnt"]
    st.info(f"{gem_count} active hidden-gem candidates, based on stored heuristic scores.")
    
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
                title, score = layout_columns([4, 1])
                title.text(f"#{idx} {gem['title']}")
                title.text(f"{gem['views']:,} views · {gem['node_count']} nodes · {gem['complexity']}")
                score.metric("Gem score", f"{gem['hidden_gem_score']:.1f}/10")
                plain(f"Overall {gem['overall_score']:.2f}/10 · Daily-life {gem['daily_life_practicality_score']:.1f}/10 · Estimated cost {gem['cost_class']}")
                with st.expander("Stored description and creator"):
                    plain(gem['problem_it_solves'] or 'Description unavailable')
                    plain(f"Creator: {gem['creator_name'] or 'Unknown'} · Frequency: {gem['daily_life_use_frequency']}")
                    st.caption("Heuristic description; verify against source.")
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
    left, center, right = layout_columns(3)
    if left.button("Previous", key=prefix+"_prev", disabled=page <= 1):
        st.session_state[state_key] = page - 1
        st.rerun()
    center.caption(f"Page {page} of {pages} · {total:,} records")
    if right.button("Next", key=prefix+"_next", disabled=page >= pages):
        st.session_state[state_key] = page + 1
        st.rerun()
    if rows:
        st.caption(f"Showing {(page-1)*size+1:,}–{(page-1)*size+len(rows):,} of {total:,}")
        frame = pd.DataFrame(rows)
        preferred = {
            "rank": ["Rank", "Ranking Score", "Title", "Complexity", "Cost", "ID"],
            "explorer": ["Title", "Overall Score", "Daily-Life Score", "Complexity", "Cost", "ID"],
            "duplicates": ["Similarity", "Type", "Template A", "Template B", "ID A", "ID B"],
        }.get(prefix, list(frame.columns))
        visible = [c for c in preferred if c in frame.columns]
        st.dataframe(frame[visible], use_container_width=True, hide_index=True,
                     column_config={"Title": st.column_config.TextColumn("Workflow", width="large"),
                                    "Overall Score": st.column_config.NumberColumn(format="%.2f"),
                                    "Ranking Score": st.column_config.NumberColumn(format="%.2f")})
        with st.expander("All record fields"):
            st.dataframe(frame, use_container_width=True, hide_index=True, column_config={
                "Confidence": st.column_config.NumberColumn(METADATA_COMPLETENESS_LABEL, help=METADATA_COMPLETENESS_HELP),
            })
        st.caption("Full fields remain available in the expander and exports.")
        a, b = layout_columns(2)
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
    search_kw = st.text_input("Search Keyword / Integration", "", max_chars=200)
    integration = st.text_input("Integration filter", "", max_chars=200, help="Match a recorded integration name.")
    a, b = layout_columns(2)
    comp = a.selectbox("Complexity", ["ALL", "BEGINNER", "INTERMEDIATE", "ADVANCED", "EXPERT"])
    cost = b.selectbox("Cost Class", ["ALL", "FREE", "MOSTLY_FREE", "LOW_COST", "PAID", "EXPENSIVE", "UNKNOWN"])
    with st.expander("Advanced filters", expanded=False):
        a, b = layout_columns(2)
        min_s = a.slider("Min Overall Score", 0.0, 10.0, 0.0, 0.1)
        min_daily = b.slider("Min Daily-Life Score", 0.0, 10.0, 0.0, 0.1)
        a, b = layout_columns(2)
        risk = a.selectbox("Static security risk", ["ALL", "LOW", "MEDIUM", "HIGH", "CRITICAL"])
        status = b.selectbox("Record status", ["ALL", "active", "possibly_removed", "removed"])
        ai = st.checkbox("AI-scored only")
    a, b = layout_columns(2)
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
    
    audit_query = st.text_input("Find workflow by title or ID", max_chars=200)
    total_choices, all_workflows = audit_choices(audit_query)
    st.caption(f"Showing {len(all_workflows)} of {total_choices:,} matches (maximum 100). Refine search to find other records.")
    
    if all_workflows:
        wf_choices = {f"#{w['workflow_id']} - {w['title']} ({w['overall_score']:.2f} ⭐)": w["workflow_id"] for w in all_workflows}
        selected_key = st.selectbox("Select Workflow to Audit:", options=list(wf_choices.keys()))
        selected_id = wf_choices[selected_key]
        
        snapshot = audit_snapshot(selected_id)
        if snapshot is None:
            st.info("Workflow no longer exists. Refresh your selection.")
            st.stop()
        wf, nodes, integrations, evidence, penalties, sec_findings = snapshot

        # Top Mandatory Summary Box
        with st.container(border=True):
            plain(wf['title'])
            st.markdown("**Problem it solves**")
            plain(wf.get('problem_it_solves') or 'Automates recurring task.')
            plain(f"Creator: {wf['creator_name'] or 'Unknown'} (@{wf['creator_username'] or 'unknown'}) | Views: {wf['views']:,}")
            source_link(wf['canonical_url'])

        # Top Badges Summary
        m1, m2, m3 = layout_columns(3)
        m4, m5, m6 = layout_columns(3)
        m7, _, _ = layout_columns(3)
        m1.metric("Overall Score", f"{wf['overall_score']:.2f} / 10")
        m1.text(wf["rating_label"])
        m2.metric("Daily Practicality", f"{wf.get('daily_life_practicality_score') or 0.0:.1f} / 10")
        m2.text(wf.get("daily_life_use_frequency") or "Unknown frequency")
        m3.metric(METADATA_COMPLETENESS_LABEL, f"{wf['confidence_score']:.0f}%", help=METADATA_COMPLETENESS_HELP)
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
        a, b, c = layout_columns(3)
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
        if nodes:
            with st.expander("Integration taxonomy"):
                node_types = sorted({safe_identity(n.get("node_type")) for n in nodes})
                services = sorted(workflow_services(node_types))
                plain(f"Identified external services ({len(services)}): {', '.join(services) or 'None identified'}")
                st.caption("Derived from recorded node identities. Existing integration counts remain the inputs to scoring and rankings.")
                taxonomy_rows = []
                for node_type in node_types:
                    entry = taxonomy(node_type)
                    taxonomy_rows.append({
                        "Node type": node_type,
                        "Service": entry["service"] or "—",
                        "Service identity": entry["axis_a"],
                        "Execution role": entry["axis_b"],
                        "Capability flags": ", ".join(entry["flags"]) or "—",
                        "Classification confidence": entry["axis_d"],
                    })
                st.dataframe(pd.DataFrame(taxonomy_rows), hide_index=True)
        
        a, b, c = layout_columns(3)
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
    user_q = st.text_input("Enter your automation goal or question:", key=query_key, max_chars=500)
    limit = st.selectbox("Number of recommendations", [3, 5, 10], index=1)
    if st.button("Get Evidence-Backed Recommendations 🚀", type="primary"):
        if user_q.strip():
            st.session_state["hsl_rec_result"] = (user_q.strip(), limit, RecommendationEngine().recommend(user_q.strip(), limit=limit))
        else:
            st.session_state.pop("hsl_rec_result", None)
            st.warning("Enter an automation goal first.")
    if st.button("Clear results", key="rec_clear"):
        st.session_state.pop("hsl_rec_result", None)
    result = st.session_state.get("hsl_rec_result")
    if result:
        submitted_q, submitted_limit, recs = result
        if submitted_q != user_q.strip() or submitted_limit != limit:
            st.info("Inputs changed. Submit to refresh the displayed results.")
        st.subheader("Top recommendations")
        st.caption("Results reflect the catalog at submission time. Submit again to refresh.")
        plain(submitted_q)
        
        if recs:
            for i, r in enumerate(recs, start=1):
                with st.container(border=True):
                    plain(f"#{i} {r['workflow_name']}")
                    plain(r['problem_it_solves'])
                    a, b, c = layout_columns(3)
                    a.metric("Overall", f"{r['overall_score']}/10")
                    b.metric("Daily practicality", f"{r['daily_life_practicality_score']}/10")
                    c.metric(METADATA_COMPLETENESS_LABEL, f"{r['confidence']}%", help=METADATA_COMPLETENESS_HELP)
                    plain(f"Overall: {r['overall_score']}/10 ({r['rating_label']}) | Daily practicality: {r['daily_life_practicality_score']}/10 ({r['daily_life_use_frequency']})")
                    plain(f"{METADATA_COMPLETENESS_LABEL}: {r['confidence']}% | Cost: {r['cost']} | Complexity: {r['complexity']}")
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
    
    size = st.selectbox("Results per page", [10, 25, 50, 100], index=1, key="dup_size")
    if not render_page(lambda page: duplicate_page(page, size), "duplicates", (size,), size):
        st.info("No duplicate or variant relationships recorded.")
