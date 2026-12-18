from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.database import get_db
from app.deps import get_desk_and_membership
from app.models import HelpDesk, User, UserAICredential
from app.schemas import (
    AIConnectRequest,
    AIDiscoverRequest,
    AIModelUpdateRequest,
    AIStatusResponse,
    AITestResponse,
    AIUseGlobalRequest,
    ModelOption,
)
from app.services.ai_service import (
    PROVIDER_MODELS,
    discover_ai_provider_and_models,
    get_provider_label,
)
from app.services.crypto_service import decrypt_key, encrypt_key

router = APIRouter(prefix="/ai/vault", tags=["Bóveda BYOK (Bring Your Own Key)"])


@router.get("/providers", response_model=Dict[str, List[ModelOption]])
def list_providers():
    return PROVIDER_MODELS


@router.get("/status", response_model=AIStatusResponse)
def get_vault_status(
    desk_slug: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk = None
    if desk_slug:
        desk, _ = get_desk_and_membership(desk_slug, current_user.id, db)
        cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.help_desk_id == desk.id,
                UserAICredential.is_active == True,
            )
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )
    else:
        # Global BYOK credential strictly scoped to help_desk_id IS NULL
        cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.user_id == current_user.id,
                UserAICredential.help_desk_id == None,
                UserAICredential.is_active == True,
            )
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )

    if not cred:
        return AIStatusResponse(
            is_connected=False,
            provider=None,
            provider_label=None,
            protocol=None,
            base_url=None,
            model_name=None,
            latency_ms=None,
            last_tested_at=None,
            available_models=[],
            desk_slug=desk.slug if desk else None,
            desk_name=desk.name if desk else None,
        )

    models = list(PROVIDER_MODELS.get(cred.provider, []))
    if cred.model_name and not any(m.id == cred.model_name for m in models):
        models.insert(
            0,
            ModelOption(
                id=cred.model_name,
                name=cred.model_name,
                description="Modelo activo configurado en esta bóveda.",
            ),
        )

    return AIStatusResponse(
        is_connected=True,
        provider=cred.provider,
        provider_label=get_provider_label(cred.provider),
        protocol=cred.protocol,
        base_url=cred.base_url,
        model_name=cred.model_name,
        latency_ms=cred.latency_ms,
        last_tested_at=cred.updated_at,
        available_models=models,
        desk_slug=desk.slug if desk else None,
        desk_name=desk.name if desk else None,
    )


@router.post("/discover", response_model=AITestResponse)
async def discover_key(request: AIDiscoverRequest, current_user: User = Depends(get_current_user)):
    ok, pid, label, protocol, resolved_url, latency_ms, msg, models = await discover_ai_provider_and_models(
        request.api_key, request.provider, request.base_url
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    default_model = models[0].id if models else "default"
    return AITestResponse(
        success=True,
        latency_ms=latency_ms,
        message=msg,
        provider=pid,
        provider_label=label,
        protocol=protocol,
        base_url=resolved_url,
        model_name=default_model,
        models=models,
    )


@router.post("/test", response_model=AITestResponse)
async def test_connection_only(request: AIConnectRequest, current_user: User = Depends(get_current_user)):
    ok, pid, label, protocol, resolved_url, latency_ms, msg, models = await discover_ai_provider_and_models(
        request.api_key, request.provider, request.base_url
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Fallo en prueba de conexión: {msg}",
        )

    default_model = request.model_name or (models[0].id if models else "default")
    return AITestResponse(
        success=True,
        latency_ms=latency_ms,
        message=msg,
        provider=pid,
        provider_label=label,
        protocol=protocol,
        base_url=resolved_url,
        model_name=default_model,
        models=models,
    )


@router.post("/connect", response_model=AITestResponse)
async def connect_ai_key(
    request: AIConnectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk = None
    if request.desk_slug:
        desk, _ = get_desk_and_membership(request.desk_slug, current_user.id, db, required_roles=["admin"])

    ok, pid, label, protocol, resolved_url, latency_ms, msg, models = await discover_ai_provider_and_models(
        request.api_key, request.provider, request.base_url
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se pudo validar la clave de API: {msg}",
        )

    model_to_use = request.model_name or (models[0].id if models else "default")
    encrypted = encrypt_key(request.api_key.strip())
    desk_id = desk.id if desk else None

    if desk_id is not None:
        cred = (
            db.query(UserAICredential)
            .filter(UserAICredential.help_desk_id == desk_id)
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )
    else:
        cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.user_id == current_user.id,
                UserAICredential.help_desk_id == None,
            )
            .first()
        )

    if cred:
        cred.user_id = current_user.id
        cred.provider = pid
        cred.protocol = protocol
        cred.base_url = resolved_url
        cred.encrypted_api_key = encrypted
        cred.model_name = model_to_use
        cred.latency_ms = latency_ms
        cred.is_active = True
    else:
        cred = UserAICredential(
            user_id=current_user.id,
            help_desk_id=desk_id,
            provider=pid,
            protocol=protocol,
            base_url=resolved_url,
            encrypted_api_key=encrypted,
            model_name=model_to_use,
            latency_ms=latency_ms,
            is_active=True,
        )
        db.add(cred)

    if desk and not desk.is_ai_enabled:
        desk.is_ai_enabled = True

    db.commit()

    scope_label = f" para {desk.name}" if desk else " en tu Bóveda Global"
    return AITestResponse(
        success=True,
        latency_ms=latency_ms,
        message=f"API Key ({label}) cifrada y vinculada exitosamente{scope_label}",
        provider=pid,
        provider_label=label,
        protocol=protocol,
        base_url=resolved_url,
        model_name=model_to_use,
        models=models,
    )


