"""Keep product documentation aligned with the application."""
from pathlib import Path
import re
import yaml
from scoring.score import WEIGHTS, RATING_LABELS
from api.app import app

ROOT = Path(__file__).resolve().parents[1]


def test_documentation_links():
    paths = [ROOT / "README.md", *[ROOT / "docs" / name for name in ("INSTALLATION.md", "ARCHITECTURE.md", "SCORING.md", "DATABASE.md", "API.md", "BENCHMARKS.md", "LAUNCH_KIT.md")]]
    for path in paths:
        content = path.read_text(encoding="utf-8")
        targets = re.findall(r"\]\(([^)]+)\)", content)
        targets += re.findall(r'(?:href|src|srcset)="([^"]+)"', content)
        for target in targets:
            if target.startswith(("https://", "http://")):
                continue
            relative, _, anchor = target.partition("#")
            destination = path.parent / relative if relative else path
            assert destination.exists(), (path, target)
            if anchor and destination.suffix == ".md":
                headings = re.findall(r"^#{1,6} (.+)$", destination.read_text(encoding="utf-8"), re.M)
                slugs = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                assert anchor in slugs, (path, target)


def test_scoring_and_schema_documentation():
    rubric = yaml.safe_load((ROOT / "scoring/rubric.yaml").read_text())["weights"]
    assert rubric == WEIGHTS
    doc = (ROOT / "docs/SCORING.md").read_text(encoding="utf-8")
    for key, weight in WEIGHTS.items():
        assert f"| `{key}` | {round(weight * 100)}% |" in doc
    for low, high, label in RATING_LABELS:
        assert f"| {low:.2f}–{high:.2f} | {label} |" in doc
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for key, weight in WEIGHTS.items():
        label = key.replace("_", " ").capitalize().replace("Daily life", "Daily-life")
        assert f"| {label} | {round(weight * 100)}% |" in readme
    schema = (ROOT / "database/schema.sql").read_text(encoding="utf-8")
    names = re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", schema)
    database_doc = (ROOT / "docs/DATABASE.md").read_text(encoding="utf-8")
    assert len(names) == 14
    assert all(f"`{name}`" in database_doc for name in names)


def test_api_and_value_documentation():
    doc = (ROOT / "docs/API.md").read_text(encoding="utf-8")
    for route in app.routes:
        if "GET" in getattr(route, "methods", set()) and getattr(route, "include_in_schema", False):
            assert f"`{route.path}`" in doc
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "not a measured benchmark" in readme
    assert "350 minutes" in readme
    assert f"{50 * (8 - 1)} minutes" in readme
    assert f"INR {round(50 * (8 - 1) / 60 * 500):,}" in readme
    assert "python.exe -m demo.seed" in readme
    assert ".venv/bin/python -m demo.seed" in readme
