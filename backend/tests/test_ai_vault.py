from unittest.mock import AsyncMock, patch
from app.schemas import ModelOption


def test_get_vault_status_empty(client, auth_headers):
    response = client.get("/api/ai/vault/status", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["is_connected"] is False
    assert data["provider"] is None


def test_fake_demo_keys_are_rejected(client, auth_headers):
    for bad_key in ("test-mock-key-for-unit-test", "demo-fake-key-123"):
        resp = client.post(
            "/api/ai/vault/discover",
            headers=auth_headers,
            json={"provider": "auto", "api_key": bad_key},
        )
        assert resp.status_code == 400
        test_resp = client.post(
            "/api/ai/vault/test",
            headers=auth_headers,
            json={"provider": "gemini", "api_key": bad_key},
        )
        assert test_resp.status_code == 400


def test_ai_test_and_connect_with_validated_provider(client, auth_headers):
    fake_models = [
        ModelOption(id="gemini-2.0-flash", name="Gemini 2.0 Flash", description="Google Gemini"),
    ]
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "gemini",
                "Google Gemini",
                "gemini",
                "https://generativelanguage.googleapis.com/v1beta",
                42.5,
                "Conectado a Google Gemini (1 modelos)",
                fake_models,
            )
        ),
    ):
        response = client.post(
            "/api/ai/vault/test",
            headers=auth_headers,
            json={
                "provider": "gemini",
                "api_key": "AIzaSyValidMockedKeyForUnitTest",
                "model_name": "gemini-2.0-flash",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["provider"] == "gemini"
        assert data["latency_ms"] > 0
        assert len(data["models"]) == 1

        conn = client.post(
            "/api/ai/vault/connect",
            headers=auth_headers,
            json={
                "provider": "gemini",
                "api_key": "AIzaSyValidMockedKeyForUnitTest",
                "model_name": "gemini-2.0-flash",
            },
        )
        assert conn.status_code == 200
        assert conn.json()["success"] is True

    # Verify status shows connected
    status_resp = client.get("/api/ai/vault/status", headers=auth_headers)
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["is_connected"] is True
    assert status_data["provider"] == "gemini"
    assert status_data["model_name"] == "gemini-2.0-flash"


def test_disconnect_ai_key(client, auth_headers):
    fake_models = [ModelOption(id="gpt-4o-mini", name="GPT-4o Mini", description="OpenAI")]
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "openai",
                "OpenAI",
                "openai_compat",
                "https://api.openai.com/v1",
                38.0,
                "Conectado a OpenAI (1 modelos)",
                fake_models,
            )
        ),
    ):
        conn = client.post(
            "/api/ai/vault/connect",
            headers=auth_headers,
            json={
                "provider": "openai",
                "api_key": "sk-proj-valid-mocked-secret-key",
                "model_name": "gpt-4o-mini",
            },
        )
        assert conn.status_code == 200

    disconn_resp = client.delete("/api/ai/vault/disconnect", headers=auth_headers)
    assert disconn_resp.status_code == 200

    status_resp = client.get("/api/ai/vault/status", headers=auth_headers)
    assert status_resp.json()["is_connected"] is False
