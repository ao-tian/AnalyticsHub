"""
Query builder utilities for dynamically building SQL queries with filters.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session


def build_where_clause(filters: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    """
    Build a WHERE clause from filter dictionary.
    
    Args:
        filters: Dictionary of filter conditions
        
    Returns:
        Tuple of (where_clause_string, parameter_dict)
    """
    conditions = []
    params = {}
    param_counter = 1

    # Date filters
    if filters.get('appointmentDateFrom'):
        conditions.append(f"a.appointment_day >= :param{param_counter}")
        params[f'param{param_counter}'] = filters['appointmentDateFrom']
        param_counter += 1

    if filters.get('appointmentDateTo'):
        conditions.append(f"a.appointment_day <= :param{param_counter}")
        params[f'param{param_counter}'] = filters['appointmentDateTo']
        param_counter += 1

    if filters.get('registrationDateFrom'):
        conditions.append(f"p.registration_date >= :param{param_counter}")
        params[f'param{param_counter}'] = filters['registrationDateFrom']
        param_counter += 1

    if filters.get('registrationDateTo'):
        conditions.append(f"p.registration_date <= :param{param_counter}")
        params[f'param{param_counter}'] = filters['registrationDateTo']
        param_counter += 1

    # Patient filters
    if filters.get('patientGender'):
        conditions.append(f"p.gender = :param{param_counter}")
        params[f'param{param_counter}'] = filters['patientGender']
        param_counter += 1

    if filters.get('patientAgeMin'):
        conditions.append(f"p.age_at_registration >= :param{param_counter}")
        params[f'param{param_counter}'] = int(filters['patientAgeMin'])
        param_counter += 1

    if filters.get('patientAgeMax'):
        conditions.append(f"p.age_at_registration <= :param{param_counter}")
        params[f'param{param_counter}'] = int(filters['patientAgeMax'])
        param_counter += 1

    if filters.get('patientStatus'):
        conditions.append(f"p.status::text = :param{param_counter}")
        params[f'param{param_counter}'] = filters['patientStatus'].upper()
        param_counter += 1

    if filters.get('patientNeighborhood'):
        conditions.append(f"a.neighbourhood = :param{param_counter}")
        params[f'param{param_counter}'] = filters['patientNeighborhood']
        param_counter += 1

    # Appointment filters
    if filters.get('appointmentStatus'):
        conditions.append(f"a.status::text = :param{param_counter}")
        params[f'param{param_counter}'] = filters['appointmentStatus'].upper()
        param_counter += 1

    if filters.get('noShow'):
        conditions.append(f"a.no_show = :param{param_counter}")
        params[f'param{param_counter}'] = filters['noShow']
        param_counter += 1

    if filters.get('hasSMS') != '' and filters.get('hasSMS') is not None:
        conditions.append(f"a.sms_received = :param{param_counter}")
        params[f'param{param_counter}'] = filters['hasSMS'] == 'true'
        param_counter += 1

    # Doctor filters
    if filters.get('doctorId'):
        conditions.append(f"a.doctor_id = :param{param_counter}")
        params[f'param{param_counter}'] = int(filters['doctorId'])
        param_counter += 1

    # Billing filters
    if filters.get('insuranceType'):
        conditions.append(f"b.insurance_type::text = :param{param_counter}")
        params[f'param{param_counter}'] = filters['insuranceType']
        param_counter += 1

    if filters.get('paymentStatus'):
        conditions.append(f"b.payment_status::text = :param{param_counter}")
        params[f'param{param_counter}'] = filters['paymentStatus'].upper()
        param_counter += 1

    if filters.get('minRevenue'):
        conditions.append(f"b.billing_amount >= :param{param_counter}")
        params[f'param{param_counter}'] = float(filters['minRevenue'])
        param_counter += 1

    if filters.get('maxRevenue'):
        conditions.append(f"b.billing_amount <= :param{param_counter}")
        params[f'param{param_counter}'] = float(filters['maxRevenue'])
        param_counter += 1

    where_clause = ''
    if conditions:
        where_clause = 'WHERE ' + ' AND '.join(conditions)

    return where_clause, params


def get_dashboard_summary_filtered(db: Session, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Get dashboard summary with filters applied.
    Filters are applied to the underlying data before aggregation.
    """
    if not filters or not any(filters.values()):
        # No filters, use regular query
        from .queries import get_dashboard_summary
        return get_dashboard_summary(db)
    
    where_clause, params = build_where_clause(filters)
    
    # Build filtered dashboard query
    # We need to filter the base tables and then aggregate
    query_str = f"""
        WITH filtered_appointments AS (
            SELECT DISTINCT a.* 
            FROM appointments a
            LEFT JOIN patients p ON p.id = a.patient_id
            LEFT JOIN billing b ON b.appointment_id = a.id
            {where_clause}
        ),
        filtered_patients AS (
            SELECT DISTINCT p.*
            FROM patients p
            INNER JOIN filtered_appointments fa ON fa.patient_id = p.id
        ),
        filtered_billing AS (
            SELECT DISTINCT b.*
            FROM billing b
            INNER JOIN filtered_appointments fa ON fa.id = b.appointment_id
        )
        SELECT 
            (SELECT COUNT(*) FROM filtered_patients) as total_patients,
            (SELECT COUNT(*) FROM filtered_patients WHERE status::text = 'ACTIVE') as active_patients,
            (SELECT COUNT(*) FROM filtered_appointments) as total_appointments,
            (SELECT COUNT(*) FROM filtered_appointments WHERE status::text = 'COMPLETED') as completed_appointments,
            (SELECT COUNT(*) FROM filtered_appointments WHERE status::text = 'NO_SHOW') as no_show_appointments,
            (SELECT COUNT(*) FROM filtered_billing) as total_visits,
            (SELECT COALESCE(SUM(billing_amount), 0) FROM filtered_billing) as total_revenue,
            (SELECT COALESCE(SUM(amount_paid), 0) FROM filtered_billing) as total_collected,
            (SELECT COALESCE(SUM(amount_outstanding), 0) FROM filtered_billing) as total_outstanding,
            (SELECT COUNT(DISTINCT doctor_id) FROM filtered_appointments) as total_doctors,
            (SELECT COUNT(DISTINCT d.diagnosis_code) FROM diagnoses d 
             INNER JOIN filtered_appointments fa ON fa.id = d.appointment_id) as unique_diagnoses;
    """
    
    query = text(query_str)
    result = db.execute(query, params if params else {})
    row = result.fetchone()
    
    total_appointments = row[2] or 0
    no_show_appointments = row[4] or 0
    total_revenue = float(row[6]) if row[6] else 0.0
    total_collected = float(row[7]) if row[7] else 0.0
    
    return {
        'total_patients': row[0] or 0,
        'active_patients': row[1] or 0,
        'total_appointments': total_appointments,
        'completed_appointments': row[3] or 0,
        'no_show_appointments': no_show_appointments,
        'total_visits': row[5] or 0,
        'total_revenue': total_revenue,
        'total_collected': total_collected,
        'total_outstanding': float(row[8]) if row[8] else 0.0,
        'total_doctors': row[9] or 0,
        'unique_diagnoses': row[10] or 0,
        'no_show_rate': round((no_show_appointments / total_appointments * 100) if total_appointments > 0 else 0, 2),
        'collection_rate': round((total_collected / total_revenue * 100) if total_revenue > 0 else 0, 2)
    }


