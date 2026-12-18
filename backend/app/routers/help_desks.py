import datetime
import secrets
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.deps import get_desk_and_membership
from app.models import (
    AIFeatureToggle,
    Category,
    HelpDesk,
    HelpDeskContext,
    HelpDeskInvitation,
    HelpDeskMember,
    Priority,
    Ticket,
    User,
    UserAICredential,
)
from app.rate_limit import rate_limit
from app.routers.ai_context import FEATURE_METADATA
from app.routers.tickets import compute_ticket_sla
from app.schemas import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
    DailyMetricPoint,
    DeskMetricsResponse,
    HelpDeskCreateWizard,
    HelpDeskListItem,
    HelpDeskMemberResponse,
    HelpDeskMemberUpdate,
    HelpDeskResponse,
    HelpDeskUpdate,
    InvitationCreate,
    InvitationPreviewResponse,
    InvitationResponse,
    JoinDeskRequest,
    JoinDeskResponse,
    OverviewMetricsResponse,
    PriorityCreate,
    PriorityResponse,
    PriorityUpdate,
)
from app.utils import utcnow

router = APIRouter(prefix="/desks", tags=["Help Desks (Mesas de Ayuda)"])

DEFAULT_CATEGORIES = [
    {"name": "Hardware & Equipos", "description": "Fallas físicas en estaciones de trabajo y periféricos", "color": "#f43f5e", "icon": "Cpu"},
    {"name": "Software & Licencias", "description": "Instalación, fallas y actualización de sistemas", "color": "#e11d48", "icon": "Layers"},
    {"name": "Redes & Conectividad", "description": "Acceso a internet, VPN y servicios de red", "color": "#fb7185", "icon": "Wifi"},
    {"name": "Accesos & Seguridad", "description": "Cuentas corporativas, permisos y contraseñas", "color": "#71717a", "icon": "Shield"},
]

DEFAULT_PRIORITIES = [
    {"name": "Baja", "level": 1, "color": "#71717a", "sla_response_hours": 24, "sla_resolution_hours": 72},
    {"name": "Media", "level": 2, "color": "#a1a1aa", "sla_response_hours": 8, "sla_resolution_hours": 24},
    {"name": "Alta", "level": 3, "color": "#fb7185", "sla_response_hours": 4, "sla_resolution_hours": 12},
    {"name": "Crítica", "level": 4, "color": "#f43f5e", "sla_response_hours": 1, "sla_resolution_hours": 4},
]

DAY_NAMES_ES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def check_desk_ai_active(desk_id: int, desk_is_ai_enabled: bool, db: Session) -> bool:
    if not desk_is_ai_enabled:
        return False
    cred = (
        db.query(UserAICredential)
        .filter(
            UserAICredential.help_desk_id == desk_id,
            UserAICredential.is_active == True,
        )
        .first()
    )
    return cred is not None


def _compute_real_sla_rate(tickets: List[Ticket], now: Optional[datetime.datetime] = None) -> float:
    if now is None:
        now = utcnow()
    evaluated = 0
    compliant = 0
    for t in tickets:
        info = compute_ticket_sla(t, t.priority, now)
        s = info["sla_status"]
        if s == "no_sla":
            continue
        evaluated += 1
        if s in ("on_time", "at_risk", "met", "paused"):
            compliant += 1
    if evaluated == 0:
        return 100.0
    return round((compliant / evaluated) * 100.0, 1)


def _compute_weekly_trend(tickets: List[Ticket], now: Optional[datetime.datetime] = None) -> List[DailyMetricPoint]:
    if now is None:
        now = utcnow()
    today = now.date()
    days = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]
    rec_map: Dict[datetime.date, int] = {d: 0 for d in days}
    res_map: Dict[datetime.date, int] = {d: 0 for d in days}

    for t in tickets:
        c_date = t.created_at.date()
        if c_date in rec_map:
            rec_map[c_date] += 1
        if t.resolved_at:
            r_date = t.resolved_at.date()
            if r_date in res_map:
                res_map[r_date] += 1

    return [
        DailyMetricPoint(
            date=d.isoformat(),
            day=DAY_NAMES_ES[d.weekday()],
            received=rec_map[d],
            resolved=res_map[d],
        )
        for d in days
    ]


