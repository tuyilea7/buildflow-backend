from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.database import engine
from app import models
from app.routers import auth, users, projects, documents, activity
from app.seed import seed
import os

# Create all tables
models.Base.metadata.create_all(bind=engine)

# Seed default users on startup
seed()

app = FastAPI(
    title="BuildFlow AI API",
    description="Construction Document Management System — Backend API",
    version="1.0.0",
)

# ── CORS must be added FIRST before any other middleware or mounts ─────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Allow all origins (tighten in production)
    allow_credentials=False,       # Must be False when allow_origins=["*"]
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files locally
uploads_dir = Path("uploads")
uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(documents.router)
app.include_router(activity.router)


@app.get("/")
def root():
    return {"message": "BuildFlow AI API is running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}
