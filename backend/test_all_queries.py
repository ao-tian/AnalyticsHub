#!/usr/bin/env python3
"""
Comprehensive test script for all analytics queries.

Tests all query functions and displays results.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
backend_dir = Path(__file__).parent
src_dir = backend_dir / 'src'
sys.path.insert(0, str(src_dir))

from database.queries import (
    # No-Show Analytics
    get_no_show_rate_by_day_of_week,
    get_no_show_trends_by_month,
    get_repeat_no_show_patients,
    
    # Revenue Analytics
    get_revenue_trends_with_moving_averages,
    get_revenue_by_service_type,
    get_revenue_by_insurance_type,
    get_payment_status_summary,
    
    # Patient Analytics
    get_patient_retention_cohort_analysis,
    get_patient_lifetime_value,
    
    # Doctor/Staff Performance
    get_doctor_performance_ranking,
    get_appointments_per_doctor_by_month,
    
    # Clinical Analytics
    get_top_diagnoses,
    get_diagnosis_trends_by_month,
    
    # Dashboard Summary
    get_dashboard_summary,
)
from database import SessionLocal

def test_query(name, func, *args, **kwargs):
    """Test a single query function."""
    print(f"\n{'='*70}")
    print(f"Testing: {name}")
    print('='*70)
    try:
        db = SessionLocal()
        result = func(db, *args, **kwargs) if args or kwargs else func(db)
        db.close()
        
        if isinstance(result, dict):
            print(f"✅ Result: {type(result).__name__} with {len(result)} keys")
            for key, value in list(result.items())[:10]:  # Show first 10 items
                if isinstance(value, float):
                    print(f"   {key}: {value:,.2f}" if value >= 1000 else f"   {key}: {value:.2f}")
                else:
                    print(f"   {key}: {value}")
        elif isinstance(result, list):
            print(f"✅ Result: {len(result)} rows")
            if result:
                print(f"   Sample (first row):")
                first = result[0]
                if isinstance(first, dict):
                    for key, value in list(first.items())[:5]:  # Show first 5 fields
                        print(f"      {key}: {value}")
                else:
                    print(f"      {first}")
        else:
            print(f"✅ Result: {type(result).__name__}")
            print(f"   {result}")
        
        return True, result
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None

def main():
    """Test all queries."""
    print("="*70)
    print("COMPREHENSIVE QUERY TESTING")
    print("="*70)
    
    results = {}
    
    # Dashboard Summary
    success, result = test_query(
        "Dashboard Summary",
        get_dashboard_summary
    )
    results['dashboard'] = success
    
    # No-Show Analytics
    success, _ = test_query(
        "No-Show Rate by Day of Week",
        get_no_show_rate_by_day_of_week
    )
    results['no_show_day'] = success
    
    success, _ = test_query(
        "No-Show Trends by Month",
        get_no_show_trends_by_month
    )
    results['no_show_month'] = success
    
    success, _ = test_query(
        "Repeat No-Show Patients (3+ no-shows)",
        get_repeat_no_show_patients,
        min_no_shows=3
    )
    results['repeat_no_shows'] = success
    
    # Revenue Analytics
    success, _ = test_query(
        "Revenue Trends with Moving Averages (last 30 days)",
        get_revenue_trends_with_moving_averages,
        days=30
    )
    results['revenue_trends'] = success
    
    success, _ = test_query(
        "Revenue by Service Type (CPT Code)",
        get_revenue_by_service_type
    )
    results['revenue_service'] = success
    
    success, _ = test_query(
        "Revenue by Insurance Type",
        get_revenue_by_insurance_type
    )
    results['revenue_insurance'] = success
    
    success, _ = test_query(
        "Payment Status Summary",
        get_payment_status_summary
    )
    results['payment_status'] = success
    
    # Patient Analytics
    success, _ = test_query(
        "Patient Retention Cohort Analysis",
        get_patient_retention_cohort_analysis
    )
    results['patient_cohort'] = success
    
    success, _ = test_query(
        "Patient Lifetime Value (Top 10)",
        get_patient_lifetime_value
    )
    results['patient_ltv'] = success
    
    # Doctor Performance
    success, _ = test_query(
        "Doctor Performance Ranking",
        get_doctor_performance_ranking
    )
    results['doctor_ranking'] = success
    
    success, _ = test_query(
        "Appointments per Doctor by Month",
        get_appointments_per_doctor_by_month
    )
    results['doctor_monthly'] = success
    
    # Clinical Analytics
    success, _ = test_query(
        "Top Diagnoses (Top 10)",
        get_top_diagnoses,
        limit=10
    )
    results['top_diagnoses'] = success
    
    success, _ = test_query(
        "Diagnosis Trends by Month",
        get_diagnosis_trends_by_month
    )
    results['diagnosis_trends'] = success
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    print(f"\nTotal Queries Tested: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    if failed > 0:
        print("\nFailed Queries:")
        for name, success in results.items():
            if not success:
                print(f"   ❌ {name}")
    else:
        print("\n🎉 All queries passed!")
    
    print("="*70)
    
    return failed == 0

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

