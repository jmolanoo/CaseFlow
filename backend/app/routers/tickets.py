import csv
import datetime
import io
import os
import re
import uuid
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.deps import create_notification, get_desk_and_membership
from app.models import (
    Category,
    HelpDeskContext,
    HelpDeskMember,
    Priority,
    Ticket,
    TicketAttachment,
    TicketComment,
    User,
    UserAICredential,
)
from app.routers.ai_context import is_feature_permitted
from app.schemas import (
    TicketAssignRequest,
    TicketAttachmentResponse,
    TicketCommentCreate,
    TicketCommentResponse,
    TicketCreate,
    TicketCSATCreate,
    TicketDetailResponse,
    TicketPriorityUpdate,
    TicketResponse,
    TicketStatusUpdate,
)
from app.services.ai_service import (
    generate_llm_completion,
    get_desk_active_ai_config,
    parse_json_response,
)
from app.utils import utcnow

router = APIRouter(prefix="/desks/{slug}/tickets", tags=["Tickets & Casos de Soporte"])

ALLOWED_ATTACHMENT_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "image/gif",
    "application/pdf",
    "text/plain",
    "text/csv",
}


def compute_ticket_sla(ticket: Ticket, priority: Optional[Priority], now: Optional[datetime.datetime] = None) -> dict:
    if now is None:
        now = utcnow()

    sla_resp_h = priority.sla_response_hours if priority else 24
    sla_res_h = priority.sla_resolution_hours if priority else 24

    if not priority:
        return {
            "sla_response_hours": sla_resp_h,
            "sla_resolution_hours": sla_res_h,
            "sla_response_due_at": None,
            "sla_due_at": None,
            "sla_status": "no_sla",
        }

    waiting_extra_sec = ticket.total_waiting_seconds or 0
    if ticket.status == "waiting" and ticket.waiting_started_at:
        waiting_extra_sec += max(0, int((now - ticket.waiting_started_at).total_seconds()))

    pause_delta = datetime.timedelta(seconds=waiting_extra_sec)
    sla_response_due = ticket.created_at + datetime.timedelta(hours=sla_resp_h)
    sla_due = ticket.created_at + datetime.timedelta(hours=sla_res_h) + pause_delta

    if ticket.status in ("resolved", "closed"):
        end_time = ticket.resolved_at or now
        sla_status = "met" if end_time <= sla_due else "breached"
    elif ticket.status == "waiting":
        sla_status = "paused"
    else:
        diff_sec = (sla_due - now).total_seconds()
        if diff_sec < 0:
            sla_status = "expired"
        elif diff_sec <= 4 * 3600:
            sla_status = "at_risk"
        else:
            sla_status = "on_time"

    return {
        "sla_response_hours": sla_resp_h,
        "sla_resolution_hours": sla_res_h,
        "sla_response_due_at": sla_response_due,
        "sla_due_at": sla_due,
        "sla_status": sla_status,
    }


