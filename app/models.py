from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id          = Column(String, primary_key=True, default=gen_id)
    name        = Column(String, nullable=False)
    email       = Column(String, unique=True, nullable=False, index=True)
    password    = Column(String, nullable=False)
    role        = Column(String, nullable=False, default="readonly")
    department  = Column(String, default="")
    phone       = Column(String, default="")
    active      = Column(Boolean, default=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    last_login  = Column(DateTime(timezone=True), nullable=True)

    projects_managed = relationship("Project", back_populates="manager")
    documents        = relationship("Document", back_populates="uploader")


class Project(Base):
    __tablename__ = "projects"

    id                 = Column(String, primary_key=True, default=gen_id)
    code               = Column(String, unique=True, nullable=False)
    name               = Column(String, nullable=False)
    description        = Column(Text, default="")
    location           = Column(String, default="")
    client             = Column(String, default="")
    project_manager_id = Column(String, ForeignKey("users.id"), nullable=True)
    status             = Column(String, default="planning")
    start_date         = Column(String, default="")
    end_date           = Column(String, default="")
    total_documents    = Column(Integer, default=0)
    pending_reviews    = Column(Integer, default=0)
    team_size          = Column(Integer, default=1)
    disciplines        = Column(Text, default="[]")   # JSON array stored as string
    rwanda_district    = Column(String, default="")
    ruca_permit_number = Column(String, default="")
    created_at         = Column(DateTime(timezone=True), server_default=func.now())

    manager   = relationship("User", back_populates="projects_managed")
    documents = relationship("Document", back_populates="project")


class Document(Base):
    __tablename__ = "documents"

    id                  = Column(String, primary_key=True, default=gen_id)
    project_id          = Column(String, ForeignKey("projects.id"), nullable=False)
    document_number     = Column(String, default="")
    iso_document_number = Column(String, default="")
    title               = Column(String, nullable=False)
    description         = Column(Text, default="")
    category            = Column(String, default="other")
    discipline          = Column(String, default="general")
    status              = Column(String, default="draft")
    suitability_code    = Column(String, default="S0")
    project_stage_code  = Column(String, default="")
    current_revision    = Column(String, default="A")
    file_name           = Column(String, default="")
    file_type           = Column(String, default="")
    file_size           = Column(BigInteger, default=0)
    file_url            = Column(Text, default="")       # URL from Cloudinary or local path
    uploaded_by_id      = Column(String, ForeignKey("users.id"), nullable=False)
    uploaded_at         = Column(DateTime(timezone=True), server_default=func.now())
    updated_at          = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    tags                = Column(Text, default="[]")     # JSON
    drawing_number      = Column(String, default="")
    zone                = Column(String, default="")
    floor               = Column(String, default="")
    reviewer_name       = Column(String, default="")
    approved_by         = Column(String, default="")
    approved_at         = Column(DateTime(timezone=True), nullable=True)

    project  = relationship("Project", back_populates="documents")
    uploader = relationship("User", back_populates="documents")
    revisions = relationship("DocumentRevision", back_populates="document", cascade="all, delete-orphan")


class DocumentRevision(Base):
    __tablename__ = "document_revisions"

    id              = Column(String, primary_key=True, default=gen_id)
    document_id     = Column(String, ForeignKey("documents.id"), nullable=False)
    revision_number = Column(String, default="A")
    uploaded_by     = Column(String, default="")
    uploaded_by_id  = Column(String, default="")
    uploaded_at     = Column(DateTime(timezone=True), server_default=func.now())
    status          = Column(String, default="draft")
    suitability_code = Column(String, default="S0")
    description     = Column(Text, default="")
    file_size       = Column(BigInteger, default=0)
    file_name       = Column(String, default="")
    file_url        = Column(Text, default="")
    comments        = Column(Text, default="")

    document = relationship("Document", back_populates="revisions")


class ReviewTask(Base):
    __tablename__ = "review_tasks"

    id               = Column(String, primary_key=True, default=gen_id)
    document_id      = Column(String, ForeignKey("documents.id"), nullable=False)
    project_id       = Column(String, ForeignKey("projects.id"), nullable=False)
    assigned_to      = Column(String, default="")
    assigned_to_id   = Column(String, default="")
    assigned_by      = Column(String, default="")
    status           = Column(String, default="pending")
    due_date         = Column(String, default="")
    created_at       = Column(DateTime(timezone=True), server_default=func.now())
    completed_at     = Column(DateTime(timezone=True), nullable=True)


class ReviewComment(Base):
    __tablename__ = "review_comments"

    id          = Column(String, primary_key=True, default=gen_id)
    task_id     = Column(String, ForeignKey("review_tasks.id"), nullable=False)
    author      = Column(String, default="")
    author_id   = Column(String, default="")
    text        = Column(Text, default="")
    type        = Column(String, default="comment")
    created_at  = Column(DateTime(timezone=True), server_default=func.now())


class ActivityEvent(Base):
    __tablename__ = "activity_events"

    id          = Column(String, primary_key=True, default=gen_id)
    user_id     = Column(String, default="")
    user_name   = Column(String, default="")
    action      = Column(String, default="")
    target      = Column(String, default="")
    project_id  = Column(String, default="")
    document_id = Column(String, default="")
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
