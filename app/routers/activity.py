from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.auth import get_current_user

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("")
def get_activity(
    limit: int = 50,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user)
):
    events = db.query(models.ActivityEvent).order_by(
        models.ActivityEvent.created_at.desc()
    ).limit(limit).all()
    return [
        {
            "id": e.id,
            "user_id": e.user_id,
            "user_name": e.user_name,
            "action": e.action,
            "target": e.target,
            "project_id": e.project_id,
            "document_id": e.document_id,
            "created_at": e.created_at,
        }
        for e in events
    ]
