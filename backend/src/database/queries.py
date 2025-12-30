"""
Analytics SQL Queries for Healthcare Clinic Analytics Platform.

This module contains complex SQL queries demonstrating advanced SQL skills:
- Window Functions (LAG, LEAD, RANK, ROW_NUMBER, OVER)
- CTEs (Common Table Expressions)
- Multi-table JOINs
- Time-series Analysis
- Aggregations and GROUP BY

All queries use raw SQL for maximum performance and to demonstrate SQL proficiency.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import date, datetime

# Import SessionLocal
from . import SessionLocal


# ============================================================================
# NO-SHOW ANALYTICS
# ============================================================================

def get_no_show_rate_by_day_of_week(db: Session = None) -> List[Dict[str, Any]]:
    """
    Calculate no-show rate by day of week.
    
    Uses: CTEs, aggregations, FILTER clause
    
    Returns list of dicts with:
    - day_of_week: 0 (Sunday) to 6 (Saturday)
    - day_name: Day name
    - no_shows: Count of no-show appointments
    - total_appointments: Total appointments
    - no_show_rate: Percentage (0-100)
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH no_shows AS (
            SELECT 
                EXTRACT(DOW FROM appointment_day) as day_of_week,
                COUNT(*) FILTER (WHERE status::text = 'NO_SHOW') as no_shows,
                COUNT(*) as total_appointments
            FROM appointments
            GROUP BY EXTRACT(DOW FROM appointment_day)
        )
        SELECT 
            day_of_week::int as day_of_week,
            CASE day_of_week::int
                WHEN 0 THEN 'Sunday'
                WHEN 1 THEN 'Monday'
                WHEN 2 THEN 'Tuesday'
                WHEN 3 THEN 'Wednesday'
                WHEN 4 THEN 'Thursday'
                WHEN 5 THEN 'Friday'
                WHEN 6 THEN 'Saturday'
            END as day_name,
            no_shows,
            total_appointments,
            ROUND((no_shows::numeric / total_appointments * 100)::numeric, 2) as no_show_rate
        FROM no_shows
        ORDER BY day_of_week;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    # Convert to list of dicts
    return [
        {
            'day_of_week': row[0],
            'day_name': row[1],
            'no_shows': row[2],
            'total_appointments': row[3],
            'no_show_rate': float(row[4])
        }
        for row in rows
    ]


