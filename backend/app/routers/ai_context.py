from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.database import get_db
from app.deps import get_desk_and_membership
from app.models import (
    AIFeatureToggle,
    Category,
    HelpDesk,
    HelpDeskContext,
    HelpDeskMember,
    Priority,
    Ticket,
    TicketComment,
    User,
)
from app.schemas import (
    AIFeatureToggleItem,
    AIFeatureTogglesUpdateRequest,
    AIRefineTicketRequest,
    AIRefineTicketResponse,
    CopilotDiagnosisResponse,
    CopilotReplyRequest,
    CopilotSuggestionResponse,
    CopilotSummaryResponse,
    HelpDeskContextResponse,
    HelpDeskContextUpdate,
    RetrospectiveIngestRequest,
    RetrospectiveIngestResponse,
)
from app.services.ai_service import (
    LLMInvocationError,
    generate_llm_completion,
    get_desk_active_ai_config,
    parse_json_response,
)
from app.utils import utcnow

router = APIRouter(prefix="/desks/{slug}", tags=["AI Context, Memoria Organizacional & Copiloto"])

FEATURE_METADATA = {
    "radicacion_asistida": {
        "label": "Sugerencia en Radicación",
        "description": "Asiste al usuario deduciendo título óptimo, categoría y prioridad inicial.",
        "default_requester": True,
        "default_agent": True,
        "default_admin": True,
    },
    "copiloto_respuestas": {
        "label": "Copiloto de Respuestas Técnicas",
        "description": "Formula propuestas de respuesta contextualizadas basadas en la memoria del equipo.",
        "default_requester": False,
        "default_agent": True,
        "default_admin": True,
    },
    "diagnostico_casos": {
        "label": "Diagnóstico y Casos Similares",
        "description": "Compara la incidencia con casos históricos resueltos para identificar causas raíz.",
        "default_requester": False,
        "default_agent": True,
        "default_admin": True,
    },
    "aprendizaje_resolucion": {
        "label": "Aprendizaje Dinámico al Resolver",
        "description": "Incorpora automáticamente diagnósticos de cierre a la memoria viva de la mesa.",
        "default_requester": False,
        "default_agent": True,
        "default_admin": True,
    },
    "resumen_ejecutivo": {
        "label": "Resumen Ejecutivo de Casos",
        "description": "Sintetiza hilos y conversaciones extensas en viñetas clave para agilizar la atención.",
        "default_requester": True,
        "default_agent": True,
        "default_admin": True,
    },
}


def ensure_feature_toggles(desk_id: int, db: Session) -> List[AIFeatureToggle]:
    existing = db.query(AIFeatureToggle).filter(AIFeatureToggle.help_desk_id == desk_id).all()
    existing_names = {t.feature_name for t in existing}

    created = False
    for fname, meta in FEATURE_METADATA.items():
        if fname not in existing_names:
            t = AIFeatureToggle(
                help_desk_id=desk_id,
                feature_name=fname,
                role_requester=meta["default_requester"],
                role_agent=meta["default_agent"],
                role_admin=meta["default_admin"],
                is_enabled=True,
            )
            db.add(t)
            created = True
    if created:
        db.commit()
    return db.query(AIFeatureToggle).filter(AIFeatureToggle.help_desk_id == desk_id).all()


def is_feature_permitted(desk: HelpDesk, member: HelpDeskMember, feature_name: str, db: Session) -> bool:
    toggles = {t.feature_name: t for t in ensure_feature_toggles(desk.id, db)}
    t = toggles.get(feature_name)
    if not t:
        return True
    if not t.is_enabled:
        return False
    if member.role == "requester" and not t.role_requester:
        return False
    if member.role == "agent" and not t.role_agent:
        return False
    if member.role == "admin" and not t.role_admin:
        return False
    return True


def require_active_ai_config(desk: HelpDesk, db: Session) -> dict:
    ai_cfg = get_desk_active_ai_config(desk.id, db)
    if not ai_cfg:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay ninguna API Key configurada en esta mesa de ayuda. Configura una API Key real en la Bóveda BYOK antes de usar funciones de IA.",
        )
    if not desk.is_ai_enabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La asistencia de IA se encuentra pausada/deshabilitada en esta mesa de ayuda.",
        )
    return ai_cfg


