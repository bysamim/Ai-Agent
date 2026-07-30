"""Local model runtime adapters."""

from importlib.metadata import version

from aios_model_runtime.config import OllamaProfile, OllamaRuntimeConfig
from aios_model_runtime.ollama import OllamaModelProvider

__version__ = version("aios-model-runtime")

__all__ = [
    "OllamaModelProvider",
    "OllamaProfile",
    "OllamaRuntimeConfig",
    "__version__",
]
