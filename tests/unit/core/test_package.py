"""Smoke tests for the core package boundary."""

import aios_core


def test_core_package_is_importable() -> None:
    """The workspace installs the core package through its public module."""
    assert aios_core.__version__ == "0.1.0"