def check_feature_permission(desk: HelpDesk, member: HelpDeskMember, feature_name: str, db: Session) -> dict:
    toggles = {t.feature_name: t for t in ensure_feature_toggles(desk.id, db)}
    t = toggles.get(feature_name)
    if t:
        if not t.is_enabled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"La función de IA '{feature_name}' se encuentra deshabilitada globalmente en esta mesa.",
            )
        if member.role == "requester" and not t.role_requester:
            raise HTTPException(status_code=403, detail="Esta función de IA no está habilitada para solicitantes.")
        if member.role == "agent" and not t.role_agent:
            raise HTTPException(status_code=403, detail="Esta función de IA no está habilitada para agentes.")
        if member.role == "admin" and not t.role_admin:
            raise HTTPException(status_code=403, detail="Esta función de IA no está habilitada para administradores.")

    return require_active_ai_config(desk, db)


def _find_similar_resolved_tickets(desk_id: int, ticket: Ticket, db: Session, limit: int = 5) -> List[Ticket]:
    candidates = (
        db.query(Ticket)
        .filter(
            Ticket.help_desk_id == desk_id,
            Ticket.ticket_code != ticket.ticket_code,
            Ticket.status.in_(["resolved", "closed"]),
        )
        .order_by(Ticket.resolved_at.desc())
        .all()
    )
    if not candidates:
        return []

    tokens = {
        w for w in f"{ticket.title} {ticket.description}".lower().split()
        if len(w) > 3
    }

    def score(cand: Ticket) -> tuple[int, int]:
        same_cat = 1 if (ticket.category_id and cand.category_id == ticket.category_id) else 0
        cand_words = set(f"{cand.title} {cand.description}".lower().split())
        overlap = len(tokens & cand_words)
        return (same_cat, overlap)

    ranked = sorted(candidates, key=score, reverse=True)
    return ranked[:limit]


