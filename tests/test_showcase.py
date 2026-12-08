"""Regression guards for the published shape of the offline showcase."""
import json
import math
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from demo.fixtures import sample_workflows


ROOT = Path(__file__).resolve().parents[1]
SHOWCASE = ROOT / "docs" / "showcase"


class ShowcaseHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                assert value not in self.ids
                self.ids.add(value)
            if key in {"src", "href", "poster"}:
                self.references.append((tag, key, value))
            assert key != "srcset" and not key.startswith("on")


def test_showcase_internal_references_are_publishable_and_offline():
    page = ShowcaseHTML()
    page.feed((SHOWCASE / "index.html").read_text(encoding="utf-8"))
    media = set()
    for tag, attribute, value in page.references:
        url = urlsplit(value)
        if url.netloc or url.scheme:
            assert tag == "a" and attribute == "href"
            assert url.scheme == "https" and url.netloc == "github.com"
            assert url.path.startswith("/harryin09-labs/n8n-workflow-ranker")
            continue
        if url.fragment:
            assert url.fragment in page.ids
        if url.path:
            path = (SHOWCASE / url.path).resolve()
            assert path.is_relative_to(SHOWCASE) and path.is_file()
            if path.suffix == ".webp":
                media.add(path.name)
    assert media == {
        "overview-light.webp", "overview-dark.webp", "leaderboards.webp", "explorer.webp",
        "workflow-audit.webp", "recommendations.webp", "overview-mobile.webp",
    }
    assert (SHOWCASE / "LICENSE.txt").read_bytes() == (ROOT / "LICENSE").read_bytes()
    assert (SHOWCASE / "third-party-notices.txt").read_bytes() == (ROOT / "THIRD_PARTY_NOTICES.md").read_bytes()
    assert (SHOWCASE / "assets" / "dashboard-tour.mp4").stat().st_size < 2_000_000


def test_showcase_payload_uses_only_the_original_synthetic_fixtures():
    script = (SHOWCASE / "demo-data.js").read_text(encoding="utf-8")
    rows = json.loads(script.split("const DEMO_WORKFLOWS = ", 1)[1].strip().removesuffix(";"))
    assert len(rows) == 8
    assert {row["title"] for row in rows} == {item["workflow"]["name"] for item in sample_workflows()}
    for row in rows:
        assert set(row) == {
            "title", "problem_it_solves", "overall_score", "daily_life_practicality_score",
            "complexity", "cost_class", "security_risk_level", "confidence_score",
            "services", "criteria",
        }
        assert 0 <= row["overall_score"] <= 10
        assert 0 <= row["daily_life_practicality_score"] <= 10
        assert 0 <= row["confidence_score"] <= 100
        assert isinstance(row["services"], list)
        assert len(row["criteria"]) == 12
        assert math.isclose(sum(criterion["weight"] for criterion in row["criteria"]), 1)
        assert all(set(item) == {"criterion", "raw_score", "weight"} for item in row["criteria"])