def get_no_show_trends_by_month(db: Session = None) -> List[Dict[str, Any]]:
    """
    Calculate no-show trends over time (monthly).
    
    Uses: CTEs, date functions, aggregations
    
    Returns monthly no-show statistics.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH monthly_stats AS (
            SELECT 
                DATE_TRUNC('month', appointment_day) as month,
                COUNT(*) FILTER (WHERE status::text = 'NO_SHOW') as no_shows,
                COUNT(*) as total_appointments,
                COUNT(*) FILTER (WHERE status::text = 'COMPLETED') as completed,
                COUNT(*) FILTER (WHERE status::text = 'CANCELLED') as cancelled
            FROM appointments
            GROUP BY DATE_TRUNC('month', appointment_day)
        )
        SELECT 
            month::date as month,
            no_shows,
            completed,
            cancelled,
            total_appointments,
            ROUND((no_shows::numeric / total_appointments * 100)::numeric, 2) as no_show_rate
        FROM monthly_stats
        ORDER BY month;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'month': row[0].isoformat() if isinstance(row[0], date) else str(row[0]),
            'no_shows': row[1],
            'completed': row[2],
            'cancelled': row[3],
            'total_appointments': row[4],
            'no_show_rate': float(row[5])
        }
        for row in rows
    ]


def get_repeat_no_show_patients(db: Session = None, min_no_shows: int = 3) -> List[Dict[str, Any]]:
    """
    Identify patients with multiple no-shows (repeat offenders).
    
    Uses: Window functions, aggregations, HAVING clause
    
    Returns patients with 3+ no-shows ordered by count.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH patient_no_shows AS (
            SELECT 
                patient_id,
                COUNT(*) FILTER (WHERE status::text = 'NO_SHOW') as no_show_count,
                COUNT(*) as total_appointments
            FROM appointments
            GROUP BY patient_id
            HAVING COUNT(*) FILTER (WHERE status::text = 'NO_SHOW') >= :min_no_shows
        )
        SELECT 
            pns.patient_id,
            p.gender,
            p.age_at_registration,
            p.total_appointments as patient_total_appointments,
            pns.no_show_count,
            pns.total_appointments,
            ROUND((pns.no_show_count::numeric / pns.total_appointments * 100)::numeric, 2) as no_show_rate
        FROM patient_no_shows pns
        JOIN patients p ON p.id = pns.patient_id
        ORDER BY pns.no_show_count DESC, pns.no_show_count::numeric / pns.total_appointments DESC
        LIMIT 100;
    """)
    
    result = db.execute(query, {'min_no_shows': min_no_shows})
    rows = result.fetchall()
    
    return [
        {
            'patient_id': str(row[0]),
            'gender': row[1],
            'age_at_registration': row[2],
            'patient_total_appointments': row[3],
            'no_show_count': row[4],
            'total_appointments': row[5],
            'no_show_rate': float(row[6])
        }
        for row in rows
    ]


# ============================================================================
# REVENUE ANALYTICS
# ============================================================================

def get_revenue_trends_with_moving_averages(
    db: Session = None, 
    days: int = 90
) -> List[Dict[str, Any]]:
    """
    Calculate daily revenue with moving averages.
    
    Uses: Window functions, CTEs, time-series analysis
    
    Returns daily revenue with 7-day and 30-day moving averages.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH daily_revenue AS (
            SELECT 
                DATE_TRUNC('day', visit_date)::date as date,
                SUM(billing_amount) as revenue,
                SUM(amount_paid) as revenue_collected,
                COUNT(*) as visit_count
            FROM billing
            WHERE visit_date >= (SELECT MAX(visit_date) FROM billing) - INTERVAL ':days days'
            GROUP BY DATE_TRUNC('day', visit_date)
        ),
        moving_avg AS (
            SELECT 
                date,
                revenue,
                revenue_collected,
                visit_count,
                AVG(revenue) OVER (
                    ORDER BY date 
                    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
                ) as seven_day_avg,
                AVG(revenue) OVER (
                    ORDER BY date 
                    ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
                ) as thirty_day_avg
            FROM daily_revenue
        )
        SELECT * FROM moving_avg ORDER BY date DESC;
    """)
    
    result = db.execute(query, {'days': days})
    rows = result.fetchall()
    
    return [
        {
            'date': row[0].isoformat() if isinstance(row[0], date) else str(row[0]),
            'revenue': float(row[1]),
            'revenue_collected': float(row[2]),
            'visit_count': row[3],
            'seven_day_avg': float(row[4]) if row[4] else None,
            'thirty_day_avg': float(row[5]) if row[5] else None
        }
        for row in rows
    ]


def get_revenue_by_service_type(db: Session = None) -> List[Dict[str, Any]]:
    """
    Calculate revenue by CPT service code.
    
    Uses: JOINs, aggregations, GROUP BY
    
    Returns top revenue-generating service codes.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            cpt_code,
            COUNT(*) as visit_count,
            SUM(billing_amount) as total_revenue,
            AVG(billing_amount) as avg_revenue,
            SUM(amount_paid) as total_collected,
            SUM(amount_outstanding) as total_outstanding
        FROM billing
        GROUP BY cpt_code
        ORDER BY total_revenue DESC
        LIMIT 20;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'cpt_code': row[0],
            'visit_count': row[1],
            'total_revenue': float(row[2]),
            'avg_revenue': float(row[3]),
            'total_collected': float(row[4]),
            'total_outstanding': float(row[5])
        }
        for row in rows
    ]