def build_help_desk_response(desk: HelpDesk, member_role: str, db: Session, user_id: Optional[int] = None) -> HelpDeskResponse:
    cats = db.query(Category).filter(Category.help_desk_id == desk.id).order_by(Category.id.asc()).all()
    priors = db.query(Priority).filter(Priority.help_desk_id == desk.id).order_by(Priority.level.asc()).all()
    is_active_ai = check_desk_ai_active(desk.id, desk.is_ai_enabled, db)
    return HelpDeskResponse(
        id=desk.id,
        name=desk.name,
        slug=desk.slug,
        description=desk.description,
        is_ai_enabled=desk.is_ai_enabled,
        is_ai_active=is_active_ai,
        created_at=desk.created_at,
        categories=[CategoryResponse.model_validate(c) for c in cats],
        priorities=[PriorityResponse.model_validate(p) for p in priors],
        user_role=member_role,
        is_owner=(user_id is not None and desk.owner_id == user_id),
    )


def extract_code_from_input(raw: str) -> str:
    raw = raw.strip()
    if "?join=" in raw:
        raw = raw.split("?join=")[-1]
    elif "/" in raw:
        raw = raw.split("/")[-1]
    if "&" in raw:
        raw = raw.split("&")[0]
    return raw.strip()


@router.get("", response_model=List[HelpDeskListItem])
def list_my_help_desks(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = (
        db.query(HelpDeskMember)
        .options(joinedload(HelpDeskMember.help_desk))
        .filter(
            HelpDeskMember.user_id == current_user.id,
            HelpDeskMember.is_active == True,
        )
        .all()
    )
    results = []
    now = utcnow()

    for m in memberships:
        desk = m.help_desk
        members_count = (
            db.query(HelpDeskMember)
            .filter(
                HelpDeskMember.help_desk_id == desk.id,
                HelpDeskMember.is_active == True,
            )
            .count()
        )
        tickets_q = (
            db.query(Ticket)
            .options(joinedload(Ticket.priority))
            .filter(Ticket.help_desk_id == desk.id)
        )
        if m.role == "requester":
            tickets_q = tickets_q.filter(Ticket.requester_id == current_user.id)
        desk_tickets = tickets_q.all()

        sla_rate = _compute_real_sla_rate(desk_tickets, now)
        is_active_ai = check_desk_ai_active(desk.id, desk.is_ai_enabled, db)

        results.append(
            HelpDeskListItem(
                id=desk.id,
                name=desk.name,
                slug=desk.slug,
                description=desk.description,
                is_ai_enabled=desk.is_ai_enabled,
                is_ai_active=is_active_ai,
                role=m.role,
                members_count=members_count,
                tickets_count=len(desk_tickets),
                sla_compliance_rate=sla_rate,
                created_at=desk.created_at,
            )
        )

    return results


@router.get("/metrics/overview", response_model=OverviewMetricsResponse)
def get_overview_metrics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.user_id == current_user.id,
            HelpDeskMember.is_active == True,
        )
        .all()
    )
    if not memberships:
        return OverviewMetricsResponse(
            total_desks=0,
            total_tickets=0,
            open_tickets=0,
            resolved_tickets=0,
            sla_compliance_rate=100.0,
            avg_csat=None,
            weekly_trend=_compute_weekly_trend([]),
        )

    all_tickets: List[Ticket] = []
    for m in memberships:
        q = (
            db.query(Ticket)
            .options(joinedload(Ticket.priority))
            .filter(Ticket.help_desk_id == m.help_desk_id)
        )
        if m.role == "requester":
            q = q.filter(Ticket.requester_id == current_user.id)
        all_tickets.extend(q.all())

    now = utcnow()
    open_tickets = sum(1 for t in all_tickets if t.status in ("open", "in_progress", "waiting"))
    resolved_tickets = sum(1 for t in all_tickets if t.status in ("resolved", "closed"))
    csat_scores = [t.csat_rating for t in all_tickets if t.csat_rating is not None]
    avg_csat = round(sum(csat_scores) / len(csat_scores), 2) if csat_scores else None

    return OverviewMetricsResponse(
        total_desks=len(memberships),
        total_tickets=len(all_tickets),
        open_tickets=open_tickets,
        resolved_tickets=resolved_tickets,
        sla_compliance_rate=_compute_real_sla_rate(all_tickets, now),
        avg_csat=avg_csat,
        weekly_trend=_compute_weekly_trend(all_tickets, now),
    )


