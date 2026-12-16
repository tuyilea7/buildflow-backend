from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─── Auth ─────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


# ─── User ─────────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    id: str
    name: str
    email: str
    role: str
    department: str
    phone: str
    active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str = "readonly"
    department: str = ""
    phone: str = ""


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None
    phone: Optional[str] = None
    active: Optional[bool] = None


# ─── Project ──────────────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    code: str
    name: str
    description: str = ""
    location: str = ""
    client: str = ""
    project_manager_id: Optional[str] = None
    status: str = "planning"
    start_date: str = ""
    end_date: str = ""
    disciplines: List[str] = []
    rwanda_district: str = ""
    ruca_permit_number: str = ""


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    client: Optional[str] = None
    project_manager_id: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    disciplines: Optional[List[str]] = None
    rwanda_district: Optional[str] = None
    ruca_permit_number: Optional[str] = None


class ProjectOut(BaseModel):
    id: str
    code: str
    name: str
    description: str
    location: str
    client: str
    project_manager_id: Optional[str] = None
    project_manager: Optional[str] = None
    status: str
    start_date: str
    end_date: str
    total_documents: int
    pending_reviews: int
    team_size: int
    disciplines: List[str]
    rwanda_district: str
    ruca_permit_number: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Document ─────────────────────────────────────────────────────────────────

class DocumentRevisionOut(BaseModel):
    id: str
    document_id: str
    revision_number: str
    uploaded_by: str
    uploaded_by_id: str
    uploaded_at: datetime
    status: str
    suitability_code: str
    description: str
    file_size: int
    file_name: str
    file_url: str
    comments: str

    class Config:
        from_attributes = True


class DocumentOut(BaseModel):
    id: str
    project_id: str
    project_name: Optional[str] = ""
    document_number: str
    iso_document_number: str
    title: str
    description: str
    category: str
    discipline: str
    status: str
    suitability_code: str
    project_stage_code: str
    current_revision: str
    file_name: str
    file_type: str
    file_size: int
    file_url: str
    uploaded_by: Optional[str] = ""
    uploaded_by_id: str
    uploaded_at: datetime
    updated_at: datetime
    tags: List[str]
    drawing_number: str
    zone: str
    floor: str
    reviewer_name: str
    approved_by: str
    approved_at: Optional[datetime] = None
    revisions: List[DocumentRevisionOut] = []

    class Config:
        from_attributes = True


# ─── Review ───────────────────────────────────────────────────────────────────

class ReviewCommentOut(BaseModel):
    id: str
    author: str
    author_id: str
    text: str
    type: str
    created_at: datetime

    class Config:
        from_attributes = True


class ReviewTaskOut(BaseModel):
    id: str
    document_id: str
    project_id: str
    assigned_to: str
    assigned_to_id: str
    assigned_by: str
    status: str
    due_date: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    comments: List[ReviewCommentOut] = []

    class Config:
        from_attributes = True


# ─── Activity ─────────────────────────────────────────────────────────────────

class ActivityOut(BaseModel):
    id: str
    user_id: str
    user_name: str
    action: str
    target: str
    project_id: str
    document_id: str
    created_at: datetime

    class Config:
        from_attributes = True


TokenResponse.model_rebuild()