def map_ticket_response(
    ticket: Ticket,
    db: Session,
    comments_count: Optional[int] = None,
    attachments_count: Optional[int] = None,
) -> TicketResponse:
    requester = ticket.requester or db.query(User).filter(User.id == ticket.requester_id).first()
    assignee = ticket.assignee or (db.query(User).filter(User.id == ticket.assignee_id).first() if ticket.assignee_id else None)
    category = ticket.category or (db.query(Category).filter(Category.id == ticket.category_id).first() if ticket.category_id else None)
    priority = ticket.priority or (db.query(Priority).filter(Priority.id == ticket.priority_id).first() if ticket.priority_id else None)

    if comments_count is None:
        comments_count = db.query(TicketComment).filter(TicketComment.ticket_id == ticket.id).count()
    if attachments_count is None:
        attachments_count = db.query(TicketAttachment).filter(TicketAttachment.ticket_id == ticket.id).count()

    sla_info = compute_ticket_sla(ticket, priority)

    return TicketResponse(
        id=ticket.id,
        help_desk_id=ticket.help_desk_id,
        ticket_code=ticket.ticket_code,
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        category_id=category.id if category else None,
        category_name=category.name if category else "General",
        priority_id=priority.id if priority else None,
        priority_name=priority.name if priority else "Sin prioridad asignada",
        priority_level=priority.level if priority else None,
        priority_color=priority.color if priority else None,
        requester_id=ticket.requester_id,
        requester_name=requester.full_name if requester else "Usuario",
        assignee_id=assignee.id if assignee else None,
        assignee_name=assignee.full_name if assignee else None,
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        first_response_at=ticket.first_response_at,
        resolved_at=ticket.resolved_at,
        sla_response_hours=sla_info["sla_response_hours"],
        sla_resolution_hours=sla_info["sla_resolution_hours"],
        sla_response_due_at=sla_info["sla_response_due_at"],
        sla_due_at=sla_info["sla_due_at"],
        sla_status=sla_info["sla_status"],
        comments_count=comments_count,
        attachments_count=attachments_count,
        csat_rating=ticket.csat_rating,
        csat_comment=ticket.csat_comment,
    )


def _generate_next_ticket_code(desk_id: int, db: Session) -> str:
    codes = db.query(Ticket.ticket_code).filter(Ticket.help_desk_id == desk_id).all()
    max_num = 0
    for (code,) in codes:
        m = re.search(r"(\d+)$", code or "")
        if m:
            num = int(m.group(1))
            if num > max_num:
                max_num = num
    return f"CASE-{max_num + 1:03d}"


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    slug: str,
    payload: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)

    # Validate category
    cat_id = payload.category_id
    if cat_id:
        cat = db.query(Category).filter(Category.id == cat_id, Category.help_desk_id == desk.id).first()
        if not cat:
            cat_id = None
    if not cat_id:
        default_cat = db.query(Category).filter(Category.help_desk_id == desk.id).first()
        cat_id = default_cat.id if default_cat else None

    # Priority logic: Requesters cannot bypass triage by injecting priority_id
    prio_id = None
    if payload.priority_id and member.role in ("admin", "agent"):
        prio = db.query(Priority).filter(Priority.id == payload.priority_id, Priority.help_desk_id == desk.id).first()
        if prio:
            prio_id = prio.id
    elif desk.is_ai_enabled and is_feature_permitted(desk, member, "radicacion_asistida", db):
        ai_cfg = get_desk_active_ai_config(desk.id, db)
        priors = db.query(Priority).filter(Priority.help_desk_id == desk.id).order_by(Priority.level.asc()).all()
        if ai_cfg and priors:
            ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
            prios_json = [
                {"id": p.id, "name": p.name, "level": p.level, "sla_resolution_hours": p.sla_resolution_hours}
                for p in priors
            ]
            system_prompt = (
                "Eres un clasificador de prioridad de mesas de ayuda técnicas. "
                "Devuelve EXCLUSIVAMENTE un JSON con la clave 'priority_id' (entero de la lista provista)."
            )
            user_prompt = (
                f"Mesa: {desk.name}\n"
                f"Prioridades disponibles: {prios_json}\n"
                f"Contexto:\n{(ctx.content[:1000] if ctx else '')}\n\n"
                f"Título: {payload.title}\n"
                f"Descripción: {payload.description}"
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
                cand_id = parsed.get("priority_id")
                if cand_id in {p.id for p in priors}:
                    prio_id = cand_id
            except Exception:
                # Never fabricate priority via keyword heuristics if real LLM fails
                prio_id = None

    ticket_code = _generate_next_ticket_code(desk.id, db)
    now = utcnow()

    ticket = Ticket(
        help_desk_id=desk.id,
        requester_id=current_user.id,
        category_id=cat_id,
        priority_id=prio_id,
        ticket_code=ticket_code,
        title=payload.title,
        description=payload.description,
        status="open",
        created_at=now,
        updated_at=now,
    )
    db.add(ticket)
    db.flush()

    # Notify active staff members (except creator)
    staff_members = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.help_desk_id == desk.id,
            HelpDeskMember.is_active == True,
            HelpDeskMember.role.in_(["admin", "agent"]),
            HelpDeskMember.user_id != current_user.id,
        )
        .all()
    )
    for sm in staff_members:
        create_notification(
            db,
            user_id=sm.user_id,
            title=f"Nuevo caso [{ticket.ticket_code}]",
            message=f"{current_user.full_name} radicó '{ticket.title}' en {desk.name}.",
            notif_type="ticket_created",
            help_desk_id=desk.id,
            ticket_code=ticket.ticket_code,
        )

    db.commit()
    db.refresh(ticket)
    return map_ticket_response(ticket, db, comments_count=0, attachments_count=0)