# --- Context Endpoints ---
@router.get("/context", response_model=HelpDeskContextResponse)
def get_desk_context(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
    if not ctx:
        ctx = HelpDeskContext(
            help_desk_id=desk.id,
            content=f"# Memoria y Contexto: {desk.name}\n\nEspacio fundacional inicial.",
            version=1,
        )
        db.add(ctx)
        db.commit()
        db.refresh(ctx)

    return HelpDeskContextResponse(
        id=ctx.id,
        help_desk_id=ctx.help_desk_id,
        content=ctx.content,
        version=ctx.version,
        updated_at=ctx.updated_at,
    )


@router.put("/context", response_model=HelpDeskContextResponse)
def update_desk_context(
    slug: str,
    payload: HelpDeskContextUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
    if not ctx:
        ctx = HelpDeskContext(help_desk_id=desk.id, content=payload.content, version=1)
        db.add(ctx)
    else:
        ctx.content = payload.content
        ctx.version += 1
        ctx.updated_at = utcnow()

    db.commit()
    db.refresh(ctx)

    return HelpDeskContextResponse(
        id=ctx.id,
        help_desk_id=ctx.help_desk_id,
        content=ctx.content,
        version=ctx.version,
        updated_at=ctx.updated_at,
    )


@router.post("/context/ingest", response_model=RetrospectiveIngestResponse)
async def retrospective_ingestion(
    slug: str,
    payload: RetrospectiveIngestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    ai_cfg = require_active_ai_config(desk, db)

    tickets = db.query(Ticket).filter(Ticket.help_desk_id == desk.id).order_by(Ticket.created_at.desc()).all()
    categories = db.query(Category).filter(Category.help_desk_id == desk.id).all()
    cat_map = {c.id: c.name for c in categories}

    resolved_tickets = [t for t in tickets if t.status in ["resolved", "closed"]]
    guidelines_text = payload.guidelines.strip() if payload.guidelines else "No se especificaron directrices manuales adicionales."

    existing_ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()

    ticket_details = []
    for t in tickets[:25]:
        diag_comments = (
            db.query(TicketComment)
            .filter(TicketComment.ticket_id == t.id, TicketComment.is_internal == False)
            .order_by(TicketComment.created_at.desc())
            .limit(2)
            .all()
        )
        diag_snippet = " | ".join(c.message[:180] for c in diag_comments) if diag_comments else t.description[:150]
        ticket_details.append(
            f"- [{t.ticket_code}] {t.title} (Cat: {cat_map.get(t.category_id, 'General')} | Estado: {t.status}): {diag_snippet}"
        )

    system_prompt = (
        "Eres un arquitecto de conocimiento para mesas de ayuda técnicas. "
        "Consolida un documento Markdown claro, estructurado y accionable llamado Memoria Organizacional. "
        "Conserva las directrices manuales del equipo, sintetiza patrones recurrentes y documenta soluciones verificadas."
    )
    tickets_section = (
        f"Tickets registrados ({len(tickets)} total, {len(resolved_tickets)} resueltos):\n" + "\n".join(ticket_details)
        if ticket_details
        else "No hay tickets históricos registrados aún; genera la memoria fundacional operativa basada en las directrices y categorías."
    )
    user_prompt = (
        f"Mesa: {desk.name}\n"
        f"Categorías: {', '.join(cat_map.values()) or 'General'}\n"
        f"Directrices del administrador:\n{guidelines_text}\n\n"
        f"Memoria previa:\n{(existing_ctx.content[:1500] if existing_ctx else 'Sin memoria previa.')}\n\n"
        f"{tickets_section}"
    )
    try:
        new_content = await generate_llm_completion(
            ai_cfg["provider"],
            ai_cfg["api_key"],
            ai_cfg["model_name"],
            system_prompt,
            user_prompt,
            json_mode=False,
            protocol=ai_cfg["protocol"],
            base_url=ai_cfg["base_url"],
        )
    except LLMInvocationError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    if not new_content or not new_content.strip():
        raise HTTPException(status_code=502, detail="El proveedor de IA devolvió una síntesis vacía.")

    if not existing_ctx:
        ctx = HelpDeskContext(help_desk_id=desk.id, content=new_content, version=1)
        db.add(ctx)
    else:
        ctx = existing_ctx
        ctx.content = new_content
        ctx.version += 1
        ctx.updated_at = utcnow()

    db.commit()
    db.refresh(ctx)

    return RetrospectiveIngestResponse(
        success=True,
        processed_tickets=len(tickets),
        version=ctx.version,
        message=f"Ingesta retrospectiva finalizada con éxito. Se procesaron {len(tickets)} tickets históricos.",
        context_preview=new_content[:300] + ("..." if len(new_content) > 300 else ""),
    )


@router.post("/ai/refine-ticket", response_model=AIRefineTicketResponse)
async def refine_ticket(
    slug: str,
    payload: AIRefineTicketRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ai_cfg = check_feature_permission(desk, member, "radicacion_asistida", db)

    desc = payload.description.strip()
    categories = db.query(Category).filter(Category.help_desk_id == desk.id).all()
    priorities = db.query(Priority).filter(Priority.help_desk_id == desk.id).all()
    ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()

    cats_json = [{"id": c.id, "name": c.name, "description": c.description} for c in categories]
    prios_json = [{"id": p.id, "name": p.name, "level": p.level} for p in priorities]
    system_prompt = (
        "Eres un asistente de triaje de mesas de ayuda. "
        "Devuelve un JSON con las claves exactas: "
        "'suggested_title' (máximo 90 caracteres, claro y profesional), "
        "'suggested_category_id' (entero de la lista o null), "
        "'suggested_priority_id' (entero de la lista o null), "
        "'analysis' (explicación breve en español de 1-2 oraciones)."
    )
    user_prompt = (
        f"Mesa: {desk.name}\n"
        f"Contexto organizacional:\n{(ctx.content[:1500] if ctx else '')}\n\n"
        f"Categorías disponibles: {cats_json}\n"
        f"Prioridades disponibles: {prios_json}\n\n"
        f"Descripción del solicitante:\n{desc}"
    )
    try:
        raw = await generate_llm_completion(
            ai_cfg["provider"],
            ai_cfg["api_key"],
            ai_cfg["model_name"],
            system_prompt,
            user_prompt,
            json_mode=True,
            protocol=ai_cfg["protocol"],
            base_url=ai_cfg["base_url"],
        )
        parsed = parse_json_response(raw)
    except LLMInvocationError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Respuesta estructurada inválida del proveedor de IA: {exc}")

    valid_cat_ids = {c.id for c in categories}
    valid_prio_ids = {p.id for p in priorities}
    cat_id = parsed.get("suggested_category_id")
    prio_id = parsed.get("suggested_priority_id")
    return AIRefineTicketResponse(
        suggested_title=str(parsed.get("suggested_title") or "Solicitud Técnica de Soporte")[:180],
        suggested_category_id=cat_id if cat_id in valid_cat_ids else (categories[0].id if categories else None),
        suggested_priority_id=prio_id if prio_id in valid_prio_ids else (priorities[0].id if priorities else None),
        analysis=str(parsed.get("analysis") or f"Análisis generado con {ai_cfg['model_name']}."),
    )


# --- Governance & AI Feature Toggles Endpoints ---
@router.get("/ai/toggles", response_model=List[AIFeatureToggleItem])
def get_desk_ai_toggles(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    toggles = ensure_feature_toggles(desk.id, db)

    result = []
    for t in toggles:
        meta = FEATURE_METADATA.get(
            t.feature_name,
            {
                "label": t.feature_name.replace("_", " ").title(),
                "description": "Configuración de IA para este módulo.",
            },
        )
        result.append(
            AIFeatureToggleItem(
                id=t.id,
                help_desk_id=t.help_desk_id,
                feature_name=t.feature_name,
                feature_label=meta["label"],
                description=meta["description"],
                role_requester=t.role_requester,
                role_agent=t.role_agent,
                role_admin=t.role_admin,
                is_enabled=t.is_enabled,
            )
        )
    return result


@router.put("/ai/toggles", response_model=List[AIFeatureToggleItem])
def update_desk_ai_toggles(
    slug: str,
    payload: AIFeatureTogglesUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    if any(u.is_enabled is True for u in payload.toggles) and not get_desk_active_ai_config(desk.id, db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes activar módulos de IA sin tener una API Key configurada en la Bóveda BYOK de esta mesa.",
        )

    ensure_feature_toggles(desk.id, db)
    for update in payload.toggles:
        toggle = (
            db.query(AIFeatureToggle)
            .filter(
                AIFeatureToggle.help_desk_id == desk.id,
                AIFeatureToggle.feature_name == update.feature_name,
            )
            .first()
        )
        if toggle:
            if update.is_enabled is not None:
                toggle.is_enabled = update.is_enabled
            if update.role_requester is not None:
                toggle.role_requester = update.role_requester
            if update.role_agent is not None:
                toggle.role_agent = update.role_agent
            if update.role_admin is not None:
                toggle.role_admin = update.role_admin

    db.commit()
    return get_desk_ai_toggles(slug, current_user, db)


# --- Copilot Endpoints ---
@router.post("/tickets/{ticket_code}/copilot/suggest-reply", response_model=CopilotSuggestionResponse)
async def copilot_suggest_reply(
    slug: str,
    ticket_code: str,
    body: Optional[CopilotReplyRequest] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])
    ai_cfg = check_feature_permission(desk, member, "copiloto_respuestas", db)

    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    requester = db.query(User).filter(User.id == ticket.requester_id).first()
    category = db.query(Category).filter(Category.id == ticket.category_id).first()
    ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
    comments = (
        db.query(TicketComment)
        .filter(TicketComment.ticket_id == ticket.id)
        .order_by(TicketComment.created_at.asc())
        .all()
    )

    requester_name = requester.full_name if requester else "Estimado usuario"
    tone = body.tone if body and body.tone else "empathetic"

    thread_lines = []
    for c in comments[-10:]:
        author = db.query(User).filter(User.id == c.user_id).first()
        tag = "[INTERNO]" if c.is_internal else "[PÚBLICO]"
        thread_lines.append(f"{tag} {author.full_name if author else 'Usuario'}: {c.message}")
    tone_desc = {
        "empathetic": "cálido, empático y claro para el usuario final",
        "technical": "técnico, preciso y directo con pasos verificables",
        "concise": "breve, ejecutivo y directo al grano",
    }.get(tone, "empático y profesional")

    system_prompt = (
        f"Eres el copiloto de soporte técnico de '{desk.name}'. "
        f"Redacta una propuesta de respuesta pública en español con tono {tone_desc}. "
        "Básate en la memoria organizacional provista y en el hilo del ticket. No inventes credenciales ni URLs."
    )
    user_prompt = (
        f"Solicitante: {requester_name}\n"
        f"Ticket [{ticket.ticket_code}] - {ticket.title} (Categoría: {category.name if category else 'General'})\n"
        f"Descripción:\n{ticket.description}\n\n"
        f"Hilo de conversación:\n{chr(10).join(thread_lines) or 'Sin respuestas previas.'}\n\n"
        f"Memoria Organizacional:\n{(ctx.content[:2200] if ctx else '')}"
    )
    try:
        reply_text = await generate_llm_completion(
            ai_cfg["provider"],
            ai_cfg["api_key"],
            ai_cfg["model_name"],
            system_prompt,
            user_prompt,
            json_mode=False,
            protocol=ai_cfg["protocol"],
            base_url=ai_cfg["base_url"],
        )
    except LLMInvocationError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    if not reply_text or not reply_text.strip():
        raise HTTPException(status_code=502, detail="El proveedor de IA devolvió una respuesta vacía.")

    return CopilotSuggestionResponse(
        suggested_reply=reply_text,
        explanation=f"Generado en vivo con {ai_cfg['provider'].upper()} ({ai_cfg['model_name']}) usando la memoria v{ctx.version if ctx else 1}.",
        source=f"{ai_cfg['provider'].upper()} • {ai_cfg['model_name']} (Context v{ctx.version if ctx else 1})",
    )


@router.post("/tickets/{ticket_code}/copilot/diagnose", response_model=CopilotDiagnosisResponse)
async def copilot_diagnose(
    slug: str,
    ticket_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])
    ai_cfg = check_feature_permission(desk, member, "diagnostico_casos", db)

    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    priority = db.query(Priority).filter(Priority.id == ticket.priority_id).first() if ticket.priority_id else None
    sla_hours = priority.sla_resolution_hours if priority else 24

    history = _find_similar_resolved_tickets(desk.id, ticket, db, limit=5)
    similar_cases = [f"[{t.ticket_code}] {t.title}" for t in history] if history else ["Sin incidencias históricas similares cerradas aún"]

    ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
    system_prompt = (
        "Eres un especialista senior de diagnóstico de causa raíz en TI. "
        "Responde en JSON con las claves exactas: "
        "'diagnosis' (párrafo técnico claro en español), "
        "'recommended_steps' (lista de 3 a 5 pasos concretos en español), "
        "'similar_cases' (lista de strings usando los códigos relevantes provistos)."
    )
    user_prompt = (
        f"Ticket [{ticket.ticket_code}] - {ticket.title} (SLA resolución: {sla_hours}h)\n"
        f"Descripción:\n{ticket.description}\n\n"
        f"Casos resueltos similares en esta mesa:\n{chr(10).join(similar_cases)}\n\n"
        f"Memoria Organizacional:\n{(ctx.content[:2000] if ctx else '')}"
    )
    try:
        raw = await generate_llm_completion(
            ai_cfg["provider"],
            ai_cfg["api_key"],
            ai_cfg["model_name"],
            system_prompt,
            user_prompt,
            json_mode=True,
            protocol=ai_cfg["protocol"],
            base_url=ai_cfg["base_url"],
        )
        parsed = parse_json_response(raw)
    except LLMInvocationError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Respuesta estructurada inválida del proveedor de IA: {exc}")

    steps_list = parsed.get("recommended_steps") or []
    sim_list = parsed.get("similar_cases") or similar_cases
    return CopilotDiagnosisResponse(
        diagnosis=str(parsed.get("diagnosis") or "Diagnóstico técnico generado."),
        recommended_steps=[str(s) for s in steps_list] or ["Verificar causa raíz con el solicitante."],
        similar_cases=[str(s) for s in sim_list],
    )


@router.post("/tickets/{ticket_code}/copilot/summary", response_model=CopilotSummaryResponse)
async def copilot_summary(
    slug: str,
    ticket_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    # Prevent IDOR: requesters can only summarize their own tickets
    if member.role == "requester" and ticket.requester_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para resumir un caso ajeno",
        )

    ai_cfg = check_feature_permission(desk, member, "resumen_ejecutivo", db)

    comments_q = db.query(TicketComment).filter(TicketComment.ticket_id == ticket.id)
    if member.role == "requester":
        comments_q = comments_q.filter(TicketComment.is_internal == False)
    comments = comments_q.order_by(TicketComment.created_at.asc()).all()

    requester = db.query(User).filter(User.id == ticket.requester_id).first()

    thread_lines = []
    for c in comments:
        author = db.query(User).filter(User.id == c.user_id).first()
        thread_lines.append(f"- {author.full_name if author else 'Usuario'}: {c.message}")
    system_prompt = (
        "Eres un asistente ejecutivo de soporte. Resume el caso y su hilo en JSON con las claves exactas: "
        "'summary' (resumen claro de 2-3 frases en español) y 'key_points' (lista de 3 a 5 viñetas clave)."
    )
    user_prompt = (
        f"Ticket [{ticket.ticket_code}] {ticket.title} (Estado: {ticket.status})\n"
        f"Solicitante: {requester.full_name if requester else 'Usuario'}\n"
        f"Descripción: {ticket.description}\n\n"
        f"Comentarios ({len(comments)}):\n{chr(10).join(thread_lines) or 'Sin comentarios.'}"
    )
    try:
        raw = await generate_llm_completion(
            ai_cfg["provider"],
            ai_cfg["api_key"],
            ai_cfg["model_name"],
            system_prompt,
            user_prompt,
            json_mode=True,
            protocol=ai_cfg["protocol"],
            base_url=ai_cfg["base_url"],
        )
        parsed = parse_json_response(raw)
    except LLMInvocationError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Respuesta estructurada inválida del proveedor de IA: {exc}")

    pts = parsed.get("key_points") or []
    return CopilotSummaryResponse(
        summary=str(parsed.get("summary") or "Resumen ejecutivo generado."),
        key_points=[str(p) for p in pts] or [f"Problema Principal: {ticket.title}"],
    )
