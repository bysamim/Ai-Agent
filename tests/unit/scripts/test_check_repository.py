"""Tests for deterministic repository policy checks."""

from pathlib import Path

from scripts.quality.check_repository import (
    Violation,
    check_architecture,
    check_foundation_files,
    check_markdown_links,
    check_secrets,
    check_workflows,
    markdown_anchors,
    markdown_slug,
    run_checks,
)


def write(root: Path, relative_path: str, content: str) -> Path:
    """Create one fixture file and return its relative path."""
    relative = Path(relative_path)
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return relative


def test_markdown_links_validate_files_directories_and_anchors(tmp_path: Path) -> None:
    readme = write(
        tmp_path,
        "README.md",
        "[guide](docs/guide.md#repeated-heading) "
        "[directory](docs/) [external](https://example.com)",
    )
    guide = write(
        tmp_path,
        "docs/guide.md",
        "# Repeated Heading\n## Repeated Heading\n",
    )

    assert check_markdown_links(tmp_path, (readme, guide)) == []
    assert markdown_slug("Hello, `World`!") == "hello-world"
    assert markdown_anchors((tmp_path / guide).read_text()) == {
        "repeated-heading",
        "repeated-heading-1",
    }


def test_markdown_links_report_missing_escape_and_anchor(tmp_path: Path) -> None:
    readme = write(
        tmp_path,
        "README.md",
        "[missing](missing.md) [escape](../outside.md) [anchor](guide.md#missing)",
    )
    guide = write(tmp_path, "guide.md", "# Present\n")

    violations = check_markdown_links(tmp_path, (readme, guide))

    assert [violation.rule for violation in violations] == [
        "docs link",
        "docs link",
        "docs anchor",
    ]


def test_secret_scan_reports_rule_without_matched_value(tmp_path: Path) -> None:
    private_value = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"
    source = write(tmp_path, "source.txt", f"credential={private_value}\n")

    violations = check_secrets(tmp_path, (source,))

    assert violations == [Violation("source.txt", "secret scan", "matched GitHub token")]
    assert private_value not in violations[0].render()


def test_secret_scan_skips_binary_files(tmp_path: Path) -> None:
    binary = Path("asset.bin")
    (tmp_path / binary).write_bytes(b"\xff\xfe\x00")

    assert check_secrets(tmp_path, (binary,)) == []


def test_architecture_reports_inward_imports(tmp_path: Path) -> None:
    core = write(
        tmp_path,
        "packages/core/src/example.py",
        "import aios_database\nfrom aios_api.main import create_app\n",
    )
    infrastructure = write(
        tmp_path,
        "infrastructure/example.py",
        "from aios_worker.runtime import WorkerRuntime\n",
    )
    ai_engine = write(
        tmp_path,
        "packages/ai_engine/src/example.py",
        "from aios_api.main import create_app\n",
    )
    safe = write(tmp_path, "apps/api/src/example.py", "import aios_database\n")

    violations = check_architecture(tmp_path, (core, infrastructure, ai_engine, safe))

    assert [(item.path, item.detail) for item in violations] == [
        ("packages/core/src/example.py", "forbidden import aios_api"),
        ("packages/core/src/example.py", "forbidden import aios_database"),
        ("infrastructure/example.py", "forbidden import aios_worker"),
        ("packages/ai_engine/src/example.py", "forbidden import aios_api"),
    ]


def test_foundation_checks_locks_and_container_digest(tmp_path: Path) -> None:
    compose = write(tmp_path, "deployment/database/compose.yaml", "image: postgres:17\n")

    violations = check_foundation_files(tmp_path, (compose,))

    assert [item.rule for item in violations] == ["lockfile", "lockfile", "container"]


def test_run_checks_aggregates_clean_repository(tmp_path: Path) -> None:
    files = (
        write(tmp_path, "README.md", "# Project\n"),
        write(tmp_path, "uv.lock", "version = 1\n"),
        write(tmp_path, "pnpm-lock.yaml", "lockfileVersion: '9.0'\n"),
        write(
            tmp_path,
            "deployment/database/compose.yaml",
            "image: postgres:17@sha256:abc\n",
        ),
    )

    assert run_checks(tmp_path, files) == []


def test_workflow_requires_pins_permissions_timeouts_and_safe_checkout(
    tmp_path: Path,
) -> None:
    unsafe = write(
        tmp_path,
        ".github/workflows/unsafe.yml",
        "jobs:\n  test:\n    steps:\n      - uses: actions/checkout@v6\n",
    )

    violations = check_workflows(tmp_path, (unsafe,))

    assert [item.detail for item in violations] == [
        "actions must use full commit SHAs",
        "missing permissions",
        "missing timeout-minutes",
        "missing persist-credentials",
    ]


def test_workflow_accepts_hardened_structure(tmp_path: Path) -> None:
    safe = write(
        tmp_path,
        ".github/workflows/safe.yml",
        "permissions:\n  contents: read\n"
        "jobs:\n  test:\n    timeout-minutes: 5\n    steps:\n"
        "      - uses: actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd\n"
        "        with:\n          persist-credentials: false\n",
    )

    assert check_workflows(tmp_path, (safe,)) == []
