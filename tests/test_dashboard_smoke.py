"""Exercise the real Streamlit script with a synthetic database, without a browser."""
from pathlib import Path
import socket

from streamlit.testing.v1 import AppTest
from demo.seed import seed_demo


def test_offline_dashboard(tmp_path, monkeypatch):
    target = seed_demo(tmp_path / "dashboard-demo.db")
    monkeypatch.setenv("DATABASE_PATH", str(target))
    monkeypatch.setenv("ENABLE_AI_SCORING", "false")
    monkeypatch.setenv("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
    attempted = []
    def deny_network(*args, **kwargs):
        attempted.append(True)
        raise AssertionError("Dashboard attempted a network connection")
    monkeypatch.setattr(socket.socket, "connect", deny_network)
    monkeypatch.setattr(socket.socket, "connect_ex", deny_network)
    monkeypatch.setattr(socket, "create_connection", deny_network)
    app = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
    at = AppTest.from_file(str(app), default_timeout=30).run()
    assert not at.exception, [str(e) for e in at.exception]
    nav = at.sidebar.radio[0]
    assert len(nav.options) == 8
    assert not at.text_input
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Discovered"] == "8"
    assert metrics["Analyzed"] == "8"
    for name in nav.options:
        at.sidebar.radio[0].set_value(name).run()
        assert not at.exception, (name, [str(e) for e in at.exception])
    at.sidebar.radio[0].set_value("Workflow Explorer").run()
    search = next(w for w in at.text_input if w.label == "Search Keyword / Integration")
    search.set_value("Library Question Router").run()
    assert not at.exception, [str(e) for e in at.exception]
    assert not attempted
