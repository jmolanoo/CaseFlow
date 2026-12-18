from unittest.mock import AsyncMock, patch
from app.services.crypto_service import encrypt_key
from app.models import UserAICredential, HelpDesk


def test_real_llm_invocation_with_mocked_provider(client, auth_headers, test_user, db_session):
    r = client.post(
        "/api/desks/wizard",
        json={"name": "Mesa LLM Real", "slug": "mesa-llm", "enable_ai": False},
        headers=auth_headers,
    )
    assert r.status_code == 201
    desk = db_session.query(HelpDesk).filter(HelpDesk.slug == "mesa-llm").first()

    # Insert an encrypted real-format API key and enable AI on the desk
    cred = UserAICredential(
        user_id=test_user.id,
        help_desk_id=desk.id,
        provider="openai",
        encrypted_api_key=encrypt_key("sk-real-mocked-openai-key-abcdef123456"),
        model_name="gpt-4o-mini",
        is_active=True,
    )
    db_session.add(cred)
    desk.is_ai_enabled = True
    db_session.commit()

    t_res = client.post(
        "/api/desks/mesa-llm/tickets",
        json={"title": "Error SSL en API", "description": "El certificado expiró en producción"},
        headers=auth_headers,
    )
    code = t_res.json()["ticket_code"]

    with patch("app.routers.ai_context.generate_llm_completion", new=AsyncMock(return_value="Hola, hemos renovado el certificado SSL.")):
        rep = client.post(
            f"/api/desks/mesa-llm/tickets/{code}/copilot/suggest-reply",
            json={"tone": "technical"},
            headers=auth_headers,
        )
        assert rep.status_code == 200
        assert "renovado el certificado SSL" in rep.json()["suggested_reply"]
        assert "OPENAI" in rep.json()["source"]

    diag_json = '{"diagnosis": "Certificado vencido en ingress", "recommended_steps": ["Renovar certbot", "Recargar nginx"], "similar_cases": []}'
    with patch("app.routers.ai_context.generate_llm_completion", new=AsyncMock(return_value=diag_json)):
        diag = client.post(f"/api/desks/mesa-llm/tickets/{code}/copilot/diagnose", headers=auth_headers)
        assert diag.status_code == 200
        assert diag.json()["diagnosis"] == "Certificado vencido en ingress"
        assert "Renovar certbot" in diag.json()["recommended_steps"]


def test_real_metrics_search_sla_filter_and_desk_crud(client, auth_headers):
    r = client.post(
        "/api/desks/wizard",
        json={"name": "Mesa Métricas", "slug": "mesa-metricas", "enable_ai": False},
        headers=auth_headers,
    )
    assert r.status_code == 201
    prio_id = r.json()["priorities"][0]["id"]
    cat_id = r.json()["categories"][0]["id"]

    t1 = client.post(
        "/api/desks/mesa-metricas/tickets",
        json={"title": "Monitor sin señal", "description": "Cable HDMI dañado", "category_id": cat_id, "priority_id": prio_id},
        headers=auth_headers,
    ).json()

    # Search by query q
    search_res = client.get("/api/desks/mesa-metricas/tickets?q=HDMI", headers=auth_headers)
    assert search_res.status_code == 200
    assert len(search_res.json()) == 1

    # SLA filter
    sla_res = client.get("/api/desks/mesa-metricas/tickets?sla_filter=on_time", headers=auth_headers)
    assert sla_res.status_code == 200
    assert len(sla_res.json()) == 1

    # Export CSV
    csv_res = client.get("/api/desks/mesa-metricas/tickets/export.csv", headers=auth_headers)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert t1["ticket_code"] in csv_res.text

    # Overview and Desk metrics
    ov = client.get("/api/desks/metrics/overview", headers=auth_headers)
    assert ov.status_code == 200
    assert ov.json()["total_tickets"] == 1
    assert len(ov.json()["weekly_trend"]) == 7

    dm = client.get("/api/desks/mesa-metricas/metrics", headers=auth_headers)
    assert dm.status_code == 200
    assert dm.json()["total_tickets"] == 1

    # Desk Update + Category/Priority CRUD
    upd = client.patch("/api/desks/mesa-metricas", json={"name": "Mesa Métricas Pro"}, headers=auth_headers)
    assert upd.status_code == 200
    assert upd.json()["name"] == "Mesa Métricas Pro"

    new_cat = client.post("/api/desks/mesa-metricas/categories", json={"name": "Base de Datos", "color": "#8b5cf6"}, headers=auth_headers)
    assert new_cat.status_code == 201
    new_cat_id = new_cat.json()["id"]
    assert client.delete(f"/api/desks/mesa-metricas/categories/{new_cat_id}", headers=auth_headers).status_code == 200
