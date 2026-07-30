"""Generate or verify the deterministic FastAPI OpenAPI snapshot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from aios_api.config import ApiSettings
from aios_api.main import create_app

SNAPSHOT_PATH = Path("docs/api/openapi.json")


def rendered_schema() -> str:
    """Return stable pretty-printed OpenAPI JSON."""
    schema = create_app(settings=ApiSettings(environment="test")).openapi()
    return f"{json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False)}\n"


def check_snapshot(path: Path = SNAPSHOT_PATH) -> bool:
    """Return whether the committed snapshot matches generated output."""
    return path.is_file() and path.read_text(encoding="utf-8") == rendered_schema()


def main() -> int:
    """Generate or check the OpenAPI snapshot."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    if arguments.check:
        if check_snapshot():
            print("OpenAPI snapshot is current")
            return 0
        print("OpenAPI snapshot is stale; run `uv run python -m scripts.quality.export_openapi`")
        return 1
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(rendered_schema(), encoding="utf-8")
    print(f"wrote {SNAPSHOT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
