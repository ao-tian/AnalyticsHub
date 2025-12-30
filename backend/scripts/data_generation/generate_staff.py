"""
Generate synthetic staff/doctor master data.

Creates a staff table with doctors and other staff members,
linked to appointments via neighborhoods/departments.
"""

import pandas as pd
import numpy as np
from faker import Faker
from pathlib import Path
from typing import List, Dict
import random

from .utils import get_project_root, get_data_dir, load_appointments_data

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)


def generate_staff_data(appointments_df: pd.DataFrame, num_doctors: int = 20) -> pd.DataFrame:
    """
    Generate staff/doctor master data.
    
    Args:
        appointments_df: Appointments dataset (to link doctors to neighborhoods)
        num_doctors: Number of doctors to generate
        
    Returns:
        DataFrame with staff data
    """
    # Get unique neighborhoods from appointments
    neighborhoods = appointments_df['Neighbourhood'].unique().tolist()
    
    # Common medical specialties for outpatient clinics
    specialties = [
        'Family Medicine',
        'Internal Medicine',
        'Cardiology',
        'Endocrinology',
        'Orthopedics',
        'Pediatrics',
        'General Practice',
        'Urgent Care',
        'Preventive Medicine',
        'Sports Medicine',
    ]
    
    # Departments map to specialties
    departments = [
        'Primary Care',
        'Cardiology',
        'Endocrinology',
        'Orthopedics',
        'Pediatrics',
        'Urgent Care',
        'General Medicine',
    ]
    
    staff_list = []
    
    # Generate doctors
    for i in range(1, num_doctors + 1):
        specialty = random.choice(specialties)
        
        # Map specialty to department
        dept_mapping = {
            'Family Medicine': 'Primary Care',
            'Internal Medicine': 'General Medicine',
            'Cardiology': 'Cardiology',
            'Endocrinology': 'Endocrinology',
            'Orthopedics': 'Orthopedics',
            'Pediatrics': 'Pediatrics',
            'General Practice': 'Primary Care',
            'Urgent Care': 'Urgent Care',
            'Preventive Medicine': 'Primary Care',
            'Sports Medicine': 'Orthopedics',
        }
        department = dept_mapping.get(specialty, 'General Medicine')
        
        # Assign to 1-3 neighborhoods (doctors can work in multiple locations)
        assigned_neighborhoods = random.sample(
            neighborhoods, 
            k=min(random.randint(1, 3), len(neighborhoods))
        )
        
        # Hire date - spread across last 5 years
        hire_date = fake.date_between(start_date='-5y', end_date='today')
        
        staff_list.append({
            'staff_id': i,
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'role': 'doctor',
            'specialty': specialty,
            'department': department,
            'hire_date': hire_date,
            'email': fake.email(),
            'phone': fake.phone_number(),
            'assigned_neighborhoods': ','.join(assigned_neighborhoods),  # Store as comma-separated
        })
    
    # Add some administrative staff
    for i in range(num_doctors + 1, num_doctors + 6):
        staff_list.append({
            'staff_id': i,
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'role': 'admin',
            'specialty': None,
            'department': 'Administration',
            'hire_date': fake.date_between(start_date='-3y', end_date='today'),
            'email': fake.email(),
            'phone': fake.phone_number(),
            'assigned_neighborhoods': None,
        })
    
    # Add some nurses
    for i in range(num_doctors + 6, num_doctors + 12):
        staff_list.append({
            'staff_id': i,
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'role': 'nurse',
            'specialty': None,
            'department': random.choice(departments),
            'hire_date': fake.date_between(start_date='-4y', end_date='today'),
            'email': fake.email(),
            'phone': fake.phone_number(),
            'assigned_neighborhoods': None,
        })
    
    df = pd.DataFrame(staff_list)
    return df


def assign_doctors_to_appointments(appointments_df: pd.DataFrame, 
                                   staff_df: pd.DataFrame) -> pd.Series:
    """
    Assign doctor IDs to appointments based on neighborhood.
    
    Args:
        appointments_df: Appointments dataset
        staff_df: Staff/doctor dataset
        
    Returns:
        Series with doctor_id for each appointment
    """
    # Create mapping of neighborhood to doctor IDs
    neighborhood_to_doctors = {}
    
    doctors = staff_df[staff_df['role'] == 'doctor'].copy()
    
    for _, doctor in doctors.iterrows():
        neighborhoods = doctor['assigned_neighborhoods']
        if pd.notna(neighborhoods):
            for neighborhood in neighborhoods.split(','):
                if neighborhood not in neighborhood_to_doctors:
                    neighborhood_to_doctors[neighborhood] = []
                neighborhood_to_doctors[neighborhood].append(doctor['staff_id'])
    
    # Assign doctors to appointments
    doctor_ids = []
    for _, appointment in appointments_df.iterrows():
        neighborhood = appointment['Neighbourhood']
        available_doctors = neighborhood_to_doctors.get(neighborhood, [])
        
        if available_doctors:
            doctor_id = random.choice(available_doctors)
        else:
            # Fallback: random doctor
            doctor_id = random.choice(doctors['staff_id'].tolist())
        
        doctor_ids.append(doctor_id)
    
    return pd.Series(doctor_ids, name='doctor_id', index=appointments_df.index)


def main():
    """Main function to generate staff data."""
    project_root = get_project_root()
    
    # Paths
    appointments_path = project_root / 'data' / 'raw' / 'appointments' / 'KaggleV2-May-2016.csv'
    output_path = project_root / 'data' / 'raw' / 'staff' / 'staff.csv'
    
    print("Loading appointments data...")
    appointments_df = load_appointments_data(str(appointments_path))
    print(f"Loaded {len(appointments_df):,} appointments")
    
    print("\nGenerating staff data...")
    staff_df = generate_staff_data(appointments_df, num_doctors=20)
    print(f"Generated {len(staff_df)} staff members:")
    print(f"  - Doctors: {len(staff_df[staff_df['role'] == 'doctor'])}")
    print(f"  - Nurses: {len(staff_df[staff_df['role'] == 'nurse'])}")
    print(f"  - Admin: {len(staff_df[staff_df['role'] == 'admin'])}")
    
    # Save staff data
    output_path.parent.mkdir(parents=True, exist_ok=True)
    staff_df.to_csv(output_path, index=False)
    print(f"\n✅ Staff data saved to: {output_path}")
    
    # Also create appointment-doctor mapping
    print("\nAssigning doctors to appointments...")
    appointments_df['doctor_id'] = assign_doctors_to_appointments(appointments_df, staff_df)
    
    # Save appointments with doctor assignments
    appointments_with_doctors_path = project_root / 'data' / 'raw' / 'appointments' / 'appointments_with_doctors.csv'
    appointments_df.to_csv(appointments_with_doctors_path, index=False)
    print(f"✅ Appointments with doctor assignments saved to: {appointments_with_doctors_path}")
    
    print("\n" + "="*60)
    print("Staff generation complete!")
    print("="*60)


if __name__ == '__main__':
    main()