def get_no_show_rate_by_day_filtered(db: Session, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Calculate no-show rate by day of week with filters.
    
    This is a filtered version that applies user-selected filters.
    """
    where_clause = ''
    params = {}
    
    if filters and any(filters.values()):
        # Build WHERE clause for appointments table
        where_clause, params = build_where_clause(filters)
    
    # Use parameterized query to prevent SQL injection
    query_str = """
        WITH filtered_appointments AS (
            SELECT 
                EXTRACT(DOW FROM a.appointment_day) as day_of_week,
                COUNT(*) FILTER (WHERE a.status::text = 'NO_SHOW') as no_shows,
                COUNT(*) as total_appointments
            FROM appointments a
            LEFT JOIN patients p ON p.id = a.patient_id
            LEFT JOIN billing b ON b.appointment_id = a.id
    """
    
    if where_clause:
        query_str += " " + where_clause
    
    query_str += """
            GROUP BY EXTRACT(DOW FROM a.appointment_day)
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
        FROM filtered_appointments
        ORDER BY day_of_week;
    """
    
    query = text(query_str)
    result = db.execute(query, params if params else {})
    rows = result.fetchall()
    
    return [
        {
            'day_of_week': int(row[0]),
            'day_name': row[1],
            'no_shows': row[2],
            'total_appointments': row[3],
            'no_show_rate': float(row[4])
        }
        for row in rows
    ]
