"""Deterministic repository candidate-file policy checks."""

from __future__ import annotations

import ast
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*]\(([^)]+)\)")
MARKDOWN_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
SECRET_RULES = {
    "private key": re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b"),
    "OpenAI-style key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
}
LOCKFILES = ("uv.lock", "pnpm-lock.yaml")
ACTION_REFERENCE = re.compile(
    r"^\s*-\s*uses:\s*[^@\s]+@([0-9a-f]{40})(?:\s+#.*)?$",
    re.MULTILINE,
)
UNPINNED_ACTION_REFERENCE = re.compile(
    r"^\s*-\s*uses:\s*[^@\s]+@([^\s#]+)",
    re.MULTILINE,
)


@dataclass(frozen=True, slots=True)
class Violation:
    """One safe policy failure without matched secret content."""

    path: str
    rule: str
    detail: str

    def render(self) -> str:
        """Return a stable safe diagnostic."""
        return f"{self.path}: {self.rule}: {self.detail}"


def tracked_files(repository_root: Path) -> tuple[Path, ...]:
    """Return tracked and new non-ignored files relative to the repository."""
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=repository_root,
        check=True,
        capture_output=True,
    )
    return tuple(Path(value.decode("utf-8")) for value in result.stdout.split(b"\0") if value)


def markdown_slug(value: str) -> str:
    """Approximate GitHub's stable heading slug for local link checks."""
    without_markup = re.sub(r"[`*_~]", "", value).strip().lower()
    without_punctuation = re.sub(r"[^\w\s-]", "", without_markup)
    return re.sub(r"[\s-]+", "-", without_punctuation).strip("-")


def markdown_anchors(content: str) -> set[str]:
    """Return unique heading anchors including duplicate suffixes."""
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for line in content.splitlines():
        match = MARKDOWN_HEADING.match(line)
        if match is None:
            continue
        base = markdown_slug(match.group(1))
        count = counts.get(base, 0)
        counts[base] = count + 1
        anchors.add(base if count == 0 else f"{base}-{count}")
    return anchors


def _link_target(raw_target: str) -> tuple[str, str | None]:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0]
    decoded = unquote(target)
    path, separator, anchor = decoded.partition("#")
    return path, anchor if separator else None


def check_markdown_links(
    repository_root: Path,
    files: tuple[Path, ...],
) -> list[Violation]:
    """Validate relative Markdown files and anchors."""
    tracked = {path.as_posix() for path in files}
    violations: list[Violation] = []
    for relative_path in files:
        if relative_path.suffix.lower() != ".md":
            continue
        content = (repository_root / relative_path).read_text(encoding="utf-8")
        for raw_target in MARKDOWN_LINK.findall(content):
            path_part, anchor = _link_target(raw_target)
            if re.match(r"^[a-z][a-z0-9+.-]*:", path_part, re.IGNORECASE):
                continue
            target = (
                relative_path
                if not path_part
                else Path((relative_path.parent / path_part).as_posix())
            )
            normalized = Path(str(target).replace("\\", "/"))
            absolute_target = (repository_root / normalized).resolve()
            try:
                tracked_target = absolute_target.relative_to(repository_root.resolve())
            except ValueError:
                violations.append(
                    Violation(relative_path.as_posix(), "docs link", "target escapes repository")
                )
                continue
            target_key = tracked_target.as_posix()
            if absolute_target.is_dir():
                if not any(item.startswith(f"{target_key}/") for item in tracked):
                    violations.append(
                        Violation(relative_path.as_posix(), "docs link", f"missing {target_key}")
                    )
                continue
            if target_key not in tracked:
                violations.append(
                    Violation(relative_path.as_posix(), "docs link", f"missing {target_key}")
                )
                continue
            if anchor:
                target_content = absolute_target.read_text(encoding="utf-8")
                if anchor not in markdown_anchors(target_content):
                    violations.append(
                        Violation(
                            relative_path.as_posix(),
                            "docs anchor",
                            f"missing #{anchor} in {target_key}",
                        )
                    )
    return violations


