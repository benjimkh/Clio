"""Tests for external vault access log."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.integrations import external_access_log as log_mod


@pytest.fixture
def isolated_log(tmp_path, monkeypatch):
    path = tmp_path / "external_access.jsonl"
    monkeypatch.setattr(log_mod, "ACCESS_LOG", path)
    return path


def test_log_and_read_intake_filter(isolated_log: Path):
    log_mod.log_external_access(
        agent="filmnet-intake",
        endpoint="search",
        query="SSO Done benyamin",
        team="Mobile",
        result_count=8,
        ok=True,
        client_host="127.0.0.1",
    )
    log_mod.log_external_access(
        agent="dashboard",
        endpoint="search",
        query="JIRA",
        result_count=3,
        ok=True,
    )
    rows = log_mod.read_external_access_log(limit=10, agent="intake")
    assert len(rows) == 1
    assert rows[0]["agent"] == "filmnet-intake"
    assert rows[0]["query"] == "SSO Done benyamin"
    assert rows[0]["result_count"] == 8


def test_intake_access_summary_recent(isolated_log: Path):
    log_mod.log_external_access(
        agent="filmnet-intake",
        endpoint="search",
        query="task for benyamin",
        result_count=5,
        ok=True,
    )
    summary = log_mod.intake_access_summary(within_minutes=60)
    assert summary["connected"] is True
    assert summary["requests_recent"] >= 1
    assert summary["last_at"]


def test_resolve_external_agent_prefers_query():
    assert log_mod.resolve_external_agent(
        query_agent="filmnet-intake",
        header_agent="panel",
    ) == "filmnet-intake"
    assert log_mod.resolve_external_agent(
        query_agent=None,
        header_agent="filmnet-intake",
    ) == "filmnet-intake"
    assert log_mod.resolve_external_agent(query_agent=None, header_agent=None) == "dashboard"
