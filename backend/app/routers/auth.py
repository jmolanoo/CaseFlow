import datetime
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth import create_access_token, get_current_user, get_password_hash, verify_password
from app.config import settings
from app.database import get_db
from app.models import EmailVerification, User
from app.rate_limit import rate_limit
from app.schemas import (
    AuthProvidersResponse,
    ChangePasswordCompleteRequest,
    CompleteRegistrationRequest,
    ForgotPasswordStartRequest,
    GoogleLoginRequest,
    OTPStartResponse,
    RegisterResendRequest,
    RegisterStartRequest,
    ResetPasswordRequest,
    Token,
    UserCreate,
    UserLogin,
    UserResponse,
    ValidateOTPRequest,
)
from app.services.email_service import is_smtp_configured, mask_email, send_verification_code
from app.services.google_auth import verify_google_id_token
from app.utils import utcnow

router = APIRouter(prefix="/auth", tags=["Autenticación"])

OTP_EXPIRATION_MINUTES = 10
MAX_OTP_ATTEMPTS = 5
RESEND_COOLDOWN_SECONDS = 60


def _issue_otp(
    db: Session,
    email: str,
    purpose: str,
    full_name: str | None = None,
    enforce_cooldown: bool = False,
) -> OTPStartResponse:
    now = utcnow()
    norm_email = email.strip().lower()
    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == norm_email, EmailVerification.purpose == purpose)
        .order_by(EmailVerification.created_at.desc())
        .first()
    )

    if (
        enforce_cooldown
        and settings.RATE_LIMIT_ENABLED
        and record
        and record.last_sent_at
        and (now - record.last_sent_at).total_seconds() < RESEND_COOLDOWN_SECONDS
    ):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Espera unos segundos antes de solicitar un nuevo código.",
        )

    code = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = now + datetime.timedelta(minutes=OTP_EXPIRATION_MINUTES)

    if record:
        record.code = code
        record.full_name = full_name or record.full_name
        record.expires_at = expires_at
        record.attempts = 0
        record.last_sent_at = now
    else:
        record = EmailVerification(
            email=norm_email,
            full_name=full_name,
            purpose=purpose,
            code=code,
            expires_at=expires_at,
            attempts=0,
            last_sent_at=now,
            created_at=now,
        )
        db.add(record)

    db.commit()
    send_verification_code(norm_email, code, purpose)
    dev_code = None if is_smtp_configured() else code

    return OTPStartResponse(
        masked_email=mask_email(norm_email),
        message=(
            "Código de verificación enviado a tu correo electrónico."
            if is_smtp_configured()
            else "Modo local sin SMTP: utiliza el código de verificación generado."
        ),
        expires_in_minutes=OTP_EXPIRATION_MINUTES,
        dev_code=dev_code,
    )


def _assert_otp_valid(db: Session, email: str, purpose: str, code: str, consume: bool = False) -> EmailVerification:
    norm_email = email.strip().lower()
    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == norm_email, EmailVerification.purpose == purpose)
        .order_by(EmailVerification.created_at.desc())
        .first()
    )
    if not record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay un código activo para este correo. Solicita uno nuevo.",
        )
    if record.attempts >= MAX_OTP_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Demasiados intentos fallidos. Solicita un nuevo código.",
        )
    if utcnow() > record.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El código de verificación expiró. Solicita uno nuevo.",
        )
    if record.code != code.strip():
        record.attempts += 1
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código de verificación incorrecto.",
        )

    if consume:
        db.delete(record)
        db.commit()
    return record


@router.get("/providers", response_model=AuthProvidersResponse)
def get_auth_providers():
    configured = bool(settings.GOOGLE_AUTH_ENABLED and settings.GOOGLE_CLIENT_ID.strip())
    return AuthProvidersResponse(
        google_enabled=configured,
        google_client_id=settings.GOOGLE_CLIENT_ID.strip() if configured else "",
    )


