"""Health check, error handling, request logging and CORS."""

import asyncio
import logging

import pytest
from fastapi.testclient import TestClient

from app.main import CORS_ORIGINS, app
from app.middleware.error_handling import ErrorHandlingMiddleware
from app.routes.todo import get_todo_service

REQUEST_LOGGER = "app.middleware.request_logging"
ERROR_LOGGER = "app.middleware.error_handling"


def messages(caplog: pytest.LogCaptureFixture, logger: str) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.name == logger]


def test_health(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unexpected_error_returns_json_500(
    client: TestClient, caplog: pytest.LogCaptureFixture
):
    def broken_service():
        raise RuntimeError("secret detail")

    # The client fixture clears the overrides.
    app.dependency_overrides[get_todo_service] = broken_service
    caplog.set_level(logging.INFO)

    response = client.get("/todo", headers={"Origin": CORS_ORIGINS[0]})

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    # Without this header, browsers hide the error response from the frontend.
    assert response.headers["access-control-allow-origin"] == CORS_ORIGINS[0]
    assert messages(caplog, ERROR_LOGGER) == ["Unhandled error on GET /todo"]
    [request_message] = messages(caplog, REQUEST_LOGGER)
    assert request_message.startswith("GET /todo 500 ")


def test_error_after_response_started_is_reraised():
    sent = []

    async def failing_app(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        raise RuntimeError("too late")

    async def receive():
        return {"type": "http.request"}

    async def send(message):
        sent.append(message)

    scope = {"type": "http", "method": "GET", "path": "/"}
    middleware = ErrorHandlingMiddleware(failing_app)

    with pytest.raises(RuntimeError, match="too late"):
        asyncio.run(middleware(scope, receive, send))

    # No second response was sent.
    assert [message["type"] for message in sent] == ["http.response.start"]


def test_requests_are_logged(client: TestClient, caplog: pytest.LogCaptureFixture):
    caplog.set_level(logging.INFO)

    client.get("/health")
    client.get("/todo/1")

    health, missing = messages(caplog, REQUEST_LOGGER)
    assert health.startswith("GET /health 200 ")
    assert missing.startswith("GET /todo/1 404 ")


def test_newline_in_url_cannot_forge_log_lines(
    client: TestClient, caplog: pytest.LogCaptureFixture
):
    caplog.set_level(logging.INFO)

    client.get("/missing%0Aforged")

    [message] = messages(caplog, REQUEST_LOGGER)
    assert message.startswith("GET /missing%0Aforged 404 ")


@pytest.mark.parametrize("method", ["GET", "POST", "PATCH"])
def test_cors_allows_configured_origin(client: TestClient, method: str):
    response = client.options(
        "/todo",
        headers={
            "Origin": CORS_ORIGINS[0],
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "Content-Type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == CORS_ORIGINS[0]


def test_cors_rejects_unknown_origin(client: TestClient):
    response = client.get("/health", headers={"Origin": "https://unknown.example"})

    assert "access-control-allow-origin" not in response.headers
