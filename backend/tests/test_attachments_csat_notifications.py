from app.auth import create_access_token, get_password_hash
from app.models import HelpDesk, HelpDeskMember, Priority, User


def test_attachments_csat_and_notifications_flow(client, db_session):
    pw = get_password_hash("Pass1234!")
    admin = User(email="att_admin@caseflow.co", full_name="Admin Att", hashed_password=pw)
    req = User(email="att_req@caseflow.co", full_name="Req Att", hashed_password=pw)
    db_session.add_all([admin, req])
    db_session.commit()

    desk = HelpDesk(name="Mesa Adjuntos", slug="mesa-adjuntos", owner_id=admin.id, is_ai_enabled=False)
    db_session.add(desk)
    db_session.commit()

    db_session.add_all([
        HelpDeskMember(help_desk_id=desk.id, user_id=admin.id, role="admin", is_active=True),
        HelpDeskMember(help_desk_id=desk.id, user_id=req.id, role="requester", is_active=True),
    ])
    prio = Priority(help_desk_id=desk.id, name="Media", level=2, sla_response_hours=8, sla_resolution_hours=24)
    db_session.add(prio)
    db_session.commit()

    tok_admin = {"Authorization": f"Bearer {create_access_token({'sub': str(admin.id)})}"}
    tok_req = {"Authorization": f"Bearer {create_access_token({'sub': str(req.id)})}"}

    t = client.post(
        "/api/desks/mesa-adjuntos/tickets",
        json={"title": "Error en factura PDF", "description": "Adjunto log de error"},
        headers=tok_req,
    ).json()
    code = t["ticket_code"]

    # Admin should have received a notification for the new ticket
    notifs = client.get("/api/notifications", headers=tok_admin)
    assert notifs.status_code == 200
    assert notifs.json()["unread_count"] >= 1
    assert client.patch("/api/notifications/read-all", headers=tok_admin).status_code == 200

    # Upload valid text attachment
    up = client.post(
        f"/api/desks/mesa-adjuntos/tickets/{code}/attachments",
        files={"file": ("error.txt", b"Traceback line 1", "text/plain")},
        headers=tok_req,
    )
    assert up.status_code == 201
    att_id = up.json()["id"]

    # Invalid MIME rejected
    bad_up = client.post(
        f"/api/desks/mesa-adjuntos/tickets/{code}/attachments",
        files={"file": ("malware.exe", b"MZ...", "application/x-msdownload")},
        headers=tok_req,
    )
    assert bad_up.status_code == 400

    # Download attachment
    dl = client.get(f"/api/desks/mesa-adjuntos/tickets/{code}/attachments/{att_id}", headers=tok_admin)
    assert dl.status_code == 200
    assert dl.content == b"Traceback line 1"

    # Resolve ticket -> requester receives notification and submits CSAT
    res = client.patch(
        f"/api/desks/mesa-adjuntos/tickets/{code}/status",
        json={"status": "resolved", "diagnostic": "Regenerado PDF correctamente"},
        headers=tok_admin,
    )
    assert res.status_code == 200

    csat = client.post(
        f"/api/desks/mesa-adjuntos/tickets/{code}/csat",
        json={"rating": 5, "comment": "Muy rápido"},
        headers=tok_req,
    )
    assert csat.status_code == 200
    assert csat.json()["csat_rating"] == 5

    # Delete attachment
    del_att = client.delete(f"/api/desks/mesa-adjuntos/tickets/{code}/attachments/{att_id}", headers=tok_req)
    assert del_att.status_code == 200
