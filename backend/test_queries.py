#!/usr/bin/env python3
"""
Test script for analytics queries.

Usage:
    python test_queries.py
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
    get_dashboard_summary,
    get_no_show_rate_by_day_of_week,
    get_revenue_by_service_type,
    get_doctor_performance_ranking,
)
from database import SessionLocal

def main():
    """Test analytics queries."""
    db = SessionLocal()
    try:
        print("="*70)
        print("Testing Analytics Queries")
        print("="*70)
        
        print("\n1. Dashboard Summary:")
        summary = get_dashboard_summary(db)
        print(f"   Total Patients: {summary['total_patients']:,}")
        print(f"   Active Patients: {summary['active_patients']:,}")
        print(f"   Total Appointments: {summary['total_appointments']:,}")
        print(f"   Total Revenue: ${summary['total_revenue']:,.2f}")
        print(f"   Total Collected: ${summary['total_collected']:,.2f}")
        print(f"   No-Show Rate: {summary['no_show_rate']:.2f}%")
        print(f"   Collection Rate: {summary['collection_rate']:.2f}%")
        
        print("\n2. No-Show Rate by Day of Week:")
        no_shows = get_no_show_rate_by_day_of_week(db)
        for item in no_shows:
            print(f"   {item['day_name']:10} - {item['no_show_rate']:6.2f}% ({item['no_shows']}/{item['total_appointments']})")
        
        print("\n3. Top 5 Revenue Service Codes:")
        revenue = get_revenue_by_service_type(db)
        for item in revenue[:5]:
            print(f"   {item['cpt_code']:10} - ${item['total_revenue']:12,.2f} ({item['visit_count']} visits)")
        
        print("\n4. Top 5 Doctors by Revenue:")
        doctors = get_doctor_performance_ranking(db)
        for item in doctors[:5]:
            print(f"   {item['doctor_name']:30} - ${item['total_revenue']:12,.2f} ({item['total_appointments']} appointments)")
            print(f"      No-Show Rate: {item['no_show_rate']:.2f}% | Patients: {item['unique_patients']}")
        
        print("\n" + "="*70)
        print("✅ All queries tested successfully!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error testing queries: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == '__main__':
    main()

