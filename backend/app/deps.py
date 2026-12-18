from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models import HelpDesk, HelpDeskMember, Notification


def get_desk_and_membership(
    slug: str,
    user_id: int,
    db: Session,
    required_roles: Optional[List[str]] = None,
) -> Tuple[HelpDesk, HelpDeskMember]:
    desk = db.query(HelpDesk).filter(HelpDesk.slug == slug).first()
    if not desk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mesa de ayuda '{slug}' no encontrada",
        )

    member = db.query(HelpDeskMember).filter(
        HelpDeskMember.help_desk_id == desk.id,
        HelpDeskMember.user_id == user_id,
    ).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No perteneces a esta mesa de ayuda",
        )
    if not member.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu cuenta en esta mesa de ayuda ha sido desactivada por el administrador.",
        )

    if required_roles and member.role not in required_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos suficientes en esta mesa de ayuda para ejecutar esta acción",
        )

    return desk, member


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notif_type: str,
    help_desk_id: Optional[int] = None,
    ticket_code: Optional[str] = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        help_desk_id=help_desk_id,
        ticket_code=ticket_code,
        type=notif_type,
        title=title,
        message=message,
        is_read=False,
    )
    db.add(notif)
    return notif