def _query_filtered_tickets(
    desk_id: int,
    member: HelpDeskMember,
    current_user_id: int,
    db: Session,
    status_filter: Optional[str],
    category_id: Optional[int],
    priority_id: Optional[int],
    sla_filter: Optional[str],
    q: Optional[str],
    assignee: Optional[str],
) -> List[TicketResponse]:
    query = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.requester),
            joinedload(Ticket.assignee),
            joinedload(Ticket.category),
            joinedload(Ticket.priority),
        )
        .filter(Ticket.help_desk_id == desk_id)
    )

    if member.role == "requester":
        query = query.filter(Ticket.requester_id == current_user_id)

    if status_filter and status_filter != "all":
        query = query.filter(Ticket.status == status_filter)
    if category_id:
        query = query.filter(Ticket.category_id == category_id)
    if priority_id:
        query = query.filter(Ticket.priority_id == priority_id)
    if assignee:
        if assignee == "me":
            query = query.filter(Ticket.assignee_id == current_user_id)
        elif assignee == "unassigned":
            query = query.filter(Ticket.assignee_id == None)
        elif assignee.isdigit():
            query = query.filter(Ticket.assignee_id == int(assignee))

    if q and q.strip():
        term = f"%{q.strip()}%"
        query = query.outerjoin(User, Ticket.requester_id == User.id).filter(
            or_(
                Ticket.ticket_code.ilike(term),
                Ticket.title.ilike(term),
                Ticket.description.ilike(term),
                User.full_name.ilike(term),
            )
        )

    tickets = query.order_by(Ticket.created_at.desc()).all()
    if not tickets:
        return []

    ticket_ids = [t.id for t in tickets]
    comment_counts: Dict[int, int] = dict(
        db.query(TicketComment.ticket_id, func.count(TicketComment.id))
        .filter(TicketComment.ticket_id.in_(ticket_ids))
        .group_by(TicketComment.ticket_id)
        .all()
    )
    attachment_counts: Dict[int, int] = dict(
        db.query(TicketAttachment.ticket_id, func.count(TicketAttachment.id))
        .filter(TicketAttachment.ticket_id.in_(ticket_ids))
        .group_by(TicketAttachment.ticket_id)
        .all()
    )

    mapped = [
        map_ticket_response(
            t,
            db,
            comments_count=comment_counts.get(t.id, 0),
            attachments_count=attachment_counts.get(t.id, 0),
        )
        for t in tickets
    ]

    if sla_filter and sla_filter != "all":
        if sla_filter == "within":
            mapped = [t for t in mapped if t.sla_status in ("on_time", "at_risk", "met", "paused")]
        elif sla_filter == "breached":
            mapped = [t for t in mapped if t.sla_status in ("expired", "breached")]
        elif sla_filter == "on_time":
            mapped = [t for t in mapped if t.sla_status in ("on_time", "met")]
        else:
            mapped = [t for t in mapped if t.sla_status == sla_filter]

    return mapped


