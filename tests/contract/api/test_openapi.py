"""OpenAPI contract tests for the initial public API."""

from aios_api.config import ApiSettings
from aios_api.main import create_app


def test_openapi_declares_versioned_health_contracts() -> None:
    application = create_app(settings=ApiSettings(environment="test"))
    schema = application.openapi()

    assert schema["info"] == {
        "title": "AI-OS API",
        "summary": "Local-first AI operating system API",
        "version": "0.1.0",
    }
    assert schema["paths"]["/api/v1/health/live"]["get"]["operationId"] == "get_liveness"
    readiness = schema["paths"]["/api/v1/health/ready"]["get"]
    assert readiness["operationId"] == "get_readiness"
    assert {"200", "503"}.issubset(readiness["responses"])
    assert "HealthResponse" in schema["components"]["schemas"]
    assert "ReadinessUnavailableResponse" in schema["components"]["schemas"]