@router.post("/google", response_model=Token, dependencies=[Depends(rate_limit(20, 60))])
def google_login(payload: GoogleLoginRequest, db: Session = Depends(get_db)):
    if not settings.GOOGLE_AUTH_ENABLED or not settings.GOOGLE_CLIENT_ID.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El inicio de sesión con Google no está habilitado en este servidor.",
        )

    try:
        profile = verify_google_id_token(payload.credential, settings.GOOGLE_CLIENT_ID)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))

    user = db.query(User).filter(User.google_id == profile.google_id).first()
    if not user:
        user = db.query(User).filter(User.email == profile.email).first()
        if user:
            if not user.google_id:
                user.google_id = profile.google_id
            user.is_verified = True
            db.commit()
            db.refresh(user)
        else:
            user = User(
                email=profile.email,
                full_name=profile.name,
                hashed_password=get_password_hash(secrets.token_urlsafe(32)),
                google_id=profile.google_id,
                auth_provider="google",
                is_verified=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


# --- Legacy / direct registration (kept for API compatibility & tests) ---
@router.post(
    "/register",
    response_model=Token,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(10, 60))],
)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    norm_email = user_in.email.strip().lower()
    existing = db.query(User).filter(User.email == norm_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un usuario registrado con este correo electrónico",
        )

    hashed_pwd = get_password_hash(user_in.password)
    user = User(
        email=norm_email,
        full_name=user_in.full_name.strip(),
        hashed_password=hashed_pwd,
        auth_provider="local",
        is_verified=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


# --- Email OTP Registration Flow (Mi Salud style) ---
@router.post("/register/start", response_model=OTPStartResponse, dependencies=[Depends(rate_limit(10, 60))])
def start_registration(payload: RegisterStartRequest, db: Session = Depends(get_db)):
    norm_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == norm_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta registrada con este correo electrónico",
        )
    return _issue_otp(db, norm_email, "register", full_name=payload.full_name.strip(), enforce_cooldown=False)


@router.post("/register/resend", response_model=OTPStartResponse, dependencies=[Depends(rate_limit(10, 60))])
def resend_registration_code(payload: RegisterResendRequest, db: Session = Depends(get_db)):
    norm_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == norm_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta registrada con este correo electrónico",
        )
    return _issue_otp(db, norm_email, "register", enforce_cooldown=True)


@router.post("/register/validate-code")
def validate_registration_code(payload: ValidateOTPRequest, db: Session = Depends(get_db)):
    _assert_otp_valid(db, payload.email, "register", payload.code, consume=False)
    return {"valid": True, "message": "Código verificado correctamente"}


@router.post("/register/complete", response_model=Token, status_code=status.HTTP_201_CREATED)
def complete_registration(payload: CompleteRegistrationRequest, db: Session = Depends(get_db)):
    if payload.password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Las contraseñas no coinciden")

    norm_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == norm_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta registrada con este correo electrónico",
        )

    _assert_otp_valid(db, norm_email, "register", payload.code, consume=True)

    user = User(
        email=norm_email,
        full_name=payload.full_name.strip(),
        hashed_password=get_password_hash(payload.password),
        auth_provider="local",
        is_verified=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


# --- Forgot Password & Reset via Email OTP ---
@router.post("/forgot-password/start", response_model=OTPStartResponse, dependencies=[Depends(rate_limit(10, 60))])
def start_forgot_password(payload: ForgotPasswordStartRequest, db: Session = Depends(get_db)):
    norm_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == norm_email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No encontramos ninguna cuenta registrada con ese correo electrónico",
        )
    return _issue_otp(db, norm_email, "reset_password", full_name=user.full_name, enforce_cooldown=False)


@router.post("/forgot-password/reset")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Las contraseñas no coinciden")

    norm_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == norm_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    _assert_otp_valid(db, norm_email, "reset_password", payload.code, consume=True)
    user.hashed_password = get_password_hash(payload.new_password)
    db.commit()
    return {"message": "Contraseña restablecida exitosamente. Ya puedes iniciar sesión."}


# --- Authenticated Change Password via Email OTP ---
@router.post("/change-password/start", response_model=OTPStartResponse)
def start_change_password(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _issue_otp(
        db,
        current_user.email,
        "change_password",
        full_name=current_user.full_name,
        enforce_cooldown=False,
    )


@router.post("/change-password/complete")
def complete_change_password(
    payload: ChangePasswordCompleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Las contraseñas no coinciden")

    _assert_otp_valid(db, current_user.email, "change_password", payload.code, consume=True)
    current_user.hashed_password = get_password_hash(payload.new_password)
    db.commit()
    return {"message": "Tu contraseña ha sido actualizada exitosamente."}


@router.post(
    "/login",
    response_model=Token,
    dependencies=[Depends(rate_limit(20, 60))],
)
def login(login_in: UserLogin, db: Session = Depends(get_db)):
    norm_email = login_in.email.strip().lower()
    user = db.query(User).filter(User.email == norm_email).first()
    if not user or not verify_password(login_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas (correo o contraseña incorrectos)",
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
