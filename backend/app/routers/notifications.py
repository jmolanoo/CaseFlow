from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.models import Notification, User
from app.schemas import NotificationResponse, NotificationsListResponse

router = APIRouter(prefix="/notifications", tags=["Notificaciones In-App"])


@router.get("", response_model=NotificationsListResponse)
def list_notifications(
    limit: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    unread_count = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read == False)
        .count()
    )
    items = (
        db.query(Notification)
        .options(joinedload(Notification.help_desk))
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .all()
    )
    return NotificationsListResponse(
        unread_count=unread_count,
        items=[
            NotificationResponse(
                id=n.id,
                help_desk_id=n.help_desk_id,
                desk_slug=n.help_desk.slug if n.help_desk else None,
                ticket_code=n.ticket_code,
                type=n.type,
                title=n.title,
                message=n.message,
                is_read=n.is_read,
                created_at=n.created_at,
            )
            for n in items
        ],
    )


@router.patch("/{notif_id}/read", response_model=NotificationResponse)
def mark_notification_read(
    notif_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = (
        db.query(Notification)
        .options(joinedload(Notification.help_desk))
        .filter(Notification.id == notif_id, Notification.user_id == current_user.id)
        .first()
    )
    if not notif:
        raise HTTPException(status_code=404, detail="Notificación no encontrada")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return NotificationResponse(
        id=notif.id,
        help_desk_id=notif.help_desk_id,
        desk_slug=notif.help_desk.slug if notif.help_desk else None,
        ticket_code=notif.ticket_code,
        type=notif.type,
        title=notif.title,
        message=notif.message,
        is_read=notif.is_read,
        created_at=notif.created_at,
    )


@router.patch("/read-all")
def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False,
    ).update({"is_read": True})
    db.commit()
    return {"message": "Todas las notificaciones marcadas como leídas"}
