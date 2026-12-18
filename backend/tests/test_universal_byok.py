from unittest.mock import AsyncMock, patch
from app.schemas import ModelOption


def test_universal_byok_discover_global_and_clone_to_desks(client, auth_headers):
    # 1. Auto-discover an OpenRouter-style key (mocked network)
    fake_models = [
        ModelOption(id="meta-llama/llama-3.3-70b-instruct", name="Llama 3.3 70B", description="OpenRouter"),
        ModelOption(id="anthropic/claude-3.7-sonnet", name="Claude 3.7 Sonnet", description="OpenRouter"),
    ]
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "openrouter",
                "OpenRouter",
                "openai_compat",
                "https://openrouter.ai/api/v1",
                85.2,
                "Conectado a OpenRouter (2 modelos)",
                fake_models,
            )
        ),
    ):
        disc = client.post(
            "/api/ai/vault/discover",
            json={"api_key": "sk-or-v1-mocked-openrouter-key-123456", "provider": "auto"},
            headers=auth_headers,
        )
        assert disc.status_code == 200
        d = disc.json()
        assert d["provider"] == "openrouter"
        assert d["provider_label"] == "OpenRouter"
        assert len(d["models"]) == 2

        # 2. Save as Global BYOK (no desk_slug)
        conn = client.post(
            "/api/ai/vault/connect",
            json={
                "provider": "auto",
                "api_key": "sk-or-v1-mocked-openrouter-key-123456",
                "model_name": "meta-llama/llama-3.3-70b-instruct",
            },
            headers=auth_headers,
        )
        assert conn.status_code == 200
        assert conn.json()["provider"] == "openrouter"

    # 3. Verify global vault status shows OpenRouter
    st = client.get("/api/ai/vault/status", headers=auth_headers)
    assert st.status_code == 200
    assert st.json()["is_connected"] is True
    assert st.json()["provider"] == "openrouter"
    assert st.json()["model_name"] == "meta-llama/llama-3.3-70b-instruct"

    # 4. Create two desks; clone global key to Desk 1 only; Desk 2 remains independent
    client.post("/api/desks/wizard", json={"name": "Mesa A", "slug": "mesa-a", "enable_ai": False}, headers=auth_headers)
    client.post("/api/desks/wizard", json={"name": "Mesa B", "slug": "mesa-b", "enable_ai": False}, headers=auth_headers)

    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "openrouter",
                "OpenRouter",
                "openai_compat",
                "https://openrouter.ai/api/v1",
                50.0,
                "OK",
                fake_models,
            )
        ),
    ):
        cloned = client.post(
            "/api/ai/vault/use-global",
            json={"desk_slug": "mesa-a"},
            headers=auth_headers,
        )
        assert cloned.status_code == 200
        assert cloned.json()["provider"] == "openrouter"

    assert client.get("/api/ai/vault/status?desk_slug=mesa-a", headers=auth_headers).json()["is_connected"] is True
    assert client.get("/api/ai/vault/status?desk_slug=mesa-b", headers=auth_headers).json()["is_connected"] is False

    # 5. Update model on Mesa A independently without affecting global vault
    upd = client.patch(
        "/api/ai/vault/model",
        json={"desk_slug": "mesa-a", "model_name": "anthropic/claude-3.7-sonnet"},
        headers=auth_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["model_name"] == "anthropic/claude-3.7-sonnet"
    assert client.get("/api/ai/vault/status", headers=auth_headers).json()["model_name"] == "meta-llama/llama-3.3-70b-instruct"
