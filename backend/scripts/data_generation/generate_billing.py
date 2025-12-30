"""
Generate billing/revenue data for visits.

Creates billing records with CPT procedure codes, billing amounts,
payment status, and insurance information.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict
import random

from .utils import (
    get_project_root,
    load_appointments_data,
    get_typical_cpt_codes,
    get_base_cpt_prices,
    calculate_billing_amount
)

random.seed(42)
np.random.seed(42)


def assign_cpt_code(is_new_patient: bool = False) -> str:
    """
    Assign a CPT code based on patient status and complexity.
    
    Args:
        is_new_patient: Whether this is a new patient visit
        
    Returns:
        CPT code string
    """
    cpt_codes = get_typical_cpt_codes()
    
    if is_new_patient:
        # New patient codes (higher base prices)
        new_patient_codes = [code for code in cpt_codes if code.startswith('9920')]
        # Weight toward level 3 (most common)
        weights = [0.1, 0.2, 0.4, 0.2, 0.1]  # levels 1-5
        return np.random.choice(new_patient_codes[:5], p=weights)
    else:
        # Established patient codes
        established_codes = [code for code in cpt_codes if code.startswith('9921')]
        # Weight heavily toward level 3 (most common)
        weights = [0.05, 0.1, 0.6, 0.2, 0.05]  # levels 1-5
        return np.random.choice(established_codes[:5], p=weights)


def determine_payment_status() -> str:
    """
    Determine payment status with realistic distribution.
    
    Returns:
        Payment status ('paid', 'pending', 'denied', 'partial')
    """
    # Realistic distribution: most are paid, some pending, few denied
    return np.random.choice(
        ['paid', 'pending', 'denied', 'partial'],
        p=[0.75, 0.20, 0.03, 0.02]
    )


def assign_insurance_type(scholarship: int) -> str:
    """
    Assign insurance type based on scholarship flag.
    
    Args:
        scholarship: Scholarship flag from appointments (0 or 1)
        
    Returns:
        Insurance type string
    """
    if scholarship == 1:
        # Scholarship might indicate government insurance
        return np.random.choice(
            ['Medicaid', 'Government', 'Uninsured'],
            p=[0.6, 0.3, 0.1]
        )
    else:
        # Private insurance more common
        return np.random.choice(
            ['Private', 'Medicare', 'Medicaid', 'Uninsured'],
            p=[0.65, 0.20, 0.10, 0.05]
        )


def calculate_amount_paid(billing_amount: float, payment_status: str, 
                          insurance_type: str) -> float:
    """
    Calculate amount paid based on billing amount and insurance.
    
    Args:
        billing_amount: Total billing amount
        payment_status: Payment status
        insurance_type: Type of insurance
        
    Returns:
        Amount paid
    """
    if payment_status == 'paid':
        # Different insurance types pay different amounts
        insurance_coverage = {
            'Private': 0.85,  # Insurance typically pays 85% after deductible
            'Medicare': 0.80,
            'Medicaid': 0.90,
            'Government': 0.85,
            'Uninsured': 0.50,  # Self-pay discount
        }
        coverage_rate = insurance_coverage.get(insurance_type, 0.80)
        return round(billing_amount * coverage_rate, 2)
    elif payment_status == 'partial':
        # Partial payment (50-80% of billed amount)
        return round(billing_amount * random.uniform(0.5, 0.8), 2)
    elif payment_status == 'denied':
        return 0.0
    else:  # pending
        return 0.0


def generate_billing_for_visits(appointments_df: pd.DataFrame,
                                 diagnoses_df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Generate billing records for completed visits.
    
    Args:
        appointments_df: Appointments dataset
        diagnoses_df: Optional diagnoses DataFrame to link billing to diagnoses
        
    Returns:
        DataFrame with billing records
    """
    # Filter to completed appointments only
    visits_df = appointments_df[appointments_df['No-show'] == 'No'].copy()
    
    print(f"Generating billing for {len(visits_df):,} visits...")
    
    # Track if patient is new (first appointment) vs established
    patient_first_appointment = visits_df.groupby('PatientId')['ScheduledDay'].min()
    
    # Get base prices
    base_prices = get_base_cpt_prices()
    
    billing_records = []
    
    for idx, appointment in visits_df.iterrows():
        patient_id = appointment['PatientId']
        
        # Determine if new patient (first appointment for this patient)
        first_appt_date = patient_first_appointment[patient_id]
        is_new_patient = appointment['ScheduledDay'] == first_appt_date
        
        # Assign CPT code
        cpt_code = assign_cpt_code(is_new_patient=is_new_patient)
        
        # Calculate billing amount
        billing_amount = calculate_billing_amount(cpt_code, base_prices)
        
        # Determine insurance and payment
        insurance_type = assign_insurance_type(appointment['Scholarship'])
        payment_status = determine_payment_status()
        amount_paid = calculate_amount_paid(billing_amount, payment_status, insurance_type)
        
        # Payment date (if paid)
        if payment_status == 'paid':
            # Payment typically 15-60 days after visit
            payment_date = appointment['AppointmentDay'] + pd.Timedelta(
                days=random.randint(15, 60)
            )
        elif payment_status == 'partial':
            payment_date = appointment['AppointmentDay'] + pd.Timedelta(
                days=random.randint(20, 90)
            )
        else:
            payment_date = None
        
        billing_records.append({
            'billing_id': idx + 1,
            'appointment_id': appointment['AppointmentID'],
            'patient_id': patient_id,
            'visit_date': appointment['AppointmentDay'],
            'cpt_code': cpt_code,
            'billing_amount': billing_amount,
            'amount_paid': amount_paid,
            'amount_outstanding': round(billing_amount - amount_paid, 2),
            'insurance_type': insurance_type,
            'payment_status': payment_status,
            'payment_date': payment_date,
            'service_date': appointment['AppointmentDay'],
        })
    
    billing_df = pd.DataFrame(billing_records)
    return billing_df


