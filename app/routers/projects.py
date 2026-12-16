from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json
from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/projects", tags=["projects"])


def _serialize(project: models.Project, db: Session) -> dict:
    pm = db.query(models.User).filter(models.User.id == project.project_manager_id).first() if project.project_manager_id else None
    return {
        "id": project.id,
        "code": project.code,
        "name": project.name,
        "description": project.description,
        "location": project.location,
        "client": project.client,
        "project_manager_id": project.project_manager_id,
        "project_manager": pm.name if pm else "",
        "status": project.status,
        "start_date": project.start_date,
        "end_date": project.end_date,
        "total_documents": project.total_documents,
        "pending_reviews": project.pending_reviews,
        "team_size": project.team_size,
        "disciplines": json.loads(project.disciplines or "[]"),
        "rwanda_district": project.rwanda_district,
        "ruca_permit_number": project.ruca_permit_number,
        "created_at": project.created_at,
    }


@router.get("")
def list_projects(db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    projects = db.query(models.Project).all()
    return [_serialize(p, db) for p in projects]


@router.get("/{project_id}")
def get_project(project_id: str, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return _serialize(project, db)


@router.post("", status_code=201)
def create_project(
    payload: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ("company_admin", "super_admin", "director"):
        raise HTTPException(status_code=403, detail="Only Admin or Director can create projects")
    existing = db.query(models.Project).filter(models.Project.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Project code already exists")
    project = models.Project(
        code=payload.code,
        name=payload.name,
        description=payload.description,
        location=payload.location,
        client=payload.client,
        project_manager_id=payload.project_manager_id or None,
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        disciplines=json.dumps(payload.disciplines),
        rwanda_district=payload.rwanda_district,
        ruca_permit_number=payload.ruca_permit_number,
    )
    db.add(project)
    # Log activity
    db.add(models.ActivityEvent(user_id=current_user.id, user_name=current_user.name, action="created project", target=payload.name))
    db.commit()
    db.refresh(project)
    return _serialize(project, db)


@router.patch("/{project_id}")
def update_project(
    project_id: str,
    payload: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ("company_admin", "super_admin", "director", "project_manager"):
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    data = payload.model_dump(exclude_none=True)
    if "disciplines" in data:
        data["disciplines"] = json.dumps(data["disciplines"])
    for field, value in data.items():
        setattr(project, field, value)
    if payload.status == "active":
        db.add(models.ActivityEvent(user_id=current_user.id, user_name=current_user.name, action="approved project", target=project.name, project_id=project_id))
    db.commit()
    db.refresh(project)
    return _serialize(project, db)
