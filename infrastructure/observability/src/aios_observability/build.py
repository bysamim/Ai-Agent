"""Safe build and runtime metadata."""

import platform
import re
from dataclasses import asdict, dataclass
from os import environ

from aios_observability.events import validate_name

_REVISION_PATTERN = re.compile(r"^[0-9a-f]{7,64}$")


@dataclass(frozen=True, slots=True)
class BuildMetadata:
    """Allowlisted build identity without host or user information."""

    service: str
    version: str
    python_version: str
    operating_system: str
    architecture: str
    revision: str | None = None

    @classmethod
    def collect(
        cls,
        *,
        service: str,
        version: str,
        revision: str | None = None,
    ) -> "BuildMetadata":
        """Collect stable non-sensitive runtime fields."""
        validate_name(service, "service")
        if revision is not None and not _REVISION_PATTERN.fullmatch(revision):
            raise ValueError("revision must be lowercase hexadecimal")
        return cls(
            service=service,
            version=version,
            python_version=platform.python_version(),
            operating_system=platform.system(),
            architecture=platform.machine(),
            revision=revision,
        )

    @classmethod
    def collect_from_environment(
        cls,
        *,
        service: str,
        version: str,
    ) -> "BuildMetadata":
        """Collect metadata with an optional validated build revision."""
        return cls.collect(
            service=service,
            version=version,
            revision=environ.get("AIOS_BUILD_REVISION"),
        )

    def as_dict(self) -> dict[str, str]:
        """Return populated allowlisted fields."""
        return {key: value for key, value in asdict(self).items() if value is not None}
