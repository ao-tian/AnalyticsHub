"""
Filtered analytics endpoints that accept filter parameters.
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from ..database import get_db
from ..database.query_builder import get_no_show_rate_by_day_filtered, get_dashboard_summary_filtered
from .analytics import DashboardSummary

router = APIRouter(prefix="/api/analytics/filtered", tags=["filtered-analytics"])


class FilterRequest(BaseModel):
    """Filter request model."""
    filters: Dict[str, Any] = {}


@router.post("/dashboard", response_model=DashboardSummary)
async def get_dashboard_filtered(
    request: FilterRequest = Body(...),
    db: Session = Depends(get_db)
):
    """
    Get dashboard summary with filters applied.
    """
    try:
        summary = get_dashboard_summary_filtered(db, filters=request.filters if request.filters else None)
        return DashboardSummary(**summary)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching filtered dashboard data: {str(e)}")


@router.post("/no-shows/by-day")
async def get_no_shows_by_day_filtered(
    request: FilterRequest = Body(...),
    db: Session = Depends(get_db)
):
    """
    Get no-show rate by day of week with filters applied.
    """
    try:
        results = get_no_show_rate_by_day_filtered(db, filters=request.filters if request.filters else None)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching filtered no-show data: {str(e)}")

