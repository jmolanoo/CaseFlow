from unittest.mock import AsyncMock, patch
from app.auth import create_access_token, get_password_hash
from app.models import Category, HelpDesk, HelpDeskMember, Priority, Ticket, TicketComment, User
from app.schemas import ModelOption


def test_multi_tenant_ticket_code_no_collision(client, auth_headers):
    r1 = client.post(
        "/api/desks/wizard",
        json={"name": "Mesa Uno", "slug": "mesa-uno", "enable_ai": False},
        headers=auth_headers,
    )
    assert r1.status_code == 201

    r2 = client.post(
        "/api/desks/wizard",
        json={"name": "Mesa Dos", "slug": "mesa-dos", "enable_ai": False},
        headers=auth_headers,
    )
    assert r2.status_code == 201

    t1 = client.post(
        "/api/desks/mesa-uno/tickets",
        json={"title": "Ticket Mesa 1", "description": "Incidencia inicial mesa 1"},
        headers=auth_headers,
    )
    assert t1.status_code == 201
    assert t1.json()["ticket_code"] == "CASE-001"

    # Creating first ticket in second desk must NOT collide with CASE-001 in mesa-uno
    t2 = client.post(
        "/api/desks/mesa-dos/tickets",
        json={"title": "Ticket Mesa 2", "description": "Incidencia inicial mesa 2"},
        headers=auth_headers,
    )
    assert t2.status_code == 201
    assert t2.json()["ticket_code"] == "CASE-001"


def test_security_idor_priority_bypass_and_cross_tenant_assign(client, db_session):
    pw = get_password_hash("Pass1234!")
    admin = User(email="sec_admin@caseflow.co", full_name="Sec Admin", hashed_password=pw)
    req1 = User(email="sec_req1@caseflow.co", full_name="Req 1", hashed_password=pw)
    req2 = User(email="sec_req2@caseflow.co", full_name="Req 2", hashed_password=pw)
    outsider = User(email="outsider@caseflow.co", full_name="Outsider", hashed_password=pw)
    db_session.add_all([admin, req1, req2, outsider])
    db_session.commit()

    desk = HelpDesk(name="Mesa Sec", slug="mesa-sec", owner_id=admin.id, is_ai_enabled=True)
    db_session.add(desk)
    db_session.commit()

    db_session.add_all([
        HelpDeskMember(help_desk_id=desk.id, user_id=admin.id, role="admin", is_active=True),
        HelpDeskMember(help_desk_id=desk.id, user_id=req1.id, role="requester", is_active=True),
        HelpDeskMember(help_desk_id=desk.id, user_id=req2.id, role="requester", is_active=True),
    ])
    cat = Category(help_desk_id=desk.id, name="General", color="#f43f5e")
    prio = Priority(help_desk_id=desk.id, name="Crítica", level=4, sla_response_hours=1, sla_resolution_hours=4)
    db_session.add_all([cat, prio])
    db_session.commit()

    tok_admin = {"Authorization": f"Bearer {create_access_token({'sub': str(admin.id)})}"}
    tok_req1 = {"Authorization": f"Bearer {create_access_token({'sub': str(req1.id)})}"}
    tok_req2 = {"Authorization": f"Bearer {create_access_token({'sub': str(req2.id)})}"}

    # Requester tries to force priority_id during creation -> must be ignored
    res = client.post(
        "/api/desks/mesa-sec/tickets",
        json={"title": "Solicitud normal", "description": "Detalle de solicitud normal", "priority_id": prio.id},
        headers=tok_req1,
    )
    assert res.status_code == 201
    assert res.json()["priority_id"] is None
    code = res.json()["ticket_code"]

    # Requester 2 CANNOT call copilot/summary on Requester 1's ticket (IDOR closed)
    sum_idor = client.post(f"/api/desks/mesa-sec/tickets/{code}/copilot/summary", headers=tok_req2)
    assert sum_idor.status_code == 403

    # Requester CANNOT list desk members (403)
    mem_res = client.get("/api/desks/mesa-sec/members", headers=tok_req1)
    assert mem_res.status_code == 403

    # Admin CANNOT assign ticket to a requester or outsider
    bad_assign_req = client.patch(
        f"/api/desks/mesa-sec/tickets/{code}/assign",
        json={"assignee_id": req2.id},
        headers=tok_admin,
    )
    assert bad_assign_req.status_code == 400

    bad_assign_out = client.patch(
        f"/api/desks/mesa-sec/tickets/{code}/assign",
        json={"assignee_id": outsider.id},
        headers=tok_admin,
    )
    assert bad_assign_out.status_code == 400


