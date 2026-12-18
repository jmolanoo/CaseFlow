import json
from unittest.mock import AsyncMock, patch
from app.schemas import ModelOption


def test_context_and_retrospective_ingest_requires_real_key(client, auth_headers):
    # 1. Create Desk in manual mode
    desk_payload = {
        "name": "Mesa Central de Operaciones",
        "slug": "mesa-central-ops",
        "description": "Prueba de ingesta y contexto vivo",
        "enable_ai": False,
    }
    res = client.post("/api/desks/wizard", json=desk_payload, headers=auth_headers)
    assert res.status_code == 201

    # 2. Get initial context
    ctx_res = client.get("/api/desks/mesa-central-ops/context", headers=auth_headers)
    assert ctx_res.status_code == 200
    assert ctx_res.json()["version"] >= 1

    # 3. Create ticket in this desk
    t_res = client.post(
        "/api/desks/mesa-central-ops/tickets",
        json={"title": "Error 500 en portal de notas", "description": "Falla general al cargar actas finales de calificaciones."},
        headers=auth_headers,
    )
    assert t_res.status_code == 201

    # 4. Calling /context/ingest or /ai/refine-ticket WITHOUT API Key must fail with 400
    ingest_no_key = client.post(
        "/api/desks/mesa-central-ops/context/ingest",
        json={"guidelines": "Directriz"},
        headers=auth_headers,
    )
    assert ingest_no_key.status_code == 400
    assert "API Key" in ingest_no_key.json()["detail"]

    refine_no_key = client.post(
        "/api/desks/mesa-central-ops/ai/refine-ticket",
        json={"description": "No funciona la conexion a internet ni la VPN en el edificio central"},
        headers=auth_headers,
    )
    assert refine_no_key.status_code == 400
    assert "API Key" in refine_no_key.json()["detail"]

    # 5. Connect real BYOK key (mocked provider probe)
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
            json={"provider": "openai", "api_key": "sk-proj-ValidMock123", "model_name": "gpt-4o-mini", "desk_slug": "mesa-central-ops"},
            headers=auth_headers,
        )
        assert conn.status_code == 200

    # 6. Run Retrospective Ingestion with mocked real LLM output
    synthesized_md = (
        "# Memoria Organizacional\n"
        "- Horario prioritario: 8am a 6pm.\n"
        "- Incidencia histórica [CASE-001]: Error 500 en portal de notas.\n"
    )
    with patch("app.routers.ai_context.generate_llm_completion", new=AsyncMock(return_value=synthesized_md)):
        ingest_res = client.post(
            "/api/desks/mesa-central-ops/context/ingest",
            json={"guidelines": "Horario prioritario: 8am a 6pm. Todo caso de actas de notas se escala a Vicerrectoría Académica."},
            headers=auth_headers,
        )
    assert ingest_res.status_code == 200
    ingest_data = ingest_res.json()
    assert ingest_data["success"] is True
    assert ingest_data["processed_tickets"] >= 1
    assert ingest_data["version"] >= 2

    updated_ctx = client.get("/api/desks/mesa-central-ops/context", headers=auth_headers).json()
    assert "Horario prioritario" in updated_ctx["content"]
    assert "Error 500" in updated_ctx["content"]

    # 7. Test AI Ticket Refinement with mocked real LLM JSON response
    refine_llm_json = json.dumps({
        "suggested_title": "Falla de conectividad WiFi y VPN en edificio central",
        "suggested_category_id": None,
        "suggested_priority_id": None,
        "analysis": "Posible caída de enlace o servidor RADIUS en la sede.",
    })
    with patch("app.routers.ai_context.generate_llm_completion", new=AsyncMock(return_value=refine_llm_json)):
        refine_res = client.post(
            "/api/desks/mesa-central-ops/ai/refine-ticket",
            json={"description": "No funciona la conexion a internet ni la VPN en el edificio central"},
            headers=auth_headers,
        )
    assert refine_res.status_code == 200
    refine_data = refine_res.json()
    assert refine_data["suggested_title"] == "Falla de conectividad WiFi y VPN en edificio central"
    assert "RADIUS" in refine_data["analysis"]

    # 8. Invalid JSON from LLM must fail honestly with 502 (no fallback!)
    with patch("app.routers.ai_context.generate_llm_completion", new=AsyncMock(return_value="not json")):
        bad_refine = client.post(
            "/api/desks/mesa-central-ops/ai/refine-ticket",
            json={"description": "No funciona la conexion a internet ni la VPN en el edificio central"},
            headers=auth_headers,
        )
    assert bad_refine.status_code == 502