@router.get("", response_model=List[TicketResponse])
def list_tickets(
    slug: str,
    response: Response,
    status_filter: Optional[str] = Query(None, alias="status"),
    category_id: Optional[int] = Query(None),
    priority_id: Optional[int] = Query(None),
    sla_filter: Optional[str] = Query(None),
    sla_status: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    assignee: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    effective_sla = sla_filter or sla_status
    mapped = _query_filtered_tickets(
        desk.id,
        member,
        current_user.id,
        db,
        status_filter,
        category_id,
        priority_id,
        effective_sla,
        q,
        assignee,
    )
    response.headers["X-Total-Count"] = str(len(mapped))
    return mapped[offset : offset + limit]


@router.get("/export.csv")
def export_tickets_csv(
    slug: str,
    status_filter: Optional[str] = Query(None, alias="status"),
    category_id: Optional[int] = Query(None),
    priority_id: Optional[int] = Query(None),
    sla_filter: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    assignee: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])
    tickets = _query_filtered_tickets(
        desk.id, member, current_user.id, db, status_filter, category_id, priority_id, sla_filter, q, assignee
    )

    output = io.StringIO()
    output.write("\ufeff")  # UTF-8 BOM for Excel compatibility
    writer = csv.writer(output)
    writer.writerow([
        "Código",
        "Título",
        "Estado",
        "Categoría",
        "Prioridad",
        "SLA Resolución (h)",
        "Estado SLA",
        "Solicitante",
        "Asignado a",
        "Creado",
        "Resuelto",
        "CSAT",
    ])
    for t in tickets:
        writer.writerow([
            t.ticket_code,
            t.title,
            t.status,
            t.category_name or "",
            t.priority_name or "",
            t.sla_resolution_hours,
            t.sla_status,
            t.requester_name,
            t.assignee_name or "Sin asignar",
            t.created_at.strftime("%Y-%m-%d %H:%M"),
            t.resolved_at.strftime("%Y-%m-%d %H:%M") if t.resolved_at else "",
            t.csat_rating or "",
        ])

    output.seek(0)
    filename = f"caseflow-{desk.slug}-tickets.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{ticket_code}", response_model=TicketDetailResponse)
