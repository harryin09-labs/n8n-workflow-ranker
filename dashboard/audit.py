"""Presentation helpers for static workflow audits."""
import altair as alt
import pandas as pd
from urllib.parse import urlsplit
import re


def safe_catalog_url(value):
    url = str(value or "")
    try:
        p = urlsplit(url)
        if (p.scheme == "https" and p.netloc == "n8n.io"
                and re.fullmatch(r"/workflows/[A-Za-z0-9][A-Za-z0-9-]*/?", p.path)
                and not p.query and not p.fragment
                and not any(ord(c) < 33 for c in url)
                and "\\" not in url):
            return url
    except ValueError:
        pass
    return None


def evidence_chart(evidence):
    frame = pd.DataFrame([
        {"Criterion": e["criterion"].replace("_", " ").title(),
         "Score": e["raw_score"], "Weight": e["weight"],
         "Contribution": e["weighted_score"], "Confidence": e["confidence"]}
        for e in evidence
    ])
    return alt.Chart(frame).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("Criterion:N", sort="-x", title=None),
        x=alt.X("Score:Q", scale=alt.Scale(domain=[0, 10]), title="Raw score / 10"),
        tooltip=["Criterion:N", alt.Tooltip("Score:Q", format=".2f"),
                 alt.Tooltip("Weight:Q", format=".0%"),
                 alt.Tooltip("Contribution:Q", format=".2f"),
                 alt.Tooltip("Confidence:Q", format=".0f")]
    ).properties(height=max(180, 30 * len(frame)))


def cautious_claim(value):
    replacements = {
        "100% free with zero recurring API costs": "Estimated free cost class; verify actual hosting and API costs.",
        "Standard tested n8n template": "Catalog template with stored static analysis.",
        "None identified under standard operating parameters": "No additional considerations reported by this heuristic; review before use.",
    }
    return replacements.get(value, value)
