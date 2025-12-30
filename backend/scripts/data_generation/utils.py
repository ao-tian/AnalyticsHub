"""
Utility functions for data generation scripts.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional
import random


def load_icd10_codes(csv_path: str) -> pd.DataFrame:
    """
    Load ICD-10 diagnosis codes from CSV file.
    
    Args:
        csv_path: Path to ICDCodeSet.csv
        
    Returns:
        DataFrame with ICDCode and Description columns
    """
    df = pd.read_csv(csv_path)
    return df[['ICDCode', 'Description']].copy()


def get_common_icd10_codes(icd10_df: pd.DataFrame, categories: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Filter ICD-10 codes to common outpatient diagnosis categories.
    
    Common categories for outpatient visits:
    - I* (Circulatory system - hypertension, heart disease)
    - E* (Endocrine - diabetes)
    - M* (Musculoskeletal - pain, arthritis)
    - Z* (Factors influencing health - checkups, screenings)
    - J* (Respiratory - infections)
    - K* (Digestive)
    
    Args:
        icd10_df: DataFrame with ICD-10 codes
        categories: List of code prefixes to include (e.g., ['I', 'E', 'M', 'Z'])
        
    Returns:
        Filtered DataFrame
    """
    if categories is None:
        categories = ['I', 'E', 'M', 'Z', 'J', 'K', 'N']
    
    # Filter codes that start with any of the categories
    mask = icd10_df['ICDCode'].str[0].isin(categories)
    return icd10_df[mask].copy()


def load_appointments_data(csv_path: str) -> pd.DataFrame:
    """
    Load appointments dataset.
    
    Args:
        csv_path: Path to appointments CSV
        
    Returns:
        DataFrame with appointments data
    """
    df = pd.read_csv(csv_path)
    # Convert date columns to datetime
    df['ScheduledDay'] = pd.to_datetime(df['ScheduledDay'])
    df['AppointmentDay'] = pd.to_datetime(df['AppointmentDay'])
    return df


def get_project_root() -> Path:
    """
    Get the project root directory (AnalyticsHub).
    
    Returns:
        Path object pointing to project root
    """
    current_file = Path(__file__).resolve()
    # Navigate up from backend/scripts/data_generation/utils.py
    # to AnalyticsHub/
    project_root = current_file.parent.parent.parent.parent
    return project_root


def get_data_dir(data_type: str = 'raw') -> Path:
    """
    Get path to data directory.
    
    Args:
        data_type: 'raw' or 'processed'
        
    Returns:
        Path to data directory
    """
    project_root = get_project_root()
    return project_root / 'data' / data_type


def assign_code_by_condition(conditions: Dict[str, bool], 
                             code_map: Dict[str, List[str]]) -> Optional[str]:
    """
    Assign a diagnosis code based on patient conditions.
    
    Args:
        conditions: Dict with condition flags (e.g., {'Hipertension': True, 'Diabetes': False})
        code_map: Dict mapping condition names to lists of ICD-10 codes
        
    Returns:
        ICD-10 code string or None
    """
    # Prioritize conditions (order matters)
    priority_order = ['Diabetes', 'Hipertension', 'Alcoholism', 'Handcap']
    
    for condition in priority_order:
        if conditions.get(condition, False):
            codes = code_map.get(condition, [])
            if codes:
                return random.choice(codes)
    
    # If no specific condition, return a general checkup code
    return code_map.get('General', [None])[0] if code_map.get('General') else None


def get_typical_cpt_codes() -> List[str]:
    """
    Get list of typical CPT codes for outpatient visits.
    
    Common outpatient CPT codes:
    - 99213: Office visit, established patient, level 3 (most common)
    - 99214: Office visit, established patient, level 4
    - 99203: Office visit, new patient, level 3
    - 99204: Office visit, new patient, level 4
    - 99215: Office visit, established patient, level 5
    
    Returns:
        List of common CPT codes
    """
    return [
        '99213',  # Established patient, level 3 (most common)
        '99214',  # Established patient, level 4
        '99203',  # New patient, level 3
        '99204',  # New patient, level 4
        '99215',  # Established patient, level 5
        '99212',  # Established patient, level 2
        '99211',  # Established patient, level 1
        '99205',  # New patient, level 5
        '99202',  # New patient, level 2
        '99201',  # New patient, level 1
    ]


def calculate_billing_amount(cpt_code: str, base_prices: Dict[str, float]) -> float:
    """
    Calculate billing amount based on CPT code.
    
    Args:
        cpt_code: CPT procedure code
        base_prices: Dict mapping CPT codes to base prices
        
    Returns:
        Billing amount (with some random variation)
    """
    base_price = base_prices.get(cpt_code, 150.0)  # Default $150
    
    # Add random variation (+/- 20%)
    variation = random.uniform(0.8, 1.2)
    return round(base_price * variation, 2)


def get_base_cpt_prices() -> Dict[str, float]:
    """
    Get typical base prices for common CPT codes.
    
    Returns:
        Dict mapping CPT codes to base prices in USD
    """
    return {
        '99211': 50.0,   # Level 1
        '99212': 75.0,   # Level 2
        '99213': 120.0,  # Level 3 (most common)
        '99214': 180.0,  # Level 4
        '99215': 250.0,  # Level 5
        '99201': 80.0,   # New patient, level 1
        '99202': 100.0,  # New patient, level 2
        '99203': 150.0,  # New patient, level 3
        '99204': 220.0,  # New patient, level 4
        '99205': 300.0,  # New patient, level 5
    }

