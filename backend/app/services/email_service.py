import logging
import smtplib
from email.message import EmailMessage
from app.config import settings

logger = logging.getLogger("caseflow.email")


def is_smtp_configured() -> bool:
    return bool(settings.MAIL_USERNAME.strip() and settings.MAIL_PASSWORD.strip())


def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return email or ""
    local, domain = email.split("@", 1)
    if len(local) <= 3:
        return f"{local[0]}***@{domain}" if local else f"***@{domain}"
    return f"{local[:3]}{'*' * min(5, len(local) - 3)}@{domain}"


def send_verification_code(to_email: str, code: str, purpose: str) -> None:
    if not is_smtp_configured():
        logger.info("SMTP no configurado. Código OTP (%s) para %s: %s", purpose, to_email, code)
        return

    subject_map = {
        "register": "CaseFlow — Código de verificación de cuenta",
        "reset_password": "CaseFlow — Código para restablecer contraseña",
        "change_password": "CaseFlow — Código de confirmación de cambio de contraseña",
    }
    action_map = {
        "register": "completar el registro de tu cuenta en CaseFlow",
        "reset_password": "restablecer la contraseña de tu cuenta",
        "change_password": "confirmar el cambio de tu contraseña",
    }

    subject = subject_map.get(purpose, "CaseFlow — Código de verificación")
    action_text = action_map.get(purpose, "verificar tu identidad")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.MAIL_FROM.strip() or settings.MAIL_USERNAME.strip()
    msg["To"] = to_email
    msg.set_content(
        f"Hola,\n\n"
        f"Tu código de verificación para {action_text} es:\n\n"
        f"    {code}\n\n"
        f"Este código expira en 10 minutos. Si no solicitaste esta operación, ignora este correo.\n\n"
        f"— Equipo CaseFlow"
    )

    try:
        with smtplib.SMTP(settings.MAIL_HOST, settings.MAIL_PORT, timeout=10) as server:
            if settings.MAIL_USE_TLS:
                server.starttls()
            server.login(settings.MAIL_USERNAME, settings.MAIL_PASSWORD)
            server.send_message(msg)
    except Exception as exc:
        logger.warning("No se pudo enviar correo OTP a %s: %s", to_email, exc)