@router.post("/wizard", response_model=HelpDeskResponse, status_code=status.HTTP_201_CREATED)
def create_help_desk_wizard(
    data: HelpDeskCreateWizard,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(HelpDesk).filter(HelpDesk.slug == data.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El identificador (slug) '{data.slug}' ya se encuentra en uso por otra mesa de ayuda.",
        )

    global_cred = None
    if data.enable_ai:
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
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No puedes crear una mesa de ayuda con IA activada sin configurar primero una API Key Global válida. Créala en modo manual o configura tu IA Global primero.",
            )

    desk = HelpDesk(
        name=data.name,
        slug=data.slug,
        description=data.description,
        owner_id=current_user.id,
        is_ai_enabled=data.enable_ai,
    )
    db.add(desk)
    db.flush()

    if data.enable_ai and global_cred:
        db.add(
            UserAICredential(
                user_id=current_user.id,
                help_desk_id=desk.id,
                provider=global_cred.provider,
                protocol=global_cred.protocol,
                base_url=global_cred.base_url,
                encrypted_api_key=global_cred.encrypted_api_key,
                model_name=global_cred.model_name,
                latency_ms=global_cred.latency_ms,
                is_active=True,
            )
        )

    member = HelpDeskMember(
        help_desk_id=desk.id,
        user_id=current_user.id,
        role="admin",
        is_active=True,
    )
    db.add(member)

    cats_to_create = data.categories if data.categories else [CategoryCreate(**c) for c in DEFAULT_CATEGORIES]
    for c in cats_to_create:
        db.add(
            Category(
                help_desk_id=desk.id,
                name=c.name,
                description=c.description,
                color=c.color,
                icon=c.icon,
            )
        )

    priors_to_create = data.priorities if data.priorities else [PriorityCreate(**p) for p in DEFAULT_PRIORITIES]
    for p in priors_to_create:
        db.add(
            Priority(
                help_desk_id=desk.id,
                name=p.name,
                level=p.level,
                color=p.color,
                sla_response_hours=p.sla_response_hours,
                sla_resolution_hours=p.sla_resolution_hours,
            )
        )

    context = HelpDeskContext(
        help_desk_id=desk.id,
        content=(
            f"# Memoria y Contexto Organizacional: {desk.name}\n\n"
            f"**Descripción:** {desk.description or 'Mesa de ayuda técnica general.'}\n\n"
            f"## Políticas de Soporte\n"
            f"- Tiempo de respuesta estándar según criticidad.\n"
            f"- Canales de atención habilitados.\n"
        ),
        version=1,
    )
    db.add(context)

    for fname, meta in FEATURE_METADATA.items():
        db.add(
            AIFeatureToggle(
                help_desk_id=desk.id,
                feature_name=fname,
                role_requester=meta["default_requester"],
                role_agent=meta["default_agent"],
                role_admin=meta["default_admin"],
                is_enabled=True,
            )
        )

    default_invite = HelpDeskInvitation(
        help_desk_id=desk.id,
        code=f"inv_{secrets.token_hex(6)}",
        role="requester",
        label="Enlace General de Empleados / Usuarios",
        created_by_id=current_user.id,
        is_active=True,
    )
    db.add(default_invite)

    db.commit()
    db.refresh(desk)

    return build_help_desk_response(desk, "admin", db, current_user.id)


