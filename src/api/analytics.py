"""Analytics endpoints providing aggregate HR metrics."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from src.schemas import AnalyticsResponse, DepartmentStat, OverallStats, RiskDistribution
from src.services.analytics import (
    compute_department_stats,
    compute_overall_stats,
    compute_risk_distribution,
)

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/summary", response_model=OverallStats)
def get_summary(db: Session = Depends(get_db)):
    """Return overall workforce statistics."""
    return compute_overall_stats(db)


@router.get("/department", response_model=list[DepartmentStat])
def get_department_stats(db: Session = Depends(get_db)):
    """Return statistics grouped by department."""
    return compute_department_stats(db)


@router.get("/risk-distribution", response_model=list[RiskDistribution])
def get_risk_distribution(db: Session = Depends(get_db)):
    """Return count of predictions per risk level."""
    return compute_risk_distribution(db)
