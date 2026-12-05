"""Create a new isolated synthetic database using the actual ranking pipeline."""
import argparse
import os
from pathlib import Path

from demo.fixtures import sample_workflows


def seed_demo(path):
    target = Path(path).resolve()
    if target.suffix != ".db":
        raise ValueError("Use a new .db file for the demo.")
    target.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: never reuse or overwrite an existing database.
    with target.open("xb"):
        pass
    previous = {k: os.environ.get(k) for k in ("DATABASE_PATH", "ENABLE_AI_SCORING")}
    try:
        os.environ["DATABASE_PATH"] = str(target)
        os.environ["ENABLE_AI_SCORING"] = "false"
        from database.db import init_db, get_db
        from agents.extractor import ExtractorAgent
        from agents.analyst import AnalystAgent
        from agents.scorer import ScorerAgent
        from agents.ranking import RankingAgent
        init_db(str(target))
        extractor = ExtractorAgent(normalized_dir=str(target.parent))
        analyst, scorer = AnalystAgent(), ScorerAgent()
        with get_db(str(target)) as conn:
            for raw in sample_workflows():
                wid = raw["workflow"]["id"]
                normalized = extractor.extract_and_normalize(wid, raw)
                # Never present a synthetic record as a real catalog entry.
                normalized["canonical_url"] = f"https://example.invalid/hsl-demo/{wid}"
                conn.execute(
                    "INSERT INTO discovery_records (workflow_id, canonical_url, slug, discovery_source, crawl_status) VALUES (?, ?, ?, ?, ?)",
                    (wid, normalized["canonical_url"], normalized["slug"], "manual", "processed"),
                )
                scorer.score_and_persist(analyst.analyze_workflow(normalized), conn=conn)
        RankingAgent().generate_all_rankings()
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, help="New .db path; existing files refused")
    args = parser.parse_args()
    print(f"Synthetic demo database: {seed_demo(args.database)}")