def test_ai_disabled_blocks_copilot_and_shared_desk_vault(client, db_session):
    pw = get_password_hash("Pass1234!")
    admin1 = User(email="a1@caseflow.co", full_name="Admin 1", hashed_password=pw)
    admin2 = User(email="a2@caseflow.co", full_name="Admin 2", hashed_password=pw)
    db_session.add_all([admin1, admin2])
    db_session.commit()

    desk = HelpDesk(name="Mesa IA", slug="mesa-ia-check", owner_id=admin1.id, is_ai_enabled=False)
    db_session.add(desk)
    db_session.commit()

    db_session.add_all([
        HelpDeskMember(help_desk_id=desk.id, user_id=admin1.id, role="admin", is_active=True),
        HelpDeskMember(help_desk_id=desk.id, user_id=admin2.id, role="admin", is_active=True),
    ])
    db_session.commit()

    tok_a1 = {"Authorization": f"Bearer {create_access_token({'sub': str(admin1.id)})}"}
    tok_a2 = {"Authorization": f"Bearer {create_access_token({'sub': str(admin2.id)})}"}

    t_res = client.post(
        "/api/desks/mesa-ia-check/tickets",
        json={"title": "Caso sin IA", "description": "Descripción de prueba sin IA"},
        headers=tok_a1,
    )
    code = t_res.json()["ticket_code"]

    # When no BYOK key is configured, copilot & refine must return 400
    assert client.post(f"/api/desks/mesa-ia-check/tickets/{code}/copilot/suggest-reply", headers=tok_a1).status_code == 400
    assert client.post("/api/desks/mesa-ia-check/ai/refine-ticket", json={"description": "Falla en red wifi"}, headers=tok_a1).status_code == 400

    # Admin 1 connects BYOK key (mocked provider check) -> Admin 2 sees the desk vault as connected too
    with patch(
        "app.routers.ai_vault.discover_ai_provider_and_models",
        new=AsyncMock(
            return_value=(
                True,
                "gemini",
                "Google Gemini",
                "gemini",
                "https://generativelanguage.googleapis.com/v1beta",
                30.0,
                "OK",
                [ModelOption(id="gemini-2.5-flash", name="Gemini 2.5 Flash", description="Google Gemini")],
            )
        ),
    ):
        conn = client.post(
            "/api/ai/vault/connect",
            json={"provider": "gemini", "api_key": "AIzaSySharedVaultKey1234", "model_name": "gemini-2.5-flash", "desk_slug": "mesa-ia-check"},
            headers=tok_a1,
        )
        assert conn.status_code == 200

    st2 = client.get("/api/ai/vault/status?desk_slug=mesa-ia-check", headers=tok_a2)
    assert st2.status_code == 200
    assert st2.json()["is_connected"] is True
    assert st2.json()["model_name"] == "gemini-2.5-flash"

    # When Admin pauses AI while key exists, copilot & refine return 403
    toggle_off = client.patch("/api/desks/mesa-ia-check/ai-toggle", headers=tok_a1)
    assert toggle_off.status_code == 200
    assert toggle_off.json()["is_ai_enabled"] is False
    assert client.post(f"/api/desks/mesa-ia-check/tickets/{code}/copilot/suggest-reply", headers=tok_a1).status_code == 403
    assert client.post("/api/desks/mesa-ia-check/ai/refine-ticket", json={"description": "Falla en red wifi"}, headers=tok_a1).status_code == 403
