"""Tests for RAG SQL tool safety."""

from unittest.mock import MagicMock

from rag.tools.sql_tool import execute_safe_query


def test_rejects_insert():
    """SQL tool should reject INSERT statements."""
    db = MagicMock()
    result = execute_safe_query(db, "INSERT INTO pokemon VALUES (1, 'test')")
    assert result[0]["error"] == "Only SELECT queries are allowed"


def test_rejects_drop():
    """SQL tool should reject DROP statements."""
    db = MagicMock()
    result = execute_safe_query(db, "DROP TABLE pokemon")
    assert result[0]["error"] == "Only SELECT queries are allowed"


def test_rejects_delete():
    """SQL tool should reject DELETE statements."""
    db = MagicMock()
    result = execute_safe_query(db, "DELETE FROM pokemon")
    assert result[0]["error"] == "Only SELECT queries are allowed"


def test_rejects_update_in_select():
    """SQL tool should reject UPDATE hidden in complex queries."""
    db = MagicMock()
    result = execute_safe_query(db, "SELECT 1; UPDATE pokemon SET name='hacked'")
    assert "error" in result[0]
