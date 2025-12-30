"""
Database configuration and connection
Similar to StellarPoints db.js structure
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/analytics_hub"
)

engine = create_engine(DATABASE_URL, echo=False)  # Set echo=True for SQL logging
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Import models to register them with Base
from .models import Staff, Patient, Appointment, Diagnosis, Billing

__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    "Staff",
    "Patient",
    "Appointment",
    "Diagnosis",
    "Billing",
]