@router.get("/invitations/preview/{code}", response_model=InvitationPreviewResponse, dependencies=[Depends(rate_limit(30, 60))])
def preview_invitation(code: str, db: Session = Depends(get_db)):
    clean_code = extract_code_from_input(code)
    inv = db.query(HelpDeskInvitation).filter(HelpDeskInvitation.code == clean_code).first()
    if not inv:
        raise HTTPException(status_code=404, detail="El enlace o código de invitación no existe")

    if not inv.is_active:
        return InvitationPreviewResponse(
            valid=False,
            code=clean_code,
            help_desk_name=inv.help_desk.name,
            help_desk_slug=inv.help_desk.slug,
            role=inv.role,
            label=inv.label,
            message="Este enlace de invitación ha sido desactivado por la organización",
        )

    if inv.expires_at and utcnow() > inv.expires_at:
        return InvitationPreviewResponse(
            valid=False,
            code=clean_code,
            help_desk_name=inv.help_desk.name,
            help_desk_slug=inv.help_desk.slug,
            role=inv.role,
            label=inv.label,
            message="Este enlace de invitación ha expirado",
        )

    if inv.max_uses and inv.uses_count >= inv.max_uses:
        return InvitationPreviewResponse(
            valid=False,
            code=clean_code,
            help_desk_name=inv.help_desk.name,
            help_desk_slug=inv.help_desk.slug,
            role=inv.role,
            label=inv.label,
            message="Este enlace de invitación alcanzó el límite máximo de usos permitido",
        )

    return InvitationPreviewResponse(
        valid=True,
        code=clean_code,
        help_desk_name=inv.help_desk.name,
        help_desk_slug=inv.help_desk.slug,
        role=inv.role,
        label=inv.label,
        message=f"Invitación válida para unirse como {inv.role.capitalize()}",
    )


@router.post("/join", response_model=JoinDeskResponse)
def join_help_desk(
    payload: JoinDeskRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    code = extract_code_from_input(payload.code)
    inv = db.query(HelpDeskInvitation).filter(HelpDeskInvitation.code == code).first()
    if not inv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El código o enlace de invitación no es válido",
        )

    if not inv.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este enlace de invitación ha sido desactivado por el administrador",
        )

    if inv.expires_at and utcnow() > inv.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El enlace de invitación ha expirado",
        )

    if inv.max_uses and inv.uses_count >= inv.max_uses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este enlace de invitación ha alcanzado su límite máximo de usos",
        )

    desk = inv.help_desk
    member = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.help_desk_id == desk.id,
            HelpDeskMember.user_id == current_user.id,
        )
        .first()
    )

    if member:
        if not member.is_active:
            member.is_active = True
            member.role = inv.role
            inv.uses_count += 1
            db.commit()
            msg = f"Tu cuenta en '{desk.name}' ha sido reactivada con rol de {inv.role.capitalize()}."
        else:
            msg = f"Ya eres miembro activo de '{desk.name}' con rol de {member.role.capitalize()}."
        desk_resp = build_help_desk_response(desk, member.role, db, current_user.id)
        return JoinDeskResponse(message=msg, role=member.role, desk=desk_resp)

    new_member = HelpDeskMember(
        help_desk_id=desk.id,
        user_id=current_user.id,
        role=inv.role,
        is_active=True,
    )
    db.add(new_member)
    inv.uses_count += 1
    db.commit()

    desk_resp = build_help_desk_response(desk, inv.role, db, current_user.id)
    role_label = "Soporte (Agente)" if inv.role == "agent" else ("Administrador" if inv.role == "admin" else "Usuario / Empleado")
    return JoinDeskResponse(
        message=f"¡Te has unido exitosamente a '{desk.name}' como {role_label}!",
        role=inv.role,
        desk=desk_resp,
    )


