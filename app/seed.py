"""
Seeds the database with the 10 default users.
Run once: python -m app.seed
"""
from app.database import engine, SessionLocal
from app import models
from app.auth import hash_password


def seed():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    users = [
        {"name": "Edgar Gatsinzi",       "email": "edgar@buildflow.rw",    "role": "director",             "department": "Management",        "phone": "+250 788 100 001"},
        {"name": "Alice Uwimana",         "email": "alice@buildflow.rw",    "role": "project_manager",      "department": "Project Management","phone": "+250 788 100 002"},
        {"name": "Jean-Paul Habimana",    "email": "jeanpaul@buildflow.rw", "role": "architect",            "department": "Architecture",      "phone": "+250 788 100 003"},
        {"name": "Marie Mukamana",        "email": "marie@buildflow.rw",    "role": "structural_engineer",  "department": "Structural",        "phone": "+250 788 100 004"},
        {"name": "David Bizimana",        "email": "david@buildflow.rw",    "role": "mep_engineer",         "department": "MEP",               "phone": "+250 788 100 005"},
        {"name": "Grace Ingabire",        "email": "grace@buildflow.rw",    "role": "document_controller",  "department": "Document Control",  "phone": "+250 788 100 006"},
        {"name": "Patrick Nshimiyimana",  "email": "patrick@buildflow.rw",  "role": "quantity_surveyor",    "department": "Cost Management",   "phone": "+250 788 100 007"},
        {"name": "Claudine Uwase",        "email": "claudine@buildflow.rw", "role": "civil_engineer",       "department": "Civil",             "phone": "+250 788 100 008"},
        {"name": "Admin User",            "email": "admin@buildflow.rw",    "role": "company_admin",        "department": "Administration",    "phone": "+250 788 100 009"},
        {"name": "Robert Contractor",     "email": "robert@buildflow.rw",   "role": "contractor",           "department": "Construction",      "phone": "+250 788 100 010"},
    ]

    for u in users:
        exists = db.query(models.User).filter(models.User.email == u["email"]).first()
        if not exists:
            db.add(models.User(
                name=u["name"],
                email=u["email"],
                password=hash_password("password"),
                role=u["role"],
                department=u["department"],
                phone=u["phone"],
                active=True,
            ))
            print(f"  Created: {u['email']}")
        else:
            print(f"  Exists:  {u['email']}")

    db.commit()
    db.close()
    print("Seed complete.")


if __name__ == "__main__":
    seed()
