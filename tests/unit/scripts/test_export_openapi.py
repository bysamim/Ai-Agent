"""Tests for deterministic OpenAPI drift detection."""

import json
from pathlib import Path

from scripts.quality.export_openapi import check_snapshot, rendered_schema


def test_rendered_openapi_is_deterministic_json() -> None:
    first = rendered_schema()
    second = rendered_schema()

    assert first == second
    assert json.loads(first)["openapi"] == "3.1.0"
    assert first.endswith("\n")


def test_snapshot_check_detects_current_missing_and_stale(tmp_path: Path) -> None:
    snapshot = tmp_path / "openapi.json"

    assert check_snapshot(snapshot) is False
    snapshot.write_text("{}\n", encoding="utf-8")
    assert check_snapshot(snapshot) is False
    snapshot.write_text(rendered_schema(), encoding="utf-8")
    assert check_snapshot(snapshot) is True