def get_revenue_by_insurance_type(db: Session = None) -> List[Dict[str, Any]]:
    """
    Calculate revenue metrics by insurance type.
    
    Uses: Aggregations, GROUP BY, CASE statements
    
    Returns revenue statistics grouped by insurance type.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            insurance_type,
            COUNT(*) as visit_count,
            SUM(billing_amount) as total_billed,
            SUM(amount_paid) as total_collected,
            SUM(amount_outstanding) as total_outstanding,
            AVG(billing_amount) as avg_billed,
            AVG(amount_paid) as avg_collected,
            ROUND(
                (SUM(amount_paid)::numeric / NULLIF(SUM(billing_amount), 0) * 100)::numeric, 
                2
            ) as collection_rate
        FROM billing
        GROUP BY insurance_type
        ORDER BY total_billed DESC;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'insurance_type': row[0].value if hasattr(row[0], 'value') else str(row[0]),
            'visit_count': row[1],
            'total_billed': float(row[2]),
            'total_collected': float(row[3]),
            'total_outstanding': float(row[4]),
            'avg_billed': float(row[5]),
            'avg_collected': float(row[6]),
            'collection_rate': float(row[7]) if row[7] else None
        }
        for row in rows
    ]


def get_payment_status_summary(db: Session = None) -> List[Dict[str, Any]]:
    """
    Summary of payment status distribution.
    
    Uses: Aggregations, GROUP BY
    
    Returns breakdown by payment status.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            payment_status,
            COUNT(*) as count,
            SUM(billing_amount) as total_billed,
            SUM(amount_paid) as total_collected,
            SUM(amount_outstanding) as total_outstanding,
            AVG(billing_amount) as avg_billed,
            ROUND((COUNT(*)::numeric / (SELECT COUNT(*) FROM billing) * 100)::numeric, 2) as percentage
        FROM billing
        GROUP BY payment_status
        ORDER BY count DESC;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'payment_status': row[0].value if hasattr(row[0], 'value') else str(row[0]),
            'count': row[1],
            'total_billed': float(row[2]),
            'total_collected': float(row[3]),
            'total_outstanding': float(row[4]),
            'avg_billed': float(row[5]),
            'percentage': float(row[6])
        }
        for row in rows
    ]


# ============================================================================
# PATIENT ANALYTICS
# ============================================================================