def main():
    """Main function to generate billing data."""
    project_root = get_project_root()
    
    # Paths
    appointments_path = project_root / 'data' / 'raw' / 'appointments' / 'KaggleV2-May-2016.csv'
    output_path = project_root / 'data' / 'raw' / 'billing' / 'billing.csv'
    
    print("Loading appointments data...")
    appointments_df = load_appointments_data(str(appointments_path))
    print(f"Loaded {len(appointments_df):,} appointments")
    
    # Check if diagnoses exist (optional)
    diagnoses_path = project_root / 'data' / 'raw' / 'patients' / 'diagnoses.csv'
    diagnoses_df = None
    if diagnoses_path.exists():
        print("Loading diagnoses data...")
        diagnoses_df = pd.read_csv(diagnoses_path)
        print(f"Loaded {len(diagnoses_df):,} diagnoses")
    
    print("\nGenerating billing data...")
    billing_df = generate_billing_for_visits(appointments_df, diagnoses_df)
    
    print(f"\n✅ Generated {len(billing_df):,} billing records")
    print(f"\nBilling Summary:")
    print(f"  Total Billing Amount: ${billing_df['billing_amount'].sum():,.2f}")
    print(f"  Total Amount Paid: ${billing_df['amount_paid'].sum():,.2f}")
    print(f"  Total Outstanding: ${billing_df['amount_outstanding'].sum():,.2f}")
    print(f"\nPayment Status Distribution:")
    print(billing_df['payment_status'].value_counts())
    print(f"\nInsurance Type Distribution:")
    print(billing_df['insurance_type'].value_counts())
    print(f"\nTop CPT Codes:")
    print(billing_df['cpt_code'].value_counts().head(10))
    
    # Save billing data
    output_path.parent.mkdir(parents=True, exist_ok=True)
    billing_df.to_csv(output_path, index=False)
    print(f"\n✅ Billing data saved to: {output_path}")
    
    print("\n" + "="*60)
    print("Billing generation complete!")
    print("="*60)


if __name__ == '__main__':
    main()