def check_secrets(repository_root: Path, files: tuple[Path, ...]) -> list[Violation]:
    """Find high-confidence credential signatures without echoing values."""
    violations: list[Violation] = []
    for relative_path in files:
        try:
            content = (repository_root / relative_path).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for rule, pattern in SECRET_RULES.items():
            if pattern.search(content):
                violations.append(
                    Violation(relative_path.as_posix(), "secret scan", f"matched {rule}")
                )
    return violations


def _import_roots(content: str) -> set[str]:
    tree = ast.parse(content)
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.partition(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.partition(".")[0])
    return roots


def check_architecture(repository_root: Path, files: tuple[Path, ...]) -> list[Violation]:
    """Enforce principal Python dependency-direction boundaries."""
    violations: list[Violation] = []
    for relative_path in files:
        path = relative_path.as_posix()
        if relative_path.suffix != ".py":
            continue
        banned: set[str] = set()
        if path.startswith("packages/core/"):
            banned = {"aios_api", "aios_database", "aios_observability", "aios_worker"}
        elif path.startswith("packages/ai_engine/"):
            banned = {"aios_api", "aios_database", "aios_observability", "aios_worker"}
        elif path.startswith("infrastructure/"):
            banned = {"aios_api", "aios_worker"}
        elif path.startswith("apps/api/"):
            banned = {"aios_worker"}
        elif path.startswith("apps/worker/"):
            banned = {"aios_api"}
        if not banned:
            continue
        imports = _import_roots((repository_root / relative_path).read_text(encoding="utf-8"))
        for dependency in sorted(imports & banned):
            violations.append(Violation(path, "architecture", f"forbidden import {dependency}"))
    return violations


def check_foundation_files(
    repository_root: Path,
    files: tuple[Path, ...],
) -> list[Violation]:
    """Check lockfiles and immutable container image policy."""
    tracked = {path.as_posix() for path in files}
    violations = [
        Violation(lockfile, "lockfile", "required tracked lockfile is missing")
        for lockfile in LOCKFILES
        if lockfile not in tracked
    ]
    compose_path = Path("deployment/database/compose.yaml")
    if compose_path.as_posix() in tracked:
        compose = (repository_root / compose_path).read_text(encoding="utf-8")
        if "@sha256:" not in compose:
            violations.append(
                Violation(compose_path.as_posix(), "container", "image digest is missing")
            )
    return violations


def check_workflows(repository_root: Path, files: tuple[Path, ...]) -> list[Violation]:
    """Check least-privilege workflow structure and immutable actions."""
    violations: list[Violation] = []
    for relative_path in files:
        path = relative_path.as_posix()
        if not path.startswith(".github/workflows/") or relative_path.suffix not in {
            ".yml",
            ".yaml",
        }:
            continue
        content = (repository_root / relative_path).read_text(encoding="utf-8")
        references = UNPINNED_ACTION_REFERENCE.findall(content)
        pinned = ACTION_REFERENCE.findall(content)
        if len(references) != len(pinned):
            violations.append(Violation(path, "workflow", "actions must use full commit SHAs"))
        for required in (
            "permissions:\n  contents: read",
            "timeout-minutes:",
            "persist-credentials: false",
        ):
            if required not in content:
                violations.append(Violation(path, "workflow", f"missing {required.split(':')[0]}"))
    return violations


def run_checks(repository_root: Path, files: tuple[Path, ...]) -> list[Violation]:
    """Run every deterministic candidate-file policy."""
    return [
        *check_foundation_files(repository_root, files),
        *check_markdown_links(repository_root, files),
        *check_secrets(repository_root, files),
        *check_architecture(repository_root, files),
        *check_workflows(repository_root, files),
    ]


def main() -> int:
    """Run checks from the current repository and print safe diagnostics."""
    repository_root = Path.cwd().resolve()
    violations = run_checks(repository_root, tracked_files(repository_root))
    if violations:
        for violation in violations:
            print(violation.render())
        print(f"repository policy failed with {len(violations)} violation(s)")
        return 1
    print("repository policy checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