def get_ticket_detail(
    slug: str,
    ticket_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Ticket '{ticket_code}' no encontrado")

    if member.role == "requester" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permiso para ver los detalles de este caso")

    base_resp = map_ticket_response(ticket, db)

    raw_comments = (
        db.query(TicketComment)
        .options(joinedload(TicketComment.user))
        .filter(TicketComment.ticket_id == ticket.id)
        .order_by(TicketComment.created_at.asc())
        .all()
    )

    comments = []
    for c in raw_comments:
        if member.role == "requester" and c.is_internal:
            continue
        comments.append(
            TicketCommentResponse(
                id=c.id,
                ticket_id=c.ticket_id,
                user_id=c.user_id,
                user_name=c.user.full_name if c.user else "Usuario",
                message=c.message,
                is_internal=c.is_internal,
                created_at=c.created_at,
            )
        )

    raw_attachments = (
        db.query(TicketAttachment)
        .options(joinedload(TicketAttachment.user))
        .filter(TicketAttachment.ticket_id == ticket.id)
        .order_by(TicketAttachment.created_at.asc())
        .all()
    )
    attachments = [
        TicketAttachmentResponse(
            id=a.id,
            ticket_id=a.ticket_id,
            user_id=a.user_id,
            user_name=a.user.full_name if a.user else "Usuario",
            filename=a.filename,
            content_type=a.content_type,
            size_bytes=a.size_bytes,
            created_at=a.created_at,
        )
        for a in raw_attachments
    ]

    return TicketDetailResponse(**base_resp.model_dump(), comments=comments, attachments=attachments)


@router.patch("/{ticket_code}/priority", response_model=TicketResponse)
def update_ticket_priority(
    slug: str,
    ticket_code: str,
    payload: TicketPriorityUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    prio = db.query(Priority).filter(Priority.id == payload.priority_id, Priority.help_desk_id == desk.id).first()
    if not prio:
        raise HTTPException(status_code=404, detail="Nivel de prioridad no válido para esta mesa de ayuda")

    now = utcnow()
    ticket.priority_id = prio.id
    ticket.updated_at = now
    comment = TicketComment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        message=f"**Triaje de Caso:** Prioridad asignada a '{prio.name}' (Nivel {prio.level}, SLA {prio.sla_resolution_hours}h).",
        is_internal=True,
        created_at=now,
    )
    db.add(comment)
    db.commit()
    db.refresh(ticket)
    return map_ticket_response(ticket, db)


@router.patch("/{ticket_code}/status", response_model=TicketResponse)
def update_ticket_status(
    slug: str,
    ticket_code: str,
    payload: TicketStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    if member.role == "requester":
        if ticket.requester_id != current_user.id:
            raise HTTPException(status_code=403, detail="No puedes modificar el estado de un caso ajeno")
        if payload.status not in ["closed", "resolved"]:
            raise HTTPException(
                status_code=403,
                detail="Los solicitantes únicamente pueden dar por cerrado o conforme su propio caso",
            )
        payload.diagnostic = None

    now = utcnow()
    prev_status = ticket.status

    # Pause/resume SLA timer when entering/leaving 'waiting'
    if prev_status == "waiting" and payload.status != "waiting" and ticket.waiting_started_at:
        elapsed = max(0, int((now - ticket.waiting_started_at).total_seconds()))
        ticket.total_waiting_seconds = (ticket.total_waiting_seconds or 0) + elapsed
        ticket.waiting_started_at = None
    elif prev_status != "waiting" and payload.status == "waiting":
        ticket.waiting_started_at = now

    ticket.status = payload.status
    ticket.updated_at = now

    if member.role in ("admin", "agent") and not ticket.first_response_at:
        ticket.first_response_at = now

    if payload.status in ["resolved", "closed"] and not ticket.resolved_at:
        ticket.resolved_at = now
    elif payload.status not in ["resolved", "closed"]:
        ticket.resolved_at = None

    if payload.diagnostic and member.role in ["admin", "agent"]:
        diag_comment = TicketComment(
            ticket_id=ticket.id,
            user_id=current_user.id,
            message=f"**Diagnóstico de Resolución:** {payload.diagnostic}",
            is_internal=False,
            created_at=now,
        )
        db.add(diag_comment)

        # Dynamic learning strictly requires desk AI enablement + active BYOK key + governance toggle
        if desk.is_ai_enabled and get_desk_active_ai_config(desk.id, db) is not None and is_feature_permitted(desk, member, "aprendizaje_resolucion", db):
            category = db.query(Category).filter(Category.id == ticket.category_id).first()
            ctx = db.query(HelpDeskContext).filter(HelpDeskContext.help_desk_id == desk.id).first()
            if not ctx:
                ctx = HelpDeskContext(
                    help_desk_id=desk.id,
                    content=f"# Memoria y Contexto: {desk.name}\n\nEspacio fundacional inicial.",
                    version=1,
                )
                db.add(ctx)

            learning_entry = (
                f"\n\n### ✦ Caso Resuelto [{ticket.ticket_code}]: {ticket.title}\n"
                f"- **Categoría:** {category.name if category else 'General'}\n"
                f"- **Fecha:** {now.strftime('%Y-%m-%d %H:%M')} UTC\n"
                f"- **Diagnóstico y Solución:** {payload.diagnostic.strip()}"
            )
            ctx.content += learning_entry
            ctx.version += 1
            ctx.updated_at = now

    if ticket.requester_id != current_user.id and payload.status in ("resolved", "waiting"):
        status_label = "resuelto" if payload.status == "resolved" else "en espera de tu respuesta"
        create_notification(
            db,
            user_id=ticket.requester_id,
            title=f"Caso [{ticket.ticket_code}] {status_label}",
            message=f"{current_user.full_name} actualizó '{ticket.title}' a {status_label}.",
            notif_type="ticket_status",
            help_desk_id=desk.id,
            ticket_code=ticket.ticket_code,
        )

    db.commit()
    db.refresh(ticket)
    return map_ticket_response(ticket, db)


@router.patch("/{ticket_code}/assign", response_model=TicketResponse)
def assign_ticket(
    slug: str,
    ticket_code: str,
    payload: TicketAssignRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, _ = get_desk_and_membership(slug, current_user.id, db, required_roles=["admin", "agent"])

    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    now = utcnow()
    if payload.assignee_id is None:
        ticket.assignee_id = None
        ticket.updated_at = now
        comment = TicketComment(
            ticket_id=ticket.id,
            user_id=current_user.id,
            message="**Asignación de Caso:** Caso liberado a la cola sin asignar.",
            is_internal=True,
            created_at=now,
        )
        db.add(comment)
        db.commit()
        db.refresh(ticket)
        return map_ticket_response(ticket, db)

    assignee = db.query(User).filter(User.id == payload.assignee_id).first()
    if not assignee:
        raise HTTPException(status_code=404, detail="Usuario asignado no encontrado")

    # Enforce tenant + staff membership
    target_member = (
        db.query(HelpDeskMember)
        .filter(
            HelpDeskMember.help_desk_id == desk.id,
            HelpDeskMember.user_id == assignee.id,
            HelpDeskMember.is_active == True,
        )
        .first()
    )
    if not target_member or target_member.role not in ("admin", "agent"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se puede asignar el ticket a un agente o administrador activo de esta mesa de ayuda",
        )

    ticket.assignee_id = assignee.id
    ticket.updated_at = now
    comment = TicketComment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        message=f"**Asignación de Caso:** Reasignado a {assignee.full_name}.",
        is_internal=True,
        created_at=now,
    )
    db.add(comment)

    if assignee.id != current_user.id:
        create_notification(
            db,
            user_id=assignee.id,
            title=f"Caso asignado [{ticket.ticket_code}]",
            message=f"{current_user.full_name} te asignó '{ticket.title}' en {desk.name}.",
            notif_type="ticket_assigned",
            help_desk_id=desk.id,
            ticket_code=ticket.ticket_code,
        )

    db.commit()
    db.refresh(ticket)
    return map_ticket_response(ticket, db)


@router.post("/{ticket_code}/comments", response_model=TicketCommentResponse, status_code=status.HTTP_201_CREATED)
def add_ticket_comment(
    slug: str,
    ticket_code: str,
    payload: TicketCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    is_internal = payload.is_internal
    if member.role == "requester":
        if ticket.requester_id != current_user.id:
            raise HTTPException(status_code=403, detail="No puedes comentar en un caso ajeno")
        is_internal = False

    now = utcnow()
    if member.role in ("admin", "agent") and not is_internal and not ticket.first_response_at:
        ticket.first_response_at = now
    ticket.updated_at = now

    comment = TicketComment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        message=payload.message,
        is_internal=is_internal,
        created_at=now,
    )
    db.add(comment)

    # Notify relevant party
    if not is_internal:
        if member.role in ("admin", "agent") and ticket.requester_id != current_user.id:
            create_notification(
                db,
                user_id=ticket.requester_id,
                title=f"Nueva respuesta en [{ticket.ticket_code}]",
                message=f"{current_user.full_name} respondió a tu caso '{ticket.title}'.",
                notif_type="ticket_reply",
                help_desk_id=desk.id,
                ticket_code=ticket.ticket_code,
            )
        elif member.role == "requester" and ticket.assignee_id and ticket.assignee_id != current_user.id:
            create_notification(
                db,
                user_id=ticket.assignee_id,
                title=f"Respuesta del solicitante [{ticket.ticket_code}]",
                message=f"{current_user.full_name} escribió en '{ticket.title}'.",
                notif_type="ticket_reply",
                help_desk_id=desk.id,
                ticket_code=ticket.ticket_code,
            )

    db.commit()
    db.refresh(comment)

    return TicketCommentResponse(
        id=comment.id,
        ticket_id=comment.ticket_id,
        user_id=comment.user_id,
        user_name=current_user.full_name,
        message=comment.message,
        is_internal=comment.is_internal,
        created_at=comment.created_at,
    )


@router.post("/{ticket_code}/csat", response_model=TicketResponse)
def submit_ticket_csat(
    slug: str,
    ticket_code: str,
    payload: TicketCSATCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    if ticket.requester_id != current_user.id and member.role != "admin":
        raise HTTPException(status_code=403, detail="Solo el solicitante del caso puede calificar la atención")

    if ticket.status not in ("resolved", "closed"):
        raise HTTPException(status_code=400, detail="Solo puedes calificar casos resueltos o cerrados")

    ticket.csat_rating = payload.rating
    ticket.csat_comment = payload.comment.strip() if payload.comment else None
    ticket.updated_at = utcnow()
    db.commit()
    db.refresh(ticket)
    return map_ticket_response(ticket, db)


# --- Attachments Endpoints ---
@router.post("/{ticket_code}/attachments", response_model=TicketAttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    slug: str,
    ticket_code: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    if member.role == "requester" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="No puedes adjuntar archivos en un caso ajeno")

    content_type = (file.content_type or "application/octet-stream").lower()
    if content_type not in ALLOWED_ATTACHMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de archivo no permitido. Usa PNG, JPG, GIF, WEBP, PDF, TXT o CSV.",
        )

    data = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(data) == 0:
        raise HTTPException(status_code=400, detail="El archivo está vacío")
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El archivo supera el tamaño máximo permitido de {settings.MAX_UPLOAD_MB} MB.",
        )

    safe_original = os.path.basename(file.filename or "adjunto")[:200]
    ext = os.path.splitext(safe_original)[1][:12]
    stored_name = f"{uuid.uuid4().hex}{ext}"

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    target_path = os.path.join(settings.UPLOAD_DIR, stored_name)
    with open(target_path, "wb") as f:
        f.write(data)

    att = TicketAttachment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        filename=safe_original,
        stored_filename=stored_name,
        content_type=content_type,
        size_bytes=len(data),
        created_at=utcnow(),
    )
    db.add(att)
    ticket.updated_at = utcnow()
    db.commit()
    db.refresh(att)

    return TicketAttachmentResponse(
        id=att.id,
        ticket_id=att.ticket_id,
        user_id=att.user_id,
        user_name=current_user.full_name,
        filename=att.filename,
        content_type=att.content_type,
        size_bytes=att.size_bytes,
        created_at=att.created_at,
    )


