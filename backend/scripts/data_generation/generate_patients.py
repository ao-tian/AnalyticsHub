"""
Generate enhanced patient master data from appointments.

Creates a patient master table with demographics and summary information.
"""

import pandas as pd
import numpy as np
from faker import Faker
from pathlib import Path
from typing import Dict
import random

from .utils import get_project_root, load_appointments_data

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)


def generate_patient_master_data(appointments_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate patient master table from appointments data.
    
    Args:
        appointments_df: Appointments dataset
        
    Returns:
        DataFrame with patient master data
    """
    print("Creating patient master data from appointments...")
    
    # Get unique patients with their first appointment data
    patient_data = appointments_df.groupby('PatientId').agg({
        'ScheduledDay': 'min',  # First appointment date
        'Age': 'first',  # Age at first appointment
        'Gender': 'first',
        'Neighbourhood': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],  # Most common neighborhood
        'Scholarship': 'first',
        'Hipertension': 'max',  # Ever had hypertension
        'Diabetes': 'max',  # Ever had diabetes
        'Alcoholism': 'max',
        'Handcap': 'max',
        'AppointmentID': 'count',  # Total appointments
    }).reset_index()
    
    patient_data.columns = [
        'patient_id',
        'first_appointment_date',
        'age_at_registration',
        'gender',
        'primary_neighborhood',
        'has_scholarship',
        'has_hypertension',
        'has_diabetes',
        'has_alcoholism',
        'has_handicap',
        'total_appointments'
    ]
    
    # Calculate current age (assuming appointments are from 2016)
    base_year = pd.to_datetime('2016-05-01')
    patient_data['registration_date'] = pd.to_datetime(patient_data['first_appointment_date'])
    patient_data['age_at_base'] = patient_data['age_at_registration']
    
    # Generate synthetic contact information (for demo purposes only)
    patient_data['email'] = patient_data['patient_id'].apply(
        lambda x: fake.email() if random.random() > 0.1 else None  # 90% have email
    )
    patient_data['phone'] = patient_data['patient_id'].apply(
        lambda x: fake.phone_number() if random.random() > 0.05 else None  # 95% have phone
    )
    
    # Generate patient status
    # Active = has appointment in last 6 months (assuming data is from May 2016)
    last_appt_date = appointments_df.groupby('PatientId')['ScheduledDay'].max()
    patient_data = patient_data.merge(
        last_appt_date.rename('last_appointment_date').reset_index(),
        left_on='patient_id',
        right_on='PatientId',
        how='left'
    )
    
    # Determine status
    # Convert last_appointment_date to datetime if needed and make timezone-naive
    patient_data['last_appointment_date'] = pd.to_datetime(patient_data['last_appointment_date'])
    if patient_data['last_appointment_date'].dt.tz is not None:
        patient_data['last_appointment_date'] = patient_data['last_appointment_date'].dt.tz_localize(None)
    
    cutoff_date = pd.to_datetime('2016-04-01')  # 1 month before end of data
    patient_data['status'] = patient_data['last_appointment_date'].apply(
        lambda x: 'active' if pd.notna(x) and x >= cutoff_date else 'inactive'
    )
    
    # Drop intermediate columns
    patient_data = patient_data.drop(columns=['PatientId', 'last_appointment_date'])
    
    # Reorder columns
    column_order = [
        'patient_id',
        'gender',
        'age_at_registration',
        'registration_date',
        'primary_neighborhood',
        'has_scholarship',
        'has_hypertension',
        'has_diabetes',
        'has_alcoholism',
        'has_handicap',
        'total_appointments',
        'status',
        'email',
        'phone',
    ]
    
    patient_data = patient_data[column_order]
    
    return patient_data


def main():
    """Main function to generate patient master data."""
    project_root = get_project_root()
    
    # Paths
    appointments_path = project_root / 'data' / 'raw' / 'appointments' / 'KaggleV2-May-2016.csv'
    output_path = project_root / 'data' / 'raw' / 'patients' / 'patients.csv'
    
    print("Loading appointments data...")
    appointments_df = load_appointments_data(str(appointments_path))
    print(f"Loaded {len(appointments_df):,} appointments")
    
    print("\nGenerating patient master data...")
    patients_df = generate_patient_master_data(appointments_df)
    
    print(f"\n✅ Generated {len(patients_df):,} patient records")
    print(f"\nPatient Summary:")
    print(f"  Unique Patients: {len(patients_df):,}")
    print(f"  Active Patients: {len(patients_df[patients_df['status'] == 'active']):,}")
    print(f"  Inactive Patients: {len(patients_df[patients_df['status'] == 'inactive']):,}")
    print(f"\nGender Distribution:")
    print(patients_df['gender'].value_counts())
    print(f"\nAge Range: {patients_df['age_at_registration'].min()} - {patients_df['age_at_registration'].max()}")
    print(f"\nCondition Prevalence:")
    print(f"  Hypertension: {patients_df['has_hypertension'].sum():,} ({patients_df['has_hypertension'].mean()*100:.1f}%)")
    print(f"  Diabetes: {patients_df['has_diabetes'].sum():,} ({patients_df['has_diabetes'].mean()*100:.1f}%)")
    
    # Save patient data
    output_path.parent.mkdir(parents=True, exist_ok=True)
    patients_df.to_csv(output_path, index=False)
    print(f"\n✅ Patient data saved to: {output_path}")
    
    print("\n" + "="*60)
    print("Patient master data generation complete!")
    print("="*60)


if __name__ == '__main__':
    main()

