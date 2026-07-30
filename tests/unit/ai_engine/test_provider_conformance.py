"""Run the reusable provider conformance suite against the scripted fake."""

import asyncio
from uuid import uuid4

from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)
from aios_ai_engine.events import GenerationUsage
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
)
from aios_ai_engine.testing import (
    Complete,
    EmitText,
    GenerationScript,
    ScriptedModelProvider,
)
from tests.conformance.ai_engine.provider import (
    ProviderConformanceCase,
    run_provider_conformance,
)


def test_scripted_provider_passes_shared_conformance() -> None:
    profile = ModelProfileId("balanced")
    capabilities = frozenset(
        {
            ModelCapability.CHAT,
            ModelCapability.STREAMING,
            ModelCapability.CANCELLATION,
        }
    )
    model_descriptor = ModelDescriptor(profile, capabilities, 4_096, 1_024)

    def factory() -> ProviderConformanceCase:
        script = GenerationScript(
            (
                EmitText("deterministic"),
                Complete(GenerationUsage(2, 1)),
            )
        )
        provider = ScriptedModelProvider(
            descriptors=(model_descriptor,),
            scripts={profile: (script,)},
        )
        request = GenerationRequest(
            uuid4(),
            profile,
            (ChatMessage(MessageRole.USER, "Hello"),),
            GenerationLimits(2_048, 512, 30.0),
        )
        return ProviderConformanceCase(provider, request, model_descriptor)

    asyncio.run(run_provider_conformance(factory))