@router.post("/use-global", response_model=AITestResponse)
async def use_global_ai_key_for_desk(
    request: AIUseGlobalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Clone user's active global BYOK key into an independent credential for the target desk."""
    desk, _ = get_desk_and_membership(request.desk_slug, current_user.id, db, required_roles=["admin"])

    global_cred = (
        db.query(UserAICredential)
        .filter(
            UserAICredential.user_id == current_user.id,
            UserAICredential.help_desk_id == None,
            UserAICredential.is_active == True,
        )
        .order_by(UserAICredential.updated_at.desc())
        .first()
    )
    if not global_cred:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tienes una API Key Global configurada todavía.",
        )

    plain_key = decrypt_key(global_cred.encrypted_api_key)
    ok, pid, label, protocol, resolved_url, latency_ms, msg, models = await discover_ai_provider_and_models(
        plain_key, global_cred.provider, global_cred.base_url
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tu API Key Global no pudo ser validada con el proveedor: {msg}",
        )

    desk_cred = (
        db.query(UserAICredential)
        .filter(UserAICredential.help_desk_id == desk.id)
        .order_by(UserAICredential.updated_at.desc())
        .first()
    )

    model_to_use = request.model_name or global_cred.model_name
    if desk_cred:
        desk_cred.user_id = current_user.id
        desk_cred.provider = pid
        desk_cred.protocol = protocol
        desk_cred.base_url = resolved_url
        desk_cred.encrypted_api_key = global_cred.encrypted_api_key
        desk_cred.model_name = model_to_use
        desk_cred.latency_ms = latency_ms
        desk_cred.is_active = True
    else:
        desk_cred = UserAICredential(
            user_id=current_user.id,
            help_desk_id=desk.id,
            provider=pid,
            protocol=protocol,
            base_url=resolved_url,
            encrypted_api_key=global_cred.encrypted_api_key,
            model_name=model_to_use,
            latency_ms=latency_ms,
            is_active=True,
        )
        db.add(desk_cred)

    desk.is_ai_enabled = True
    db.commit()

    return AITestResponse(
        success=True,
        latency_ms=latency_ms,
        message=f"Tu API Key Global ({label}) ha sido asignada de forma independiente a {desk.name}.",
        provider=pid,
        provider_label=label,
        protocol=protocol,
        base_url=resolved_url,
        model_name=model_to_use,
        models=models,
    )


@router.get("/models", response_model=List[ModelOption])
async def get_saved_vault_models(
    desk_slug: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if desk_slug:
        desk, _ = get_desk_and_membership(desk_slug, current_user.id, db, required_roles=["admin"])
        cred = (
            db.query(UserAICredential)
            .filter(UserAICredential.help_desk_id == desk.id, UserAICredential.is_active == True)
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )
    else:
        cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.user_id == current_user.id,
                UserAICredential.help_desk_id == None,
                UserAICredential.is_active == True,
            )
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )

    if not cred:
        raise HTTPException(status_code=404, detail="No hay credenciales activas en esta bóveda")

    plain_key = decrypt_key(cred.encrypted_api_key)
    ok, _, _, _, _, _, msg, models = await discover_ai_provider_and_models(plain_key, cred.provider, cred.base_url)
    if not ok or not models:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"No se pudieron consultar los modelos en vivo con tu API Key: {msg}",
        )
    return models


@router.patch("/model", response_model=AIStatusResponse)
def update_saved_vault_model(
    request: AIModelUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk = None
    if request.desk_slug:
        desk, _ = get_desk_and_membership(request.desk_slug, current_user.id, db, required_roles=["admin"])
        cred = (
            db.query(UserAICredential)
            .filter(UserAICredential.help_desk_id == desk.id, UserAICredential.is_active == True)
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )
    else:
        cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.user_id == current_user.id,
                UserAICredential.help_desk_id == None,
                UserAICredential.is_active == True,
            )
            .order_by(UserAICredential.updated_at.desc())
            .first()
        )

    if not cred:
        raise HTTPException(status_code=404, detail="No hay una API Key activa configurada para actualizar su modelo")

    cred.model_name = request.model_name.strip()
    db.commit()
    db.refresh(cred)

    return get_vault_status(desk_slug=request.desk_slug, current_user=current_user, db=db)


@router.delete("/disconnect")
def disconnect_ai(
    desk_slug: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if desk_slug:
        desk, _ = get_desk_and_membership(desk_slug, current_user.id, db, required_roles=["admin"])
        creds = db.query(UserAICredential).filter(UserAICredential.help_desk_id == desk.id).all()
        for c in creds:
            c.is_active = False
        desk.is_ai_enabled = False
        db.commit()
    else:
        creds = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.user_id == current_user.id,
                UserAICredential.help_desk_id == None,
            )
            .all()
        )
        for c in creds:
            c.is_active = False
        db.commit()

    return {"message": "Conexión de IA desacoplada exitosamente"}
