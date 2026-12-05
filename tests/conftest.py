"""
Pytest Fixtures and Mock Data for n8n Workflow Intelligence & Ranking System.
"""

import pytest
import tempfile
import os
from pathlib import Path
from database.db import init_db, get_connection

@pytest.fixture
def test_db(monkeypatch):
    """Create a temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    monkeypatch.setenv("DATABASE_PATH", db_path)
    init_db(db_path=db_path)
    
    yield db_path
    
    try:
        os.remove(db_path)
    except Exception:
        pass


from demo.fixtures import spreadsheet_example, rag_example


@pytest.fixture
def sample_excel_postgres_workflow():
    return spreadsheet_example()


@pytest.fixture
def sample_ai_rag_workflow():
    return rag_example()
