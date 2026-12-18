from dataclasses import dataclass
import jwt
from jwt import PyJWKClient

GOOGLE_JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
VALID_ISSUERS = {"https://accounts.google.com", "accounts.google.com"}

_jwk_client = PyJWKClient(GOOGLE_JWKS_URL, cache_keys=True, lifespan=3600)


@dataclass
class VerifiedGoogleProfile:
    google_id: str
    email: str
    name: str
    picture: str = ""


def verify_google_id_token(id_token: str, expected_client_id: str) -> VerifiedGoogleProfile:
    """Verify official Google Identity Services ID token (RS256 JWT) against Google JWKS."""
    if not id_token or not id_token.strip():
        raise ValueError("Token de Google inválido.")
    if not expected_client_id or not expected_client_id.strip():
        raise ValueError("Google Client ID no configurado en el servidor.")

    token = id_token.strip()
    try:
        signing_key = _jwk_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=expected_client_id.strip(),
            options={"verify_exp": True},
        )
    except jwt.ExpiredSignatureError as exc:
        raise ValueError("El token de Google expiró. Intenta nuevamente.") from exc
    except jwt.InvalidAudienceError as exc:
        raise ValueError("El token de Google no corresponde a esta aplicación.") from exc
    except jwt.PyJWTError as exc:
        raise ValueError("No se pudo verificar la firma criptográfica de Google.") from exc
    except Exception as exc:
        raise ValueError("No se pudo validar el inicio de sesión con Google.") from exc

    issuer = payload.get("iss", "")
    if issuer not in VALID_ISSUERS:
        raise ValueError("Emisor del token de Google no autorizado.")

    email_verified = payload.get("email_verified", False)
    sub = str(payload.get("sub") or "").strip()
    email = str(payload.get("email") or "").strip().lower()
    name = str(payload.get("name") or "").strip()
    picture = str(payload.get("picture") or "").strip()

    if not email_verified or not sub or not email:
        raise ValueError("La cuenta de Google debe tener el correo verificado.")

    if not name:
        name = email.split("@")[0]

    return VerifiedGoogleProfile(
        google_id=sub,
        email=email,
        name=name,
        picture=picture,
    )