@router.get("/{slug}", response_model=HelpDeskResponse)
def get_help_desk(slug: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    return build_help_desk_response(desk, member.role, db, current_user.id)


@router.patch("/{slug}", response_model=HelpDeskResponse)
def update_help_desk(
    slug: str,
    payload: HelpDeskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    if payload.name is not None:
        desk.name = payload.name.strip()
    if payload.description is not None:
        desk.description = payload.description.strip()
    db.commit()
    db.refresh(desk)
    return build_help_desk_response(desk, member.role, db, current_user.id)


@router.delete("/{slug}")
def delete_help_desk(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    if desk.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el propietario creador de la mesa de ayuda puede eliminarla",
        )
    db.delete(desk)
    db.commit()
    return {"message": f"Mesa de ayuda '{desk.name}' eliminada exitosamente"}


@router.get("/{slug}/metrics", response_model=DeskMetricsResponse)
def get_desk_metrics(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    q = (
        db.query(Ticket)
        .options(joinedload(Ticket.priority))
        .filter(Ticket.help_desk_id == desk.id)
    )
    if member.role == "requester":
        q = q.filter(Ticket.requester_id == current_user.id)
    tickets = q.all()

    now = utcnow()
    first_resp_hours = [
        (t.first_response_at - t.created_at).total_seconds() / 3600.0
        for t in tickets
        if t.first_response_at and t.first_response_at >= t.created_at
    ]
    avg_first_resp = round(sum(first_resp_hours) / len(first_resp_hours), 2) if first_resp_hours else None
    csats = [t.csat_rating for t in tickets if t.csat_rating is not None]
    avg_csat = round(sum(csats) / len(csats), 2) if csats else None

    return DeskMetricsResponse(
        total_tickets=len(tickets),
        open_count=sum(1 for t in tickets if t.status == "open"),
        in_progress_count=sum(1 for t in tickets if t.status == "in_progress"),
        waiting_count=sum(1 for t in tickets if t.status == "waiting"),
        resolved_count=sum(1 for t in tickets if t.status == "resolved"),
        closed_count=sum(1 for t in tickets if t.status == "closed"),
        unassigned_priority_count=sum(1 for t in tickets if not t.priority_id),
        sla_compliance_rate=_compute_real_sla_rate(tickets, now),
        avg_first_response_hours=avg_first_resp,
        avg_csat=avg_csat,
        weekly_trend=_compute_weekly_trend(tickets, now),
    )


@router.patch("/{slug}/ai-toggle", response_model=HelpDeskResponse)
def toggle_ai(slug: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    desk, member = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    if not desk.is_ai_enabled:
        active_cred = (
            db.query(UserAICredential)
            .filter(
                UserAICredential.help_desk_id == desk.id,
                UserAICredential.is_active == True,
            )
            .first()
        )
        if not active_cred:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede activar la IA sin una API Key configurada. Conecta una API Key válida en la Bóveda BYOK de esta mesa primero.",
            )
    desk.is_ai_enabled = not desk.is_ai_enabled
    db.commit()
    db.refresh(desk)
    return build_help_desk_response(desk, member.role, db, current_user.id)


# --- Categories & Priorities CRUD ---
@router.post("/{slug}/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    slug: str,
    payload: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    cat = Category(
        help_desk_id=desk.id,
        name=payload.name.strip(),
        description=payload.description.strip() if payload.description else None,
        color=payload.color,
        icon=payload.icon,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CategoryResponse.model_validate(cat)


@router.patch("/{slug}/categories/{cat_id}", response_model=CategoryResponse)
def update_category(
    slug: str,
    cat_id: int,
    payload: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    cat = db.query(Category).filter(Category.id == cat_id, Category.help_desk_id == desk.id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    if payload.name is not None:
        cat.name = payload.name.strip()
    if payload.description is not None:
        cat.description = payload.description.strip()
    if payload.color is not None:
        cat.color = payload.color
    if payload.icon is not None:
        cat.icon = payload.icon
    db.commit()
    db.refresh(cat)
    return CategoryResponse.model_validate(cat)


@router.delete("/{slug}/categories/{cat_id}")
def delete_category(
    slug: str,
    cat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    cat = db.query(Category).filter(Category.id == cat_id, Category.help_desk_id == desk.id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    db.query(Ticket).filter(Ticket.category_id == cat.id).update({"category_id": None})
    db.delete(cat)
    db.commit()
    return {"message": "Categoría eliminada exitosamente"}


@router.post("/{slug}/priorities", response_model=PriorityResponse, status_code=status.HTTP_201_CREATED)
def create_priority(
    slug: str,
    payload: PriorityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    prio = Priority(
        help_desk_id=desk.id,
        name=payload.name.strip(),
        level=payload.level,
        color=payload.color,
        sla_response_hours=payload.sla_response_hours,
        sla_resolution_hours=payload.sla_resolution_hours,
    )
    db.add(prio)
    db.commit()
    db.refresh(prio)
    return PriorityResponse.model_validate(prio)


@router.patch("/{slug}/priorities/{prio_id}", response_model=PriorityResponse)
def update_priority(
    slug: str,
    prio_id: int,
    payload: PriorityUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    prio = db.query(Priority).filter(Priority.id == prio_id, Priority.help_desk_id == desk.id).first()
    if not prio:
        raise HTTPException(status_code=404, detail="Prioridad no encontrada")
    if payload.name is not None:
        prio.name = payload.name.strip()
    if payload.level is not None:
        prio.level = payload.level
    if payload.color is not None:
        prio.color = payload.color
    if payload.sla_response_hours is not None:
        prio.sla_response_hours = payload.sla_response_hours
    if payload.sla_resolution_hours is not None:
        prio.sla_resolution_hours = payload.sla_resolution_hours
    db.commit()
    db.refresh(prio)
    return PriorityResponse.model_validate(prio)


@router.delete("/{slug}/priorities/{prio_id}")
def delete_priority(
    slug: str,
    prio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])
    prio = db.query(Priority).filter(Priority.id == prio_id, Priority.help_desk_id == desk.id).first()
    if not prio:
        raise HTTPException(status_code=404, detail="Prioridad no encontrada")
    db.query(Ticket).filter(Ticket.priority_id == prio.id).update({"priority_id": None})
    db.delete(prio)
    db.commit()
    return {"message": "Prioridad eliminada exitosamente"}


# --- Member Management Endpoints ---
@router.get("/{slug}/members", response_model=List[HelpDeskMemberResponse])
def list_help_desk_members(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])

    members = (
        db.query(HelpDeskMember)
        .options(joinedload(HelpDeskMember.user))
        .filter(HelpDeskMember.help_desk_id == desk.id)
        .all()
    )
    return [
        HelpDeskMemberResponse(
            id=m.id,
            user_id=m.user.id,
            email=m.user.email,
            full_name=m.user.full_name,
            role=m.role,
            is_active=m.is_active,
            created_at=m.created_at,
        )
        for m in members
    ]


@router.patch("/{slug}/members/{user_id}", response_model=HelpDeskMemberResponse)
def update_help_desk_member(
    slug: str,
    user_id: int,
    payload: HelpDeskMemberUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    target_member = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.help_desk_id == desk.id,
            HelpDeskMember.user_id == user_id,
        )
        .first()
    )
    if not target_member:
        raise HTTPException(status_code=404, detail="El usuario no pertenece a esta mesa de ayuda")

    if desk.owner_id == target_member.user_id:
        if payload.role and payload.role != "admin":
            raise HTTPException(status_code=400, detail="No se puede degradar el rol del Propietario de la mesa de ayuda")
        if payload.is_active is False:
            raise HTTPException(status_code=400, detail="No se puede desactivar al Propietario de la mesa de ayuda")

    if target_member.role == "admin" and (payload.is_active is False or (payload.role and payload.role != "admin")):
        active_admins_count = (
            db.query(HelpDeskMember)
            .filter(
                HelpDeskMember.help_desk_id == desk.id,
                HelpDeskMember.role == "admin",
                HelpDeskMember.is_active == True,
            )
            .count()
        )
        if active_admins_count <= 1:
            raise HTTPException(status_code=400, detail="No se puede desactivar ni degradar al único administrador activo de la mesa")

    if payload.role is not None:
        target_member.role = payload.role
    if payload.is_active is not None:
        target_member.is_active = payload.is_active

    db.commit()
    db.refresh(target_member)

    u = target_member.user
    return HelpDeskMemberResponse(
        id=target_member.id,
        user_id=u.id,
        email=u.email,
        full_name=u.full_name,
        role=target_member.role,
        is_active=target_member.is_active,
        created_at=target_member.created_at,
    )


@router.delete("/{slug}/members/{user_id}")
def remove_help_desk_member(
    slug: str,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    target_member = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.help_desk_id == desk.id,
            HelpDeskMember.user_id == user_id,
        )
        .first()
    )
    if not target_member:
        raise HTTPException(status_code=404, detail="El usuario no pertenece a esta mesa de ayuda")

    if desk.owner_id == target_member.user_id:
        raise HTTPException(status_code=400, detail="No se puede eliminar al Propietario de la mesa de ayuda")

    if target_member.role == "admin":
        active_admins_count = (
            db.query(HelpDeskMember)
            .filter(
                HelpDeskMember.help_desk_id == desk.id,
                HelpDeskMember.role == "admin",
                HelpDeskMember.is_active == True,
            )
            .count()
        )
        if active_admins_count <= 1:
            raise HTTPException(status_code=400, detail="No se puede eliminar al único administrador de la mesa")

    db.delete(target_member)
    db.commit()

    return {"message": "Usuario eliminado exitosamente de la mesa de ayuda"}


# --- Custom Invitation Links Endpoints ---
@router.post("/{slug}/invitations", response_model=InvitationResponse, status_code=status.HTTP_201_CREATED)
def create_invitation(
    slug: str,
    payload: InvitationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    code = f"inv_{secrets.token_hex(6)}"
    expires_at = None
    if payload.expires_days:
        expires_at = utcnow() + datetime.timedelta(days=payload.expires_days)

    label = payload.label or f"Enlace para {payload.role.capitalize()}"

    inv = HelpDeskInvitation(
        help_desk_id=desk.id,
        code=code,
        role=payload.role,
        label=label,
        created_by_id=current_user.id,
        is_active=True,
        max_uses=payload.max_uses,
        uses_count=0,
        expires_at=expires_at,
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    return InvitationResponse(
        id=inv.id,
        help_desk_id=inv.help_desk_id,
        code=inv.code,
        role=inv.role,
        label=inv.label,
        is_active=inv.is_active,
        max_uses=inv.max_uses,
        uses_count=inv.uses_count,
        expires_at=inv.expires_at,
        created_at=inv.created_at,
        invite_url=f"/join/{inv.code}",
    )


@router.get("/{slug}/invitations", response_model=List[InvitationResponse])
def list_invitations(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    invitations = (
        db.query(HelpDeskInvitation)
        .filter(HelpDeskInvitation.help_desk_id == desk.id)
        .order_by(HelpDeskInvitation.created_at.desc())
        .all()
    )

    return [
        InvitationResponse(
            id=inv.id,
            help_desk_id=inv.help_desk_id,
            code=inv.code,
            role=inv.role,
            label=inv.label,
            is_active=inv.is_active,
            max_uses=inv.max_uses,
            uses_count=inv.uses_count,
            expires_at=inv.expires_at,
            created_at=inv.created_at,
            invite_url=f"/join/{inv.code}",
        )
        for inv in invitations
    ]


@router.patch("/{slug}/invitations/{invitation_id}/toggle", response_model=InvitationResponse)
def toggle_invitation(
    slug: str,
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    inv = (
        db.query(HelpDeskInvitation)
        .filter(
            HelpDeskInvitation.id == invitation_id,
            HelpDeskInvitation.help_desk_id == desk.id,
        )
        .first()
    )
    if not inv:
        raise HTTPException(status_code=404, detail="Enlace de invitación no encontrado")

    inv.is_active = not inv.is_active
    db.commit()
    db.refresh(inv)

    return InvitationResponse(
        id=inv.id,
        help_desk_id=inv.help_desk_id,
        code=inv.code,
        role=inv.role,
        label=inv.label,
        is_active=inv.is_active,
        max_uses=inv.max_uses,
        uses_count=inv.uses_count,
        expires_at=inv.expires_at,
        created_at=inv.created_at,
        invite_url=f"/join/{inv.code}",
    )


@router.delete("/{slug}/invitations/{invitation_id}")
def delete_invitation(
    slug: str,
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin"])

    inv = (
        db.query(HelpDeskInvitation)
        .filter(
            HelpDeskInvitation.id == invitation_id,
            HelpDeskInvitation.help_desk_id == desk.id,
        )
        .first()
    )
    if not inv:
        raise HTTPException(status_code=404, detail="Enlace de invitación no encontrado")

    db.delete(inv)
    db.commit()
    return {"message": "Enlace de invitación eliminado exitosamente"}
