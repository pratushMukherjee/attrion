"""Pydantic schemas for request/response validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Employee schemas
# ---------------------------------------------------------------------------

class EmployeeCreate(BaseModel):
    """Schema for creating a new employee."""

    employee_id: int
    age: int = Field(ge=18, le=99)
    department: str
    tenure_years: float = Field(ge=0)
    salary: Decimal = Field(ge=0, decimal_places=2)
    satisfaction_score: Optional[float] = Field(None, ge=1.0, le=5.0)
    avg_hours_weekly: Optional[float] = Field(None, ge=0)
    promotions: int = Field(default=0, ge=0)
    remote_ratio: Optional[float] = Field(None, ge=0.0, le=1.0)
    last_evaluation: Optional[float] = Field(None, ge=1.0, le=5.0)
    attrition: Optional[int] = Field(None, ge=0, le=1)


class EmployeeUpdate(BaseModel):
    """Schema for updating an existing employee (all fields optional)."""

    age: Optional[int] = Field(None, ge=18, le=99)
    department: Optional[str] = None
    tenure_years: Optional[float] = Field(None, ge=0)
    salary: Optional[Decimal] = Field(None, ge=0)
    satisfaction_score: Optional[float] = Field(None, ge=1.0, le=5.0)
    avg_hours_weekly: Optional[float] = Field(None, ge=0)
    promotions: Optional[int] = Field(None, ge=0)
    remote_ratio: Optional[float] = Field(None, ge=0.0, le=1.0)
    last_evaluation: Optional[float] = Field(None, ge=1.0, le=5.0)
    attrition: Optional[int] = Field(None, ge=0, le=1)


class EmployeeResponse(BaseModel):
    """Schema returned when reading an employee."""

    id: int
    employee_id: int
    age: int
    department: str
    tenure_years: float
    salary: Decimal
    satisfaction_score: Optional[float] = None
    avg_hours_weekly: Optional[float] = None
    promotions: int
    remote_ratio: Optional[float] = None
    last_evaluation: Optional[float] = None
    attrition: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Prediction schemas
# ---------------------------------------------------------------------------

class PredictionRequest(BaseModel):
    """Optional overrides when requesting a prediction."""

    pass  # employee data is fetched from the DB by employee_id


class PredictionResponse(BaseModel):
    """Schema returned for an attrition prediction."""

    id: int
    employee_id: int
    risk_score: float
    risk_level: str
    features_used: Optional[str] = None
    predicted_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Analytics schemas
# ---------------------------------------------------------------------------

class DepartmentStat(BaseModel):
    """Statistics for a single department."""

    department: str
    employee_count: int
    avg_salary: float
    avg_satisfaction: float
    attrition_rate: float


class OverallStats(BaseModel):
    """Overall workforce statistics."""

    total_employees: int
    avg_salary: float
    avg_satisfaction: float
    attrition_rate: float


class AnalyticsResponse(BaseModel):
    """Combined analytics response."""

    overall_stats: OverallStats
    department_stats: list[DepartmentStat]


class RiskDistribution(BaseModel):
    """Count of employees per risk level."""

    risk_level: str
    count: int
