from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from datetime import datetime
from app.database import get_db
from app import models
from app.auth import get_current_user
from app.storage import upload_file

router = APIRouter(prefix="/documents", tags=["documents"])


def _serialize(doc: models.Document, db: Session) -> dict:
    uploader = db.query(models.User).filter(models.User.id == doc.uploaded_by_id).first()
    project  = db.query(models.Project).filter(models.Project.id == doc.project_id).first()
    revisions = db.query(models.DocumentRevision).filter(
        models.DocumentRevision.document_id == doc.id
    ).order_by(models.DocumentRevision.uploaded_at).all()
    return {
        "id": doc.id,
        "project_id": doc.project_id,
        "project_name": project.name if project else "",
        "document_number": doc.document_number,
        "iso_document_number": doc.iso_document_number,
        "title": doc.title,
        "description": doc.description,
        "category": doc.category,
        "discipline": doc.discipline,
        "status": doc.status,
        "suitability_code": doc.suitability_code,
        "project_stage_code": doc.project_stage_code,
        "current_revision": doc.current_revision,
        "file_name": doc.file_name,
        "file_type": doc.file_type,
        "file_size": doc.file_size,
        "file_url": doc.file_url,
        "uploaded_by": uploader.name if uploader else "",
        "uploaded_by_id": doc.uploaded_by_id,
        "uploaded_at": doc.uploaded_at,
        "updated_at": doc.updated_at,
        "tags": json.loads(doc.tags or "[]"),
        "drawing_number": doc.drawing_number,
        "zone": doc.zone,
        "floor": doc.floor,
        "reviewer_name": doc.reviewer_name,
        "approved_by": doc.approved_by,
        "approved_at": doc.approved_at,
        "revisions": [_serialize_rev(r) for r in revisions],
    }


def _serialize_rev(rev: models.DocumentRevision) -> dict:
    return {
        "id": rev.id,
        "document_id": rev.document_id,
        "revision_number": rev.revision_number,
        "uploaded_by": rev.uploaded_by,
        "uploaded_by_id": rev.uploaded_by_id,
        "uploaded_at": rev.uploaded_at,
        "status": rev.status,
        "suitability_code": rev.suitability_code,
        "description": rev.description,
        "file_size": rev.file_size,
        "file_name": rev.file_name,
        "file_url": rev.file_url,
        "comments": rev.comments,
    }


@router.get("")
def list_documents(
    project_id: Optional[str] = None,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user)
):
    q = db.query(models.Document)
    if project_id:
        q = q.filter(models.Document.project_id == project_id)
    docs = q.order_by(models.Document.uploaded_at.desc()).all()
    return [_serialize(d, db) for d in docs]


@router.get("/{doc_id}")
def get_document(doc_id: str, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return _serialize(doc, db)


@router.post("", status_code=201)
async def upload_document(
    project_id:          str  = Form(...),
    title:               str  = Form(...),
    description:         str  = Form(""),
    category:            str  = Form("other"),
    discipline:          str  = Form("general"),
    document_number:     str  = Form(""),
    iso_document_number: str  = Form(""),
    suitability_code:    str  = Form("S0"),
    project_stage_code:  str  = Form(""),
    drawing_number:      str  = Form(""),
    zone:                str  = Form(""),
    floor:               str  = Form(""),
    tags:                str  = Form("[]"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Upload file
    stored = await upload_file(file, folder=f"buildflow/{project_id}")

    doc = models.Document(
        project_id=project_id,
        document_number=document_number,
        iso_document_number=iso_document_number,
        title=title,
        description=description,
        category=category,
        discipline=discipline,
        status="draft",
        suitability_code=suitability_code,
        project_stage_code=project_stage_code,
        current_revision="A",
        file_name=stored["file_name"],
        file_type=stored["file_type"],
        file_size=stored["file_size"],
        file_url=stored["url"],
        uploaded_by_id=current_user.id,
        tags=tags,
        drawing_number=drawing_number,
        zone=zone,
        floor=floor,
    )
    db.add(doc)
    db.flush()   # get doc.id

    # Create initial revision
    rev = models.DocumentRevision(
        document_id=doc.id,
        revision_number="A",
        uploaded_by=current_user.name,
        uploaded_by_id=current_user.id,
        status="draft",
        suitability_code=suitability_code,
        description="Initial upload",
        file_size=stored["file_size"],
        file_name=stored["file_name"],
        file_url=stored["url"],
    )
    db.add(rev)

    # Update project document count
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if project:
        project.total_documents = (project.total_documents or 0) + 1

    # Activity
    db.add(models.ActivityEvent(
        user_id=current_user.id, user_name=current_user.name,
        action="uploaded", target=title,
        project_id=project_id, document_id=doc.id
    ))
    db.commit()
    db.refresh(doc)
    return _serialize(doc, db)


@router.patch("/{doc_id}/submit-review")
def submit_for_review(
    doc_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft documents can be submitted for review")
    doc.status = "in_review"
    doc.updated_at = datetime.utcnow()
    db.add(models.ActivityEvent(user_id=current_user.id, user_name=current_user.name, action="submitted for review", target=doc.title, project_id=doc.project_id, document_id=doc_id))
    db.commit()
    return _serialize(doc, db)


@router.patch("/{doc_id}/approve")
def approve_document(
    doc_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ("director", "company_admin", "project_manager"):
        raise HTTPException(status_code=403, detail="Only Director, Admin, or PM can approve documents")
    doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.status = "approved"
    doc.approved_by = current_user.name
    doc.approved_at = datetime.utcnow()
    doc.updated_at = datetime.utcnow()
    # Update review task
    task = db.query(models.ReviewTask).filter(
        models.ReviewTask.document_id == doc_id,
        models.ReviewTask.status.in_(["pending", "in_progress"])
    ).first()
    if task:
        task.status = "approved"
        task.completed_at = datetime.utcnow()
    db.add(models.ActivityEvent(user_id=current_user.id, user_name=current_user.name, action="approved", target=doc.title, project_id=doc.project_id, document_id=doc_id))
    db.commit()
    return _serialize(doc, db)


@router.patch("/{doc_id}/reject")
def reject_document(
    doc_id: str,
    reason: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ("director", "company_admin", "project_manager", "document_controller"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to reject documents")
    doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.status = "rejected"
    doc.updated_at = datetime.utcnow()
    # Add rejection comment to review task
    task = db.query(models.ReviewTask).filter(
        models.ReviewTask.document_id == doc_id,
        models.ReviewTask.status.in_(["pending", "in_progress"])
    ).first()
    if task:
        task.status = "rejected"
        task.completed_at = datetime.utcnow()
        db.add(models.ReviewComment(task_id=task.id, author=current_user.name, author_id=current_user.id, text=reason, type="rejection"))
    db.add(models.ActivityEvent(user_id=current_user.id, user_name=current_user.name, action="rejected", target=doc.title, project_id=doc.project_id, document_id=doc_id))
    db.commit()
    return _serialize(doc, db)