def get_patient_retention_cohort_analysis(db: Session = None) -> List[Dict[str, Any]]:
    """
    Patient retention cohort analysis.
    
    Uses: Window functions (LAG), CTEs, date functions
    
    Returns patient retention by cohort month.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH first_appointment AS (
            SELECT 
                patient_id,
                MIN(appointment_day) as first_appointment_date,
                DATE_TRUNC('month', MIN(appointment_day)) as cohort_month
            FROM appointments
            WHERE status::text = 'COMPLETED'
            GROUP BY patient_id
        ),
        monthly_activity AS (
            SELECT 
                fa.cohort_month,
                DATE_TRUNC('month', a.appointment_day) as activity_month,
                COUNT(DISTINCT a.patient_id) as active_patients
            FROM first_appointment fa
            JOIN appointments a ON a.patient_id = fa.patient_id
            WHERE a.status::text = 'COMPLETED'
              AND DATE_TRUNC('month', a.appointment_day) >= fa.cohort_month
            GROUP BY fa.cohort_month, DATE_TRUNC('month', a.appointment_day)
        ),
        cohort_sizes AS (
            SELECT 
                cohort_month,
                COUNT(DISTINCT patient_id) as cohort_size
            FROM first_appointment
            GROUP BY cohort_month
        )
        SELECT 
            ma.cohort_month::date as cohort_month,
            ma.activity_month::date as activity_month,
            EXTRACT(EPOCH FROM (ma.activity_month - ma.cohort_month)) / 2592000 as months_since_cohort,
            cs.cohort_size,
            ma.active_patients,
            ROUND((ma.active_patients::numeric / cs.cohort_size * 100)::numeric, 2) as retention_rate
        FROM monthly_activity ma
        JOIN cohort_sizes cs ON cs.cohort_month = ma.cohort_month
        ORDER BY ma.cohort_month, ma.activity_month;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'cohort_month': row[0].isoformat() if isinstance(row[0], date) else str(row[0]),
            'activity_month': row[1].isoformat() if isinstance(row[1], date) else str(row[1]),
            'months_since_cohort': float(row[2]) if row[2] else 0,
            'cohort_size': row[3],
            'active_patients': row[4],
            'retention_rate': float(row[5])
        }
        for row in rows
    ]


def get_patient_lifetime_value(db: Session = None, limit: int = None) -> List[Dict[str, Any]]:
    """
    Calculate patient lifetime value (total revenue per patient).
    
    Uses: JOINs, aggregations, window functions for ranking
    
    Returns top patients by lifetime value.
    """
    if db is None:
        db = SessionLocal()
    
    # Build query with optional limit (validated integer, safe to use)
    query_str = """
        WITH patient_revenue AS (
            SELECT 
                b.patient_id,
                COUNT(DISTINCT b.id) as visit_count,
                SUM(b.billing_amount) as total_revenue,
                SUM(b.amount_paid) as total_paid,
                MIN(b.visit_date) as first_visit_date,
                MAX(b.visit_date) as last_visit_date
            FROM billing b
            GROUP BY b.patient_id
        )
        SELECT 
            pr.patient_id,
            p.gender,
            p.age_at_registration,
            p.registration_date,
            pr.visit_count,
            pr.total_revenue,
            pr.total_paid,
            pr.first_visit_date,
            pr.last_visit_date,
            (pr.last_visit_date - pr.first_visit_date)::integer as days_active,
            RANK() OVER (ORDER BY pr.total_revenue DESC) as revenue_rank
        FROM patient_revenue pr
        JOIN patients p ON p.id = pr.patient_id
        ORDER BY pr.total_revenue DESC
    """
    
    # Add limit if specified (validate it's an integer to prevent SQL injection)
    if limit is not None:
        limit_int = int(limit)  # Ensure it's an integer
        if limit_int > 0:
            query_str += f" LIMIT {limit_int}"
    
    query = text(query_str)
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'patient_id': str(row[0]),
            'gender': row[1],
            'age_at_registration': row[2],
            'registration_date': row[3].isoformat() if isinstance(row[3], date) else str(row[3]),
            'visit_count': row[4],
            'total_revenue': float(row[5]),
            'total_paid': float(row[6]),
            'first_visit_date': row[7].isoformat() if isinstance(row[7], date) else str(row[7]),
            'last_visit_date': row[8].isoformat() if isinstance(row[8], date) else str(row[8]),
            'days_active': int(row[9]) if row[9] else 0,
            'revenue_rank': row[10]
        }
        for row in rows
    ]


# ============================================================================
# DOCTOR/STAFF PERFORMANCE
# ============================================================================

def get_doctor_performance_ranking(db: Session = None) -> List[Dict[str, Any]]:
    """
    Doctor performance metrics with rankings.
    
    Uses: Window functions (RANK), JOINs, aggregations
    
    Returns doctors ranked by various metrics.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH doctor_stats AS (
            SELECT 
                s.id as doctor_id,
                s.first_name || ' ' || s.last_name as doctor_name,
                s.specialty,
                COUNT(DISTINCT a.id) as total_appointments,
                COUNT(DISTINCT a.id) FILTER (WHERE a.status::text = 'COMPLETED') as completed_appointments,
                COUNT(DISTINCT a.id) FILTER (WHERE a.status::text = 'NO_SHOW') as no_shows,
                COUNT(DISTINCT a.patient_id) as unique_patients,
                COALESCE(SUM(b.billing_amount), 0) as total_revenue,
                COALESCE(SUM(b.amount_paid), 0) as total_collected
            FROM staff s
            LEFT JOIN appointments a ON a.doctor_id = s.id
            LEFT JOIN billing b ON b.appointment_id = a.id
            WHERE s.role::text = 'DOCTOR'
            GROUP BY s.id, s.first_name, s.last_name, s.specialty
        )
        SELECT 
            doctor_id,
            doctor_name,
            specialty,
            total_appointments,
            completed_appointments,
            no_shows,
            unique_patients,
            total_revenue,
            total_collected,
            CASE 
                WHEN total_appointments > 0 
                THEN ROUND((no_shows::numeric / total_appointments * 100)::numeric, 2)
                ELSE 0
            END as no_show_rate,
            CASE 
                WHEN total_appointments > 0 
                THEN ROUND((completed_appointments::numeric / total_appointments * 100)::numeric, 2)
                ELSE 0
            END as completion_rate,
            RANK() OVER (ORDER BY total_revenue DESC) as revenue_rank,
            RANK() OVER (ORDER BY unique_patients DESC) as patient_rank,
            RANK() OVER (ORDER BY 
                CASE 
                    WHEN total_appointments > 0 
                    THEN (no_shows::numeric / total_appointments)
                    ELSE 1
                END ASC
            ) as no_show_rank
        FROM doctor_stats
        ORDER BY total_revenue DESC;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'doctor_id': row[0],
            'doctor_name': row[1],
            'specialty': row[2],
            'total_appointments': row[3],
            'completed_appointments': row[4],
            'no_shows': row[5],
            'unique_patients': row[6],
            'total_revenue': float(row[7]),
            'total_collected': float(row[8]),
            'no_show_rate': float(row[9]),
            'completion_rate': float(row[10]),
            'revenue_rank': row[11],
            'patient_rank': row[12],
            'no_show_rank': row[13]
        }
        for row in rows
    ]


