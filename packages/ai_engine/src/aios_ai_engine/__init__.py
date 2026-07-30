"""Provider-neutral model gateway contracts and policies."""

from importlib.metadata import version

from aios_ai_engine.cancellation import (
    CancellationReason,
    CancellationSource,
    CancellationToken,
)
from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)
from aios_ai_engine.errors import (
    ModelErrorCode,
    ModelGatewayError,
)
from aios_ai_engine.events import (
    EventSequenceValidator,
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    GenerationUsage,
    TokenDelta,
)
from aios_ai_engine.ports import ModelGateway, ModelProvider
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
    SamplingOptions,
)
from aios_ai_engine.resources import (
    AdmissionRequest,
    ResourceAdmissionController,
    ResourceLease,
    WorkloadClass,
)

__version__ = version("aios-ai-engine")

__all__ = [
    "AdmissionRequest",
    "CancellationReason",
    "CancellationSource",
    "CancellationToken",
    "ChatMessage",
    "EventSequenceValidator",
    "FinishReason",
    "GenerationCompleted",
    "GenerationEvent",
    "GenerationFailed",
    "GenerationLimits",
    "GenerationRequest",
    "GenerationStarted",
    "GenerationUsage",
    "MessageRole",
    "ModelCapability",
    "ModelDescriptor",
    "ModelErrorCode",
    "ModelGateway",
    "ModelGatewayError",
    "ModelProfileId",
    "ModelProvider",
    "ResourceAdmissionController",
    "ResourceLease",
    "SamplingOptions",
    "TokenDelta",
    "WorkloadClass",
    "__version__",
]
