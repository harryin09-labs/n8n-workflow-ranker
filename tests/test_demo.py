"""Offline demo and safety smoke tests."""
import socket
import sqlite3
import pytest

from demo.seed import seed_demo


def test_synthetic_demo(tmp_path, monkeypatch):
    def deny_network(*args, **kwargs):
        raise AssertionError("Demo attempted an external connection")
    monkeypatch.setattr(socket.socket, "connect", deny_network)
    monkeypatch.setattr(socket.socket, "connect_ex", deny_network)
    monkeypatch.setattr(socket, "create_connection", deny_network)
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "untouched.db"))
    monkeypatch.setenv("ENABLE_AI_SCORING", "true")
    target = seed_demo(tmp_path / "demo.db")
    import os
    assert os.environ["DATABASE_PATH"] == str(tmp_path / "untouched.db")
    assert os.environ["ENABLE_AI_SCORING"] == "true"
    assert not (tmp_path / "untouched.db").exists()
    with sqlite3.connect(target) as conn:
        assert conn.execute("SELECT COUNT(*) FROM workflows").fetchone()[0] == 8
        assert conn.execute("SELECT COUNT(*) FROM discovery_records").fetchone()[0] == 8
        assert conn.execute("SELECT COUNT(*) FROM score_evidence").fetchone()[0] == 96
        assert conn.execute("SELECT COUNT(*) FROM rankings WHERE ranking_list='top_overall'").fetchone()[0] == 8
        assert conn.execute("SELECT COUNT(*) FROM workflows WHERE canonical_url NOT LIKE 'https://example.invalid/%'").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM workflows WHERE overall_score NOT BETWEEN 0 AND 10").fetchone()[0] == 0
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
    with pytest.raises(FileExistsError):
        seed_demo(target)