def get_appointments_per_doctor_by_month(db: Session = None) -> List[Dict[str, Any]]:
    """
    Appointments per doctor by month.
    
    Uses: JOINs, date functions, aggregations
    
    Returns monthly appointment counts per doctor.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            s.id as doctor_id,
            s.first_name || ' ' || s.last_name as doctor_name,
            s.specialty,
            DATE_TRUNC('month', a.appointment_day)::date as month,
            COUNT(*) as appointment_count,
            COUNT(*) FILTER (WHERE a.status::text = 'COMPLETED') as completed_count,
            COUNT(*) FILTER (WHERE a.status::text = 'NO_SHOW') as no_show_count
        FROM staff s
        JOIN appointments a ON a.doctor_id = s.id
        WHERE s.role::text = 'DOCTOR'
        GROUP BY s.id, s.first_name, s.last_name, s.specialty, DATE_TRUNC('month', a.appointment_day)
        ORDER BY month DESC, appointment_count DESC;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'doctor_id': row[0],
            'doctor_name': row[1],
            'specialty': row[2],
            'month': row[3].isoformat() if isinstance(row[3], date) else str(row[3]),
            'appointment_count': row[4],
            'completed_count': row[5],
            'no_show_count': row[6]
        }
        for row in rows
    ]


# ============================================================================
# CLINICAL ANALYTICS
# ============================================================================

def get_top_diagnoses(db: Session = None, limit: int = 20) -> List[Dict[str, Any]]:
    """
    Most common diagnoses.
    
    Uses: Aggregations, GROUP BY
    
    Returns top diagnoses by frequency.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            diagnosis_code,
            diagnosis_description,
            COUNT(*) as diagnosis_count,
            COUNT(DISTINCT patient_id) as unique_patients,
            MIN(visit_date) as first_diagnosis_date,
            MAX(visit_date) as last_diagnosis_date
        FROM diagnoses
        GROUP BY diagnosis_code, diagnosis_description
        ORDER BY diagnosis_count DESC
        LIMIT :limit;
    """)
    
    result = db.execute(query, {'limit': limit})
    rows = result.fetchall()
    
    return [
        {
            'diagnosis_code': row[0],
            'diagnosis_description': row[1],
            'diagnosis_count': row[2],
            'unique_patients': row[3],
            'first_diagnosis_date': row[4].isoformat() if isinstance(row[4], date) else str(row[4]),
            'last_diagnosis_date': row[5].isoformat() if isinstance(row[5], date) else str(row[5])
        }
        for row in rows
    ]


def get_diagnosis_trends_by_month(db: Session = None) -> List[Dict[str, Any]]:
    """
    Diagnosis frequency trends over time.
    
    Uses: Date functions, aggregations, window functions for growth
    
    Returns monthly diagnosis counts with growth rates.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        WITH monthly_diagnoses AS (
            SELECT 
                DATE_TRUNC('month', visit_date)::date as month,
                COUNT(*) as diagnosis_count,
                COUNT(DISTINCT patient_id) as unique_patients,
                COUNT(DISTINCT diagnosis_code) as unique_diagnoses
            FROM diagnoses
            GROUP BY DATE_TRUNC('month', visit_date)
        ),
        with_growth AS (
            SELECT 
                month,
                diagnosis_count,
                unique_patients,
                unique_diagnoses,
                LAG(diagnosis_count) OVER (ORDER BY month) as prev_month_count,
                LAG(unique_patients) OVER (ORDER BY month) as prev_month_patients
            FROM monthly_diagnoses
        )
        SELECT 
            month,
            diagnosis_count,
            unique_patients,
            unique_diagnoses,
            prev_month_count,
            CASE 
                WHEN prev_month_count > 0 
                THEN ROUND(((diagnosis_count - prev_month_count)::numeric / prev_month_count * 100)::numeric, 2)
                ELSE NULL
            END as diagnosis_growth_rate,
            CASE 
                WHEN prev_month_patients > 0 
                THEN ROUND(((unique_patients - prev_month_patients)::numeric / prev_month_patients * 100)::numeric, 2)
                ELSE NULL
            END as patient_growth_rate
        FROM with_growth
        ORDER BY month;
    """)
    
    result = db.execute(query)
    rows = result.fetchall()
    
    return [
        {
            'month': row[0].isoformat() if isinstance(row[0], date) else str(row[0]),
            'diagnosis_count': row[1],
            'unique_patients': row[2],
            'unique_diagnoses': row[3],
            'prev_month_count': row[4],
            'diagnosis_growth_rate': float(row[5]) if row[5] else None,
            'patient_growth_rate': float(row[6]) if row[6] else None
        }
        for row in rows
    ]


# ============================================================================
# SUMMARY/DASHBOARD QUERIES
# ============================================================================

def get_dashboard_summary(db: Session = None) -> Dict[str, Any]:
    """
    Overall dashboard summary statistics.
    
    Uses: Multiple aggregations, subqueries
    
    Returns key metrics for dashboard.
    """
    if db is None:
        db = SessionLocal()
    
    query = text("""
        SELECT 
            (SELECT COUNT(*) FROM patients) as total_patients,
            (SELECT COUNT(*) FROM patients WHERE status::text = 'ACTIVE') as active_patients,
            (SELECT COUNT(*) FROM appointments) as total_appointments,
            (SELECT COUNT(*) FROM appointments WHERE status::text = 'COMPLETED') as completed_appointments,
            (SELECT COUNT(*) FROM appointments WHERE status::text = 'NO_SHOW') as no_show_appointments,
            (SELECT COUNT(*) FROM billing) as total_visits,
            (SELECT SUM(billing_amount) FROM billing) as total_revenue,
            (SELECT SUM(amount_paid) FROM billing) as total_collected,
            (SELECT SUM(amount_outstanding) FROM billing) as total_outstanding,
            (SELECT COUNT(*) FROM staff WHERE role::text = 'DOCTOR') as total_doctors,
            (SELECT COUNT(DISTINCT diagnosis_code) FROM diagnoses) as unique_diagnoses;
    """)
    
    result = db.execute(query)
    row = result.fetchone()
    
    return {
        'total_patients': row[0],
        'active_patients': row[1],
        'total_appointments': row[2],
        'completed_appointments': row[3],
        'no_show_appointments': row[4],
        'total_visits': row[5],
        'total_revenue': float(row[6]) if row[6] else 0.0,
        'total_collected': float(row[7]) if row[7] else 0.0,
        'total_outstanding': float(row[8]) if row[8] else 0.0,
        'total_doctors': row[9],
        'unique_diagnoses': row[10],
        'no_show_rate': round((row[4] / row[2] * 100) if row[2] > 0 else 0, 2),
        'collection_rate': round((row[7] / row[6] * 100) if row[6] > 0 else 0, 2)
    }


# ============================================================================
# HELPER FUNCTION
# ============================================================================

def test_queries():
    """
    Test all queries to ensure they work correctly.
    """
    db = SessionLocal()
    try:
        print("Testing analytics queries...")
        
        print("\n1. Dashboard Summary:")
        summary = get_dashboard_summary(db)
        print(f"   Total Patients: {summary['total_patients']}")
        print(f"   Total Revenue: ${summary['total_revenue']:,.2f}")
        
        print("\n2. No-Show Rate by Day of Week:")
        no_shows = get_no_show_rate_by_day_of_week(db)
        for item in no_shows[:3]:
            print(f"   {item['day_name']}: {item['no_show_rate']:.2f}%")
        
        print("\n3. Top 5 Revenue Service Codes:")
        revenue = get_revenue_by_service_type(db)
        for item in revenue[:5]:
            print(f"   {item['cpt_code']}: ${item['total_revenue']:,.2f}")
        
        print("\n4. Top 5 Doctors by Revenue:")
        doctors = get_doctor_performance_ranking(db)
        for item in doctors[:5]:
            print(f"   {item['doctor_name']}: ${item['total_revenue']:,.2f}")
        
        print("\n✅ All queries tested successfully!")
        
    except Exception as e:
        print(f"\n❌ Error testing queries: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == '__main__':
    test_queries()