@router.get("/{ticket_code}/attachments/{attachment_id}")
def download_attachment(
    slug: str,
    ticket_code: str,
    attachment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    if member.role == "requester" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="No tienes permiso para descargar este adjunto")

    att = (
        db.query(TicketAttachment)
        .filter(TicketAttachment.id == attachment_id, TicketAttachment.ticket_id == ticket.id)
        .first()
    )
    if not att:
        raise HTTPException(status_code=404, detail="Adjunto no encontrado")

    file_path = os.path.join(settings.UPLOAD_DIR, att.stored_filename)
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="El archivo ya no se encuentra disponible en el almacenamiento")

    return FileResponse(path=file_path, media_type=att.content_type, filename=att.filename)


@router.delete("/{ticket_code}/attachments/{attachment_id}")
def delete_attachment(
    slug: str,
    ticket_code: str,
    attachment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    desk, member = get_desk_and_membership(slug, current_user.id, db)
    ticket = db.query(Ticket).filter(Ticket.help_desk_id == desk.id, Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    att = (
        db.query(TicketAttachment)
        .filter(TicketAttachment.id == attachment_id, TicketAttachment.ticket_id == ticket.id)
        .first()
    )
    if not att:
        raise HTTPException(status_code=404, detail="Adjunto no encontrado")

    if member.role != "admin" and att.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Solo el autor del adjunto o un administrador puede eliminarlo")

    file_path = os.path.join(settings.UPLOAD_DIR, att.stored_filename)
    if os.path.isfile(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass

    db.delete(att)
    db.commit()
    return {"message": "Adjunto eliminado exitosamente"}
