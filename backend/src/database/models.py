"""
SQLAlchemy database models for Healthcare Clinic Analytics Platform.

Defines all database tables and their relationships.
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, DateTime, 
    ForeignKey, Text, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from . import Base


# Enums
class AppointmentStatus(str, enum.Enum):
    COMPLETED = "completed"
    NO_SHOW = "no_show"
    CANCELLED = "cancelled"


class StaffRole(str, enum.Enum):
    DOCTOR = "doctor"
    NURSE = "nurse"
    ADMIN = "admin"


class PatientStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class PaymentStatus(str, enum.Enum):
    PAID = "paid"
    PENDING = "pending"
    DENIED = "denied"
    PARTIAL = "partial"


class InsuranceType(str, enum.Enum):
    PRIVATE = "Private"
    MEDICARE = "Medicare"
    MEDICAID = "Medicaid"
    GOVERNMENT = "Government"
    UNINSURED = "Uninsured"


# Table Models
class Staff(Base):
    """Staff/Doctor master table."""
    __tablename__ = "staff"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(StaffRole), nullable=False, index=True)
    specialty = Column(String(100), nullable=True)  # Only for doctors
    department = Column(String(100), nullable=True)
    hire_date = Column(Date, nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    assigned_neighborhoods = Column(Text, nullable=True)  # Comma-separated list
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    appointments = relationship("Appointment", back_populates="doctor")
    
    def __repr__(self):
        return f"<Staff(id={self.id}, name={self.first_name} {self.last_name}, role={self.role})>"


class Patient(Base):
    """Patient master table."""
    __tablename__ = "patients"
    
    id = Column(String(50), primary_key=True, index=True)  # Using PatientId from dataset
    gender = Column(String(1), nullable=False)  # 'M' or 'F'
    age_at_registration = Column(Integer, nullable=False)
    registration_date = Column(Date, nullable=False, index=True)
    primary_neighborhood = Column(String(100), nullable=True)
    has_scholarship = Column(Boolean, default=False)
    has_hypertension = Column(Boolean, default=False)
    has_diabetes = Column(Boolean, default=False)
    has_alcoholism = Column(Boolean, default=False)
    has_handicap = Column(Boolean, default=False)
    total_appointments = Column(Integer, default=0)
    status = Column(SQLEnum(PatientStatus), default=PatientStatus.ACTIVE, index=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    appointments = relationship("Appointment", back_populates="patient")
    diagnoses = relationship("Diagnosis", back_populates="patient")
    billing_records = relationship("Billing", back_populates="patient")
    
    # Indexes
    __table_args__ = (
        Index('idx_patient_status_registration', 'status', 'registration_date'),
    )
    
    def __repr__(self):
        return f"<Patient(id={self.id}, gender={self.gender}, age={self.age_at_registration})>"


class Appointment(Base):
    """Appointments table - main scheduling data."""
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)  # AppointmentID
    patient_id = Column(String(50), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("staff.id"), nullable=True, index=True)
    
    scheduled_day = Column(DateTime(timezone=True), nullable=False, index=True)
    appointment_day = Column(Date, nullable=False, index=True)
    
    age = Column(Integer, nullable=True)
    gender = Column(String(1), nullable=True)  # 'M' or 'F'
    neighbourhood = Column(String(100), nullable=True, index=True)
    
    scholarship = Column(Boolean, default=False)  # Insurance indicator
    hipertension = Column(Boolean, default=False)
    diabetes = Column(Boolean, default=False)
    alcoholism = Column(Boolean, default=False)
    handcap = Column(Boolean, default=False)
    
    sms_received = Column(Boolean, default=False)
    no_show = Column(String(10), nullable=False)  # 'Yes' or 'No'
    status = Column(SQLEnum(AppointmentStatus), nullable=False, index=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Staff", back_populates="appointments")
    diagnosis = relationship("Diagnosis", back_populates="appointment", uselist=False)
    billing = relationship("Billing", back_populates="appointment", uselist=False)
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_appointment_date_status', 'appointment_day', 'status'),
        Index('idx_appointment_patient_date', 'patient_id', 'appointment_day'),
        Index('idx_appointment_doctor_date', 'doctor_id', 'appointment_day'),
    )
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, patient_id={self.patient_id}, date={self.appointment_day}, status={self.status})>"


class Diagnosis(Base):
    """Diagnosis assignments for visits."""
    __tablename__ = "diagnoses"
    
    id = Column(Integer, primary_key=True, index=True)
    visit_id = Column(Integer, nullable=False, unique=True)
    patient_id = Column(String(50), ForeignKey("patients.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=False, unique=True)
    
    diagnosis_code = Column(String(20), nullable=False, index=True)  # ICD-10 code
    diagnosis_description = Column(Text, nullable=True)
    visit_date = Column(Date, nullable=False, index=True)
    is_primary = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="diagnoses")
    appointment = relationship("Appointment", back_populates="diagnosis")
    
    # Indexes
    __table_args__ = (
        Index('idx_diagnosis_code_date', 'diagnosis_code', 'visit_date'),
        Index('idx_diagnosis_patient_date', 'patient_id', 'visit_date'),
    )
    
    def __repr__(self):
        return f"<Diagnosis(id={self.id}, code={self.diagnosis_code}, patient={self.patient_id})>"


class Billing(Base):
    """Billing/revenue records for visits."""
    __tablename__ = "billing"
    
    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=False, unique=True)
    patient_id = Column(String(50), ForeignKey("patients.id"), nullable=False, index=True)
    
    visit_date = Column(Date, nullable=False, index=True)
    service_date = Column(Date, nullable=False)
    
    cpt_code = Column(String(20), nullable=False, index=True)  # Procedure code
    billing_amount = Column(Float, nullable=False)
    amount_paid = Column(Float, nullable=False, default=0.0)
    amount_outstanding = Column(Float, nullable=False, default=0.0)
    
    insurance_type = Column(SQLEnum(InsuranceType), nullable=False, index=True)
    payment_status = Column(SQLEnum(PaymentStatus), nullable=False, index=True)
    payment_date = Column(Date, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="billing_records")
    appointment = relationship("Appointment", back_populates="billing")
    
    # Indexes for analytics queries
    __table_args__ = (
        Index('idx_billing_date_status', 'visit_date', 'payment_status'),
        Index('idx_billing_insurance_status', 'insurance_type', 'payment_status'),
        Index('idx_billing_cpt_date', 'cpt_code', 'visit_date'),
        Index('idx_billing_amount_date', 'billing_amount', 'visit_date'),
    )
    
    def __repr__(self):
        return f"<Billing(id={self.id}, appointment={self.appointment_id}, amount={self.billing_amount}, status={self.payment_status})>"

