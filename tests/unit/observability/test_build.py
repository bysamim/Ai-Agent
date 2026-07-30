"""Tests for safe build metadata."""

import pytest

from aios_observability.build import BuildMetadata


def test_build_metadata_is_allowlisted() -> None:
    metadata = BuildMetadata.collect(
        service="aios-api",
        version="0.1.0",
        revision="abcdef1",
    )

    assert metadata.as_dict() == {
        "service": "aios-api",
        "version": "0.1.0",
        "python_version": metadata.python_version,
        "operating_system": metadata.operating_system,
        "architecture": metadata.architecture,
        "revision": "abcdef1",
    }
    assert not {"hostname", "username", "path", "branch"} & metadata.as_dict().keys()


def test_build_metadata_omits_revision_and_rejects_unsafe_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("AIOS_BUILD_REVISION", raising=False)
    metadata = BuildMetadata.collect_from_environment(
        service="aios-worker",
        version="0.1.0",
    )

    assert "revision" not in metadata.as_dict()
    monkeypatch.setenv("AIOS_BUILD_REVISION", "1234567")
    assert (
        BuildMetadata.collect_from_environment(
            service="aios-worker",
            version="0.1.0",
        ).revision
        == "1234567"
    )
    with pytest.raises(ValueError, match="lowercase hexadecimal"):
        BuildMetadata.collect(service="aios-worker", version="0.1.0", revision="../main")
