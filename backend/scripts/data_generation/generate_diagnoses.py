"""
Generate diagnosis assignments for appointments/visits using ICD-10 codes.

Assigns realistic diagnosis codes based on patient conditions and demographics.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List
import random

from .utils import (
    get_project_root, 
    load_appointments_data,
    load_icd10_codes,
    get_common_icd10_codes,
    assign_code_by_condition
)

random.seed(42)
np.random.seed(42)


def create_diagnosis_code_map(icd10_df: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Create a mapping of condition types to ICD-10 codes.
    
    Args:
        icd10_df: DataFrame with ICD-10 codes
        
    Returns:
        Dict mapping condition names to lists of ICD-10 codes
    """
    code_map = {}
    
    # Hypertension codes (I10-I16)
    hypertension_codes = icd10_df[
        icd10_df['ICDCode'].str.startswith('I10')
    ]['ICDCode'].tolist()
    if hypertension_codes:
        code_map['Hipertension'] = hypertension_codes[:5]  # Take first 5
    
    # Diabetes codes (E08-E13)
    diabetes_codes = icd10_df[
        (icd10_df['ICDCode'].str.startswith('E08')) |
        (icd10_df['ICDCode'].str.startswith('E09')) |
        (icd10_df['ICDCode'].str.startswith('E10')) |
        (icd10_df['ICDCode'].str.startswith('E11')) |
        (icd10_df['ICDCode'].str.startswith('E13'))
    ]['ICDCode'].tolist()
    if diabetes_codes:
        code_map['Diabetes'] = diabetes_codes[:10]
    
    # General checkup codes (Z00)
    checkup_codes = icd10_df[
        icd10_df['ICDCode'].str.startswith('Z00')
    ]['ICDCode'].tolist()
    if checkup_codes:
        code_map['General'] = checkup_codes[:5]
    
    # Respiratory infections (J00-J06)
    respiratory_codes = icd10_df[
        (icd10_df['ICDCode'].str.startswith('J0'))
    ]['ICDCode'].tolist()
    if respiratory_codes:
        code_map['Respiratory'] = respiratory_codes[:10]
    
    # Musculoskeletal pain (M54)
    pain_codes = icd10_df[
        icd10_df['ICDCode'].str.startswith('M54')
    ]['ICDCode'].tolist()
    if pain_codes:
        code_map['Pain'] = pain_codes[:5]
    
    # Digestive issues (K20-K29)
    digestive_codes = icd10_df[
        icd10_df['ICDCode'].str.startswith('K2')
    ]['ICDCode'].tolist()
    if digestive_codes:
        code_map['Digestive'] = digestive_codes[:5]
    
    return code_map


def assign_diagnoses_to_visits(appointments_df: pd.DataFrame,
                                icd10_df: pd.DataFrame,
                                only_completed: bool = True) -> pd.DataFrame:
    """
    Assign ICD-10 diagnosis codes to completed visits.
    
    Args:
        appointments_df: Appointments dataset
        icd10_df: ICD-10 codes DataFrame
        only_completed: Only assign to completed appointments (not no-shows)
        
    Returns:
        DataFrame with visit_id, patient_id, appointment_id, diagnosis_code, diagnosis_description
    """
    # Filter to completed appointments only
    if only_completed:
        visits_df = appointments_df[appointments_df['No-show'] == 'No'].copy()
    else:
        visits_df = appointments_df.copy()
    
    print(f"Assigning diagnoses to {len(visits_df):,} visits...")
    
    # Get common codes
    common_codes = get_common_icd10_codes(icd10_df)
    code_map = create_diagnosis_code_map(common_codes)
    
    # Create a lookup dict for code descriptions
    code_description_map = dict(zip(icd10_df['ICDCode'], icd10_df['Description']))
    
    diagnoses = []
    
    for idx, appointment in visits_df.iterrows():
        # Get patient conditions
        conditions = {
            'Hipertension': bool(appointment['Hipertension']),
            'Diabetes': bool(appointment['Diabetes']),
            'Alcoholism': bool(appointment['Alcoholism']),
            'Handcap': bool(appointment['Handcap']),
        }
        
        # Assign diagnosis code based on conditions
        diagnosis_code = assign_code_by_condition(conditions, code_map)
        
        # If no code assigned, use a general checkup code or random common code
        if diagnosis_code is None:
            # Use general checkup or random from common codes
            if random.random() < 0.3:  # 30% chance of general checkup
                diagnosis_code = random.choice(code_map.get('General', ['Z00.00']))
            else:
                # Random from common codes, weighted by first letter
                # Prefer I, E, M, Z codes
                preferred_prefixes = ['I', 'E', 'M', 'Z', 'J']
                preferred_codes = common_codes[
                    common_codes['ICDCode'].str[0].isin(preferred_prefixes)
                ]['ICDCode'].tolist()
                if preferred_codes:
                    diagnosis_code = random.choice(preferred_codes[:50])  # Sample from top 50
                else:
                    diagnosis_code = random.choice(common_codes['ICDCode'].head(100).tolist())
        
        # Get description
        diagnosis_description = code_description_map.get(
            diagnosis_code, 
            f'Diagnosis code {diagnosis_code}'
        )
        
        diagnoses.append({
            'visit_id': idx + 1,  # Simple sequential ID
            'patient_id': appointment['PatientId'],
            'appointment_id': appointment['AppointmentID'],
            'diagnosis_code': diagnosis_code,
            'diagnosis_description': diagnosis_description,
            'visit_date': appointment['AppointmentDay'],
            'is_primary': True,  # All are primary diagnoses for now
        })
    
    diagnoses_df = pd.DataFrame(diagnoses)
    return diagnoses_df


def main():
    """Main function to generate diagnosis assignments."""
    project_root = get_project_root()
    
    # Paths
    appointments_path = project_root / 'data' / 'raw' / 'appointments' / 'KaggleV2-May-2016.csv'
    icd10_path = project_root / 'data' / 'raw' / 'reference' / 'ICDCodeSet.csv'
    output_path = project_root / 'data' / 'raw' / 'patients' / 'diagnoses.csv'
    
    print("Loading data...")
    appointments_df = load_appointments_data(str(appointments_path))
    icd10_df = load_icd10_codes(str(icd10_path))
    
    print(f"Loaded {len(appointments_df):,} appointments")
    print(f"Loaded {len(icd10_df):,} ICD-10 codes")
    
    print("\nAssigning diagnoses to visits...")
    diagnoses_df = assign_diagnoses_to_visits(appointments_df, icd10_df, only_completed=True)
    
    print(f"\n✅ Generated {len(diagnoses_df):,} diagnosis assignments")
    print(f"\nTop 10 diagnosis codes:")
    print(diagnoses_df['diagnosis_code'].value_counts().head(10))
    
    # Save diagnoses
    output_path.parent.mkdir(parents=True, exist_ok=True)
    diagnoses_df.to_csv(output_path, index=False)
    print(f"\n✅ Diagnoses saved to: {output_path}")
    
    print("\n" + "="*60)
    print("Diagnosis assignment complete!")
    print("="*60)


if __name__ == '__main__':
    main()

