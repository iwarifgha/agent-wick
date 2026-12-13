from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api import routes
from app.mcp.connection import mcp_manager


class FakeMCPClient:

    async def list_tools(self):
        return SimpleNamespace(
            tools=[
                SimpleNamespace(
                    name="calculator",
                    description="Perform mathematical calculations.",
                ),
                SimpleNamespace(
                    name="create_note",
                    description="Save a note.",
                ),
            ]
        )


@pytest.fixture
def client(monkeypatch):
    # Shared by every test: don't connect to a real MCP server
    # when the app starts up or shuts down.
    monkeypatch.setattr(mcp_manager, "connect", AsyncMock())
    monkeypatch.setattr(mcp_manager, "disconnect", AsyncMock())

    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client):
    # ARRANGE
    # Nothing extra needed. The fixture already handled startup.

    # ACT
    response = client.get("/health")

    # ASSERT
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "AgentWick",
    }


def test_get_available_tools(client, monkeypatch):
    # ARRANGE
    # This route reads tools from the MCP client, so give it a fake one.
    fake_mcp_client = FakeMCPClient()
    monkeypatch.setattr(mcp_manager, "get_client", lambda: fake_mcp_client)

    # ACT
    response = client.get("/api/v1/tools")

    # ASSERT
    assert response.status_code == 200

    tools = response.json()
    assert len(tools) == 2
    assert tools[0]["name"] == "calculator"
    assert tools[1]["name"] == "create_note"


def test_chat_endpoint(client, monkeypatch):
    # ARRANGE
    # This route calls the AI agent, so replace it with a fixed reply.
    fake_mcp_client = FakeMCPClient()
    monkeypatch.setattr(mcp_manager, "get_client", lambda: fake_mcp_client)
    
    # And replace the AI agent with a fixed reply.
    monkeypatch.setattr(
        routes.agent,
        "run",
        AsyncMock(return_value="The answer is 10000."),
    )

    # ACT
    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": "pytest_session",
            "message": "Calculate 100 multiplied by 100.",
        },
    )

    # ASSERT
    assert response.status_code == 200

    data = response.json()
    assert data["session_id"] == "pytest_session"
    assert data["response"] == "The answer is 10000."


def test_chat_rejects_invalid_request(client):
    # ARRANGE
    # Nothing extra needed. FastAPI rejects the input before the
    # route runs, so the agent is never called.

    # ACT
    response = client.post(
        "/api/v1/chat",
        json={"session_id": "", "message": ""},
    )

    # ASSERT
    assert response.status_code == 422
