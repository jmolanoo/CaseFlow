from unittest.mock import AsyncMock, patch
from app.schemas import ModelOption


def test_create_help_desk_wizard_requires_global_key_for_ai(client, auth_headers):
    # Cannot create desk with enable_ai=True without a configured Global API Key
    bad_resp = client.post("/api/desks/wizard", headers=auth_headers, json={
        "name": "Mesa Sin Global Key",
        "slug": "sin-global-key",
        "enable_ai": True,
    })
    assert bad_resp.status_code == 400
    assert "API Key Global" in bad_resp.json()["detail"]

    # Configure Global API Key first (mocked external provider check)
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "gemini",
                "Google Gemini",
                "gemini",
                "https://generativelanguage.googleapis.com/v1beta",
                32.0,
                "OK",
                [ModelOption(id="gemini-2.5-flash", name="Gemini 2.5 Flash", description="Google")],
            )
        ),
    ):
        assert client.post(
            "/api/ai/vault/connect",
            headers=auth_headers,
            json={"provider": "gemini", "api_key": "AIzaSyMockedGlobal123456", "model_name": "gemini-2.5-flash"},
        ).status_code == 200

    response = client.post("/api/desks/wizard", headers=auth_headers, json={
        "name": "Mesa Central TI Facultad",
        "slug": "ti-facultad",
        "description": "Atención de soporte técnico a docentes y estudiantes",
        "enable_ai": True,
        "categories": [
            {"name": "Hardware", "description": "Equipos de cómputo", "color": "#f43f5e", "icon": "Cpu"},
            {"name": "Software", "description": "Aplicaciones y sistemas", "color": "#71717a", "icon": "Layers"}
        ],
        "priorities": [
            {"name": "Normal", "level": 1, "color": "#71717a", "sla_response_hours": 12, "sla_resolution_hours": 48},
            {"name": "Urgente", "level": 2, "color": "#f43f5e", "sla_response_hours": 2, "sla_resolution_hours": 8}
        ]
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Mesa Central TI Facultad"
    assert data["slug"] == "ti-facultad"
    assert data["is_ai_enabled"] is True
    assert data["is_ai_active"] is True
    assert len(data["categories"]) == 2
    assert len(data["priorities"]) == 2


def test_create_help_desk_duplicate_slug(client, auth_headers):
    payload = {
        "name": "Mesa duplicada",
        "slug": "ti-facultad",
        "description": "Otra mesa",
        "enable_ai": False
    }
    client.post("/api/desks/wizard", headers=auth_headers, json=payload)
    response = client.post("/api/desks/wizard", headers=auth_headers, json=payload)
    assert response.status_code == 400
    assert "ya se encuentra en uso" in response.json()["detail"]


def test_list_my_help_desks(client, auth_headers):
    client.post("/api/desks/wizard", headers=auth_headers, json={
        "name": "Soporte Académico",
        "slug": "soporte-academico",
        "description": "Mesa de servicios",
        "enable_ai": False
    })
    response = client.get("/api/desks", headers=auth_headers)
    assert response.status_code == 200
    desks = response.json()
    assert len(desks) >= 1
    assert desks[0]["slug"] == "soporte-academico"
    assert desks[0]["role"] == "admin"


def test_get_help_desk_by_slug(client, auth_headers):
    client.post("/api/desks/wizard", headers=auth_headers, json={
        "name": "Help Desk Central",
        "slug": "central-help",
        "description": "Mesa central",
        "enable_ai": False
    })
    response = client.get("/api/desks/central-help", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Help Desk Central"
    assert len(data["categories"]) >= 1


def test_toggle_ai_help_desk_requires_key(client, auth_headers):
    client.post("/api/desks/wizard", headers=auth_headers, json={
        "name": "Help Desk AI Test",
        "slug": "ai-test-desk",
        "enable_ai": False
    })
    # Toggle to ON without API key -> MUST be rejected with 400
    bad_toggle = client.patch("/api/desks/ai-test-desk/ai-toggle", headers=auth_headers)
    assert bad_toggle.status_code == 400
    assert "API Key" in bad_toggle.json()["detail"]

    # Connect API key -> automatically turns AI ON
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "openai",
                "OpenAI",
                "openai_compat",
                "https://api.openai.com/v1",
                30.0,
                "OK",
                [ModelOption(id="gpt-4o-mini", name="GPT-4o Mini", description="OpenAI")],
            )
        ),
    ):
        conn = client.post(
            "/api/ai/vault/connect",
            headers=auth_headers,
            json={"provider": "openai", "api_key": "sk-proj-ValidKey123", "desk_slug": "ai-test-desk"},
        )
        assert conn.status_code == 200

    # Toggle to OFF
    response_off = client.patch("/api/desks/ai-test-desk/ai-toggle", headers=auth_headers)
    assert response_off.status_code == 200
    assert response_off.json()["is_ai_enabled"] is False
    assert response_off.json()["is_ai_active"] is False

    # Toggle back to ON now works because a key is configured
    response_on = client.patch("/api/desks/ai-test-desk/ai-toggle", headers=auth_headers)
    assert response_on.status_code == 200
    assert response_on.json()["is_ai_enabled"] is True
    assert response_on.json()["is_ai_active"] is True
