"""
Analytics API endpoints.

Provides RESTful API endpoints for healthcare analytics queries.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import date

from ..database import get_db
from ..database.queries import (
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

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


# ============================================================================
# Response Models
# ============================================================================

class DashboardSummary(BaseModel):
    """Dashboard summary response model."""
    total_patients: int
    active_patients: int
    total_appointments: int
    completed_appointments: int
    no_show_appointments: int
    total_visits: int
    total_revenue: float
    total_collected: float
    total_outstanding: float
    total_doctors: int
    unique_diagnoses: int
    no_show_rate: float
    collection_rate: float


class NoShowByDay(BaseModel):
    """No-show rate by day of week response."""
    day_of_week: int
    day_name: str
    no_shows: int
    total_appointments: int
    no_show_rate: float


class NoShowTrend(BaseModel):
    """No-show trend by month response."""
    month: str
    no_shows: int
    completed: int
    cancelled: int
    total_appointments: int
    no_show_rate: float


class RepeatNoShowPatient(BaseModel):
    """Repeat no-show patient response."""
    patient_id: str
    gender: str
    age_at_registration: int
    patient_total_appointments: int
    no_show_count: int
    total_appointments: int
    no_show_rate: float


class RevenueTrend(BaseModel):
    """Revenue trend with moving averages response."""
    date: str
    revenue: float
    revenue_collected: float
    visit_count: int
    seven_day_avg: Optional[float]
    thirty_day_avg: Optional[float]


class RevenueByService(BaseModel):
    """Revenue by service type response."""
    cpt_code: str
    visit_count: int
    total_revenue: float
    avg_revenue: float
    total_collected: float
    total_outstanding: float


class RevenueByInsurance(BaseModel):
    """Revenue by insurance type response."""
    insurance_type: str
    visit_count: int
    total_billed: float
    total_collected: float
    total_outstanding: float
    avg_billed: float
    avg_collected: float
    collection_rate: Optional[float]


class PaymentStatusSummary(BaseModel):
    """Payment status summary response."""
    payment_status: str
    count: int
    total_billed: float
    total_collected: float
    total_outstanding: float
    avg_billed: float
    percentage: float


class PatientCohort(BaseModel):
    """Patient cohort analysis response."""
    cohort_month: str
    activity_month: str
    months_since_cohort: float
    cohort_size: int
    active_patients: int
    retention_rate: float


class PatientLifetimeValue(BaseModel):
    """Patient lifetime value response."""
    patient_id: str
    gender: str
    age_at_registration: int
    registration_date: str
    visit_count: int
    total_revenue: float
    total_paid: float
    first_visit_date: str
    last_visit_date: str
    days_active: int
    revenue_rank: int


class DoctorPerformance(BaseModel):
    """Doctor performance ranking response."""
    doctor_id: int
    doctor_name: str
    specialty: Optional[str]
    total_appointments: int
    completed_appointments: int
    no_shows: int
    unique_patients: int
    total_revenue: float
    total_collected: float
    no_show_rate: float
    completion_rate: float
    revenue_rank: int
    patient_rank: int
    no_show_rank: int


class DoctorMonthlyStats(BaseModel):
    """Doctor monthly statistics response."""
    doctor_id: int
    doctor_name: str
    specialty: Optional[str]
    month: str
    appointment_count: int
    completed_count: int
    no_show_count: int


class TopDiagnosis(BaseModel):
    """Top diagnosis response."""
    diagnosis_code: str
    diagnosis_description: Optional[str]
    diagnosis_count: int
    unique_patients: int
    first_diagnosis_date: str
    last_diagnosis_date: str


class DiagnosisTrend(BaseModel):
    """Diagnosis trend by month response."""
    month: str
    diagnosis_count: int
    unique_patients: int
    unique_diagnoses: int
    prev_month_count: Optional[int]
    diagnosis_growth_rate: Optional[float]
    patient_growth_rate: Optional[float]


# ============================================================================
# Dashboard Endpoints
# ============================================================================

@router.get("/dashboard", response_model=DashboardSummary)
async def get_dashboard(
    db: Session = Depends(get_db)
):
    """
    Get overall dashboard summary statistics.
    
    Returns key metrics for the analytics dashboard.
    """
    try:
        summary = get_dashboard_summary(db)
        return DashboardSummary(**summary)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard summary: {str(e)}")


# ============================================================================
# No-Show Analytics Endpoints
# ============================================================================

@router.get("/no-shows/by-day", response_model=List[NoShowByDay])
async def get_no_shows_by_day(
    db: Session = Depends(get_db)
):
    """
    Get no-show rate by day of week.
    
    Returns no-show statistics grouped by day of week (Monday-Sunday).
    """
    try:
        results = get_no_show_rate_by_day_of_week(db)
        return [NoShowByDay(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching no-show data: {str(e)}")


@router.get("/no-shows/trends", response_model=List[NoShowTrend])
async def get_no_show_trends(
    db: Session = Depends(get_db)
):
    """
    Get no-show trends by month.
    
    Returns monthly no-show statistics and trends.
    """
    try:
        results = get_no_show_trends_by_month(db)
        return [NoShowTrend(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching no-show trends: {str(e)}")


@router.get("/no-shows/repeat-patients", response_model=List[RepeatNoShowPatient])
async def get_repeat_no_show_patients(
    min_no_shows: int = Query(3, ge=1, description="Minimum number of no-shows to include"),
    db: Session = Depends(get_db)
):
    """
    Get patients with multiple no-shows (repeat offenders).
    
    Returns patients who have missed at least the specified number of appointments.
    """
    try:
        results = get_repeat_no_show_patients(db, min_no_shows=min_no_shows)
        return [RepeatNoShowPatient(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching repeat no-show patients: {str(e)}")


# ============================================================================
# Revenue Analytics Endpoints
# ============================================================================

@router.get("/revenue/trends", response_model=List[RevenueTrend])
async def get_revenue_trends(
    days: int = Query(90, ge=1, le=365, description="Number of days to include"),
    db: Session = Depends(get_db)
):
    """
    Get revenue trends with moving averages.
    
    Returns daily revenue with 7-day and 30-day moving averages.
    """
    try:
        results = get_revenue_trends_with_moving_averages(db, days=days)
        return [RevenueTrend(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching revenue trends: {str(e)}")


@router.get("/revenue/by-service", response_model=List[RevenueByService])
async def get_revenue_by_service(
    db: Session = Depends(get_db)
):
    """
    Get revenue by service type (CPT code).
    
    Returns revenue statistics grouped by CPT procedure codes.
    """
    try:
        results = get_revenue_by_service_type(db)
        return [RevenueByService(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching revenue by service: {str(e)}")


@router.get("/revenue/by-insurance", response_model=List[RevenueByInsurance])
async def get_revenue_by_insurance(
    db: Session = Depends(get_db)
):
    """
    Get revenue by insurance type.
    
    Returns revenue statistics grouped by insurance type.
    """
    try:
        results = get_revenue_by_insurance_type(db)
        return [RevenueByInsurance(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching revenue by insurance: {str(e)}")


@router.get("/revenue/payment-status", response_model=List[PaymentStatusSummary])
async def get_payment_status(
    db: Session = Depends(get_db)
):
    """
    Get payment status summary.
    
    Returns breakdown of payment status distribution.
    """
    try:
        results = get_payment_status_summary(db)
        return [PaymentStatusSummary(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching payment status: {str(e)}")


# ============================================================================
# Patient Analytics Endpoints
# ============================================================================

@router.get("/patients/cohort-analysis", response_model=List[PatientCohort])
async def get_patient_cohorts(
    db: Session = Depends(get_db)
):
    """
    Get patient retention cohort analysis.
    
    Returns patient retention metrics by cohort month.
    """
    try:
        results = get_patient_retention_cohort_analysis(db)
        return [PatientCohort(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching patient cohorts: {str(e)}")


@router.get("/patients/lifetime-value", response_model=List[PatientLifetimeValue])
async def get_patient_lifetime_value_endpoint(
    limit: int = Query(100, ge=1, le=10000, description="Maximum number of patients to return"),
    db: Session = Depends(get_db)
):
    """
    Get patient lifetime value.
    
    Returns patients ranked by total revenue (lifetime value).
    """
    try:
        results = get_patient_lifetime_value(db, limit=limit)
        return [PatientLifetimeValue(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching patient lifetime value: {str(e)}")


# ============================================================================
# Doctor/Staff Performance Endpoints
# ============================================================================

@router.get("/doctors/performance", response_model=List[DoctorPerformance])
async def get_doctor_performance(
    db: Session = Depends(get_db)
):
    """
    Get doctor performance rankings.
    
    Returns doctors ranked by multiple performance metrics.
    """
    try:
        results = get_doctor_performance_ranking(db)
        return [DoctorPerformance(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching doctor performance: {str(e)}")


@router.get("/doctors/monthly-stats", response_model=List[DoctorMonthlyStats])
async def get_doctor_monthly_stats(
    db: Session = Depends(get_db)
):
    """
    Get appointments per doctor by month.
    
    Returns monthly appointment statistics for each doctor.
    """
    try:
        results = get_appointments_per_doctor_by_month(db)
        return [DoctorMonthlyStats(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching doctor monthly stats: {str(e)}")


# ============================================================================
# Clinical Analytics Endpoints
# ============================================================================

@router.get("/diagnoses/top", response_model=List[TopDiagnosis])
async def get_top_diagnoses_endpoint(
    limit: int = Query(20, ge=1, le=100, description="Maximum number of diagnoses to return"),
    db: Session = Depends(get_db)
):
    """
    Get top diagnoses by frequency.
    
    Returns most common diagnoses with counts and patient information.
    """
    try:
        results = get_top_diagnoses(db, limit=limit)
        return [TopDiagnosis(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top diagnoses: {str(e)}")


@router.get("/diagnoses/trends", response_model=List[DiagnosisTrend])
async def get_diagnosis_trends(
    db: Session = Depends(get_db)
):
    """
    Get diagnosis trends by month.
    
    Returns monthly diagnosis statistics with growth rates.
    """
    try:
        results = get_diagnosis_trends_by_month(db)
        return [DiagnosisTrend(**item) for item in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching diagnosis trends: {str(e)}")

