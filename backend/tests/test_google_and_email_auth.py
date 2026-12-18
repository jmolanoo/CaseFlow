from unittest.mock import patch
from app.config import settings
from app.services.google_auth import VerifiedGoogleProfile


def test_google_auth_providers_and_login_flow(client, db_session):
    # Disabled when client ID is blank
    settings.GOOGLE_CLIENT_ID = ""
    p = client.get("/api/auth/providers")
    assert p.status_code == 200
    assert p.json()["google_enabled"] is False

    # Enabled when client ID is set
    settings.GOOGLE_CLIENT_ID = "1234567890-abc.apps.googleusercontent.com"
    p2 = client.get("/api/auth/providers")
    assert p2.status_code == 200
    assert p2.json()["google_enabled"] is True
    assert p2.json()["google_client_id"] == "1234567890-abc.apps.googleusercontent.com"

    fake_profile = VerifiedGoogleProfile(
        google_id="google-uid-999",
        email="google.user@caseflow.co",
        name="Elena Google",
        picture="https://example.com/p.png",
    )
    with patch("app.routers.auth.verify_google_id_token", return_value=fake_profile):
        res = client.post("/api/auth/google", json={"credential": "fake.google.jwt.token"})
        assert res.status_code == 200
        data = res.json()
        assert data["user"]["email"] == "google.user@caseflow.co"
        assert data["user"]["auth_provider"] == "google"
        assert data["access_token"]

    # Second login links/reuses the same user
    with patch("app.routers.auth.verify_google_id_token", return_value=fake_profile):
        res2 = client.post("/api/auth/google", json={"credential": "fake.google.jwt.token"})
        assert res2.status_code == 200
        assert res2.json()["user"]["id"] == data["user"]["id"]


def test_email_otp_registration_forgot_and_change_password(client):
    # 1. Start OTP registration
    start = client.post(
        "/api/auth/register/start",
        json={"email": "otp.nuevo@caseflow.co", "full_name": "Lucía Gómez"},
    )
    assert start.status_code == 200
    s_data = start.json()
    assert s_data["masked_email"].startswith("otp")
    dev_code = s_data["dev_code"]
    assert len(dev_code) == 6

    # 2. Validate code
    val = client.post(
        "/api/auth/register/validate-code",
        json={"email": "otp.nuevo@caseflow.co", "code": dev_code},
    )
    assert val.status_code == 200
    assert val.json()["valid"] is True

    # 3. Wrong code fails
    bad = client.post(
        "/api/auth/register/validate-code",
        json={"email": "otp.nuevo@caseflow.co", "code": "000000"},
    )
    assert bad.status_code == 400

    # 4. Complete registration
    comp = client.post(
        "/api/auth/register/complete",
        json={
            "email": "otp.nuevo@caseflow.co",
            "full_name": "Lucía Gómez",
            "code": dev_code,
            "password": "MiClaveSegura123!",
            "confirm_password": "MiClaveSegura123!",
        },
    )
    assert comp.status_code == 201
    token = comp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 5. Forgot password flow
    fp = client.post("/api/auth/forgot-password/start", json={"email": "otp.nuevo@caseflow.co"})
    assert fp.status_code == 200
    fp_code = fp.json()["dev_code"]

    rst = client.post(
        "/api/auth/forgot-password/reset",
        json={
            "email": "otp.nuevo@caseflow.co",
            "code": fp_code,
            "new_password": "NuevaClave456!",
            "confirm_password": "NuevaClave456!",
        },
    )
    assert rst.status_code == 200

    # Verify login with new password
    lg = client.post(
        "/api/auth/login",
        json={"email": "otp.nuevo@caseflow.co", "password": "NuevaClave456!"},
    )
    assert lg.status_code == 200

    # 6. Authenticated change password via email OTP
    cp_start = client.post("/api/auth/change-password/start", headers=headers)
    assert cp_start.status_code == 200
    cp_code = cp_start.json()["dev_code"]

    cp_done = client.post(
        "/api/auth/change-password/complete",
        json={
            "code": cp_code,
            "new_password": "ClaveFinal789!",
            "confirm_password": "ClaveFinal789!",
        },
        headers=headers,
    )
    assert cp_done.status_code == 200

    lg2 = client.post(
        "/api/auth/login",
        json={"email": "otp.nuevo@caseflow.co", "password": "ClaveFinal789!"},
    )
    assert lg2.status_code == 200
