"""
ETL Pipeline to load CSV data into PostgreSQL database.

Processes raw CSV files and loads them into the database tables.
"""

import pandas as pd
from pathlib import Path
from sqlalchemy.orm import Session
from datetime import datetime
import sys
from typing import Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import SessionLocal, Base, engine
from database.models import (
    Staff, Patient, Appointment, Diagnosis, Billing,
    StaffRole, PatientStatus, AppointmentStatus, PaymentStatus, InsuranceType
)


def get_project_root() -> Path:
    """Get project root directory."""
    current_file = Path(__file__).resolve()
    return current_file.parent.parent.parent.parent


def load_staff_data(db: Session, csv_path: Path, batch_size: int = 1000):
    """Load staff data from CSV."""
    print(f"Loading staff data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    print(f"  Found {len(df)} staff records")
    
    count = 0
    for _, row in df.iterrows():
        staff = Staff(
            id=int(row['staff_id']),
            first_name=str(row['first_name']),
            last_name=str(row['last_name']),
            role=StaffRole(row['role']),
            specialty=str(row['specialty']) if pd.notna(row['specialty']) else None,
            department=str(row['department']) if pd.notna(row['department']) else None,
            hire_date=pd.to_datetime(row['hire_date']).date(),
            email=str(row['email']) if pd.notna(row['email']) else None,
            phone=str(row['phone']) if pd.notna(row['phone']) else None,
            assigned_neighborhoods=str(row['assigned_neighborhoods']) if pd.notna(row['assigned_neighborhoods']) else None,
        )
        db.merge(staff)  # Use merge to handle duplicates
        count += 1
        
        if count % batch_size == 0:
            db.commit()
            print(f"  Loaded {count} staff records...")
    
    db.commit()
    print(f"✅ Loaded {count} staff records")


def load_patients_data(db: Session, csv_path: Path, batch_size: int = 5000):
    """Load patient data from CSV."""
    print(f"Loading patients data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    print(f"  Found {len(df)} patient records")
    
    count = 0
    for _, row in df.iterrows():
        patient = Patient(
            id=str(row['patient_id']),
            gender=str(row['gender']),
            age_at_registration=int(row['age_at_registration']),
            registration_date=pd.to_datetime(row['registration_date']).date(),
            primary_neighborhood=str(row['primary_neighborhood']) if pd.notna(row['primary_neighborhood']) else None,
            has_scholarship=bool(row['has_scholarship']) if pd.notna(row['has_scholarship']) else False,
            has_hypertension=bool(row['has_hypertension']) if pd.notna(row['has_hypertension']) else False,
            has_diabetes=bool(row['has_diabetes']) if pd.notna(row['has_diabetes']) else False,
            has_alcoholism=bool(row['has_alcoholism']) if pd.notna(row['has_alcoholism']) else False,
            has_handicap=bool(row['has_handicap']) if pd.notna(row['has_handicap']) else False,
            total_appointments=int(row['total_appointments']) if pd.notna(row['total_appointments']) else 0,
            status=PatientStatus(row['status']) if pd.notna(row['status']) else PatientStatus.ACTIVE,
            email=str(row['email']) if pd.notna(row['email']) else None,
            phone=str(row['phone']) if pd.notna(row['phone']) else None,
        )
        db.merge(patient)
        count += 1
        
        if count % batch_size == 0:
            db.commit()
            print(f"  Loaded {count} patient records...")
    
    db.commit()
    print(f"✅ Loaded {count} patient records")


def load_appointments_data(db: Session, csv_path: Path, batch_size: int = 5000):
    """Load appointments data from CSV."""
    print(f"Loading appointments data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    print(f"  Found {len(df)} appointment records")
    
    # Check if appointments_with_doctors.csv exists (has doctor_id)
    appointments_with_doctors_path = csv_path.parent / 'appointments_with_doctors.csv'
    if appointments_with_doctors_path.exists():
        print("  Using appointments_with_doctors.csv for doctor assignments...")
        df = pd.read_csv(appointments_with_doctors_path)
        has_doctor_id = 'doctor_id' in df.columns
    else:
        has_doctor_id = False
    
    count = 0
    for _, row in df.iterrows():
        # Map No-show to status
        no_show = str(row['No-show']).strip()
        if no_show == 'Yes':
            status = AppointmentStatus.NO_SHOW
        elif no_show == 'No':
            status = AppointmentStatus.COMPLETED
        else:
            status = AppointmentStatus.CANCELLED
        
        appointment = Appointment(
            id=int(row['AppointmentID']),
            patient_id=str(row['PatientId']),
            doctor_id=int(row['doctor_id']) if has_doctor_id and pd.notna(row.get('doctor_id')) else None,
            scheduled_day=pd.to_datetime(row['ScheduledDay']),
            appointment_day=pd.to_datetime(row['AppointmentDay']).date(),
            age=int(row['Age']) if pd.notna(row['Age']) else None,
            gender=str(row['Gender']) if pd.notna(row['Gender']) else None,
            neighbourhood=str(row['Neighbourhood']) if pd.notna(row['Neighbourhood']) else None,
            scholarship=bool(row['Scholarship']) if pd.notna(row['Scholarship']) else False,
            hipertension=bool(row['Hipertension']) if pd.notna(row['Hipertension']) else False,
            diabetes=bool(row['Diabetes']) if pd.notna(row['Diabetes']) else False,
            alcoholism=bool(row['Alcoholism']) if pd.notna(row['Alcoholism']) else False,
            handcap=bool(row['Handcap']) if pd.notna(row['Handcap']) else False,
            sms_received=bool(row['SMS_received']) if pd.notna(row['SMS_received']) else False,
            no_show=no_show,
            status=status,
        )
        db.merge(appointment)
        count += 1
        
        if count % batch_size == 0:
            db.commit()
            print(f"  Loaded {count} appointment records...")
    
    db.commit()
    print(f"✅ Loaded {count} appointment records")


def load_diagnoses_data(db: Session, csv_path: Path, batch_size: int = 5000):
    """Load diagnoses data from CSV."""
    print(f"Loading diagnoses data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    print(f"  Found {len(df)} diagnosis records")
    
    count = 0
    for _, row in df.iterrows():
        diagnosis = Diagnosis(
            id=int(row['visit_id']),
            visit_id=int(row['visit_id']),
            patient_id=str(row['patient_id']),
            appointment_id=int(row['appointment_id']),
            diagnosis_code=str(row['diagnosis_code']),
            diagnosis_description=str(row['diagnosis_description']) if pd.notna(row['diagnosis_description']) else None,
            visit_date=pd.to_datetime(row['visit_date']).date(),
            is_primary=bool(row['is_primary']) if pd.notna(row.get('is_primary')) else True,
        )
        db.merge(diagnosis)
        count += 1
        
        if count % batch_size == 0:
            db.commit()
            print(f"  Loaded {count} diagnosis records...")
    
    db.commit()
    print(f"✅ Loaded {count} diagnosis records")


def load_billing_data(db: Session, csv_path: Path, batch_size: int = 5000):
    """Load billing data from CSV."""
    print(f"Loading billing data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    print(f"  Found {len(df)} billing records")
    
    count = 0
    for _, row in df.iterrows():
        billing = Billing(
            id=int(row['billing_id']),
            appointment_id=int(row['appointment_id']),
            patient_id=str(row['patient_id']),
            visit_date=pd.to_datetime(row['visit_date']).date(),
            service_date=pd.to_datetime(row['service_date']).date(),
            cpt_code=str(row['cpt_code']),
            billing_amount=float(row['billing_amount']),
            amount_paid=float(row['amount_paid']) if pd.notna(row['amount_paid']) else 0.0,
            amount_outstanding=float(row['amount_outstanding']) if pd.notna(row['amount_outstanding']) else 0.0,
            insurance_type=InsuranceType(row['insurance_type']),
            payment_status=PaymentStatus(row['payment_status']),
            payment_date=pd.to_datetime(row['payment_date']).date() if pd.notna(row.get('payment_date')) else None,
        )
        db.merge(billing)
        count += 1
        
        if count % batch_size == 0:
            db.commit()
            print(f"  Loaded {count} billing records...")
    
    db.commit()
    print(f"✅ Loaded {count} billing records")


def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")


def main():
    """Main ETL pipeline function."""
    project_root = get_project_root()
    data_dir = project_root / 'data' / 'raw'
    
    print("="*70)
    print("ETL PIPELINE - Loading Data into Database")
    print("="*70)
    
    # Create tables
    create_tables()
    
    db = SessionLocal()
    try:
        # Load data in dependency order
        print("\n" + "="*70)
        print("Loading Data Files")
        print("="*70)
        
        # 1. Staff (no dependencies)
        staff_path = data_dir / 'staff' / 'staff.csv'
        if staff_path.exists():
            load_staff_data(db, staff_path)
        else:
            print(f"⚠️  Staff file not found: {staff_path}")
        
        # 2. Patients (no dependencies)
        patients_path = data_dir / 'patients' / 'patients.csv'
        if patients_path.exists():
            load_patients_data(db, patients_path)
        else:
            print(f"⚠️  Patients file not found: {patients_path}")
        
        # 3. Appointments (depends on patients and staff)
        appointments_path = data_dir / 'appointments' / 'KaggleV2-May-2016.csv'
        if appointments_path.exists():
            load_appointments_data(db, appointments_path)
        else:
            print(f"⚠️  Appointments file not found: {appointments_path}")
        
        # 4. Diagnoses (depends on appointments and patients)
        diagnoses_path = data_dir / 'patients' / 'diagnoses.csv'
        if diagnoses_path.exists():
            load_diagnoses_data(db, diagnoses_path)
        else:
            print(f"⚠️  Diagnoses file not found: {diagnoses_path}")
        
        # 5. Billing (depends on appointments and patients)
        billing_path = data_dir / 'billing' / 'billing.csv'
        if billing_path.exists():
            load_billing_data(db, billing_path)
        else:
            print(f"⚠️  Billing file not found: {billing_path}")
        
        print("\n" + "="*70)
        print("ETL PIPELINE COMPLETE!")
        print("="*70)
        print("\n✅ All data loaded into database successfully!")
        print("\n📊 Next steps:")
        print("   1. Verify data with validation queries")
        print("   2. Build analytics queries")
        print("   3. Create dashboards")
        print("="*70)
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error during ETL: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    main()

