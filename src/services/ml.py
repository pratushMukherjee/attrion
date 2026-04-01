"""Machine-learning service: train and predict attrition."""

import json
from typing import Any, Optional

import pandas as pd
from sqlalchemy.orm import Session

from src.ml.pipeline import ALL_FEATURES, build_pipeline
from src.models import Employee

# Module-level model reference (loaded once, reused for all predictions)
_model: Optional[Any] = None


def get_model() -> Optional[Any]:
    """Return the currently loaded model (or None if not yet trained)."""
    return _model


def train_model(db_session: Session) -> Any:
    """Train a RandomForest model on all employees in the database.

    The trained pipeline is stored at module level and also returned.
    """
    global _model

    employees = db_session.query(Employee).all()
    if not employees:
        raise ValueError("No employee data available for training.")

    records = []
    for emp in employees:
        records.append(
            {
                "age": emp.age,
                "tenure_years": emp.tenure_years,
                "salary": float(emp.salary),
                "satisfaction_score": emp.satisfaction_score or 3.0,
                "avg_hours_weekly": emp.avg_hours_weekly or 40.0,
                "promotions": emp.promotions or 0,
                "remote_ratio": emp.remote_ratio or 0.5,
                "last_evaluation": emp.last_evaluation or 3.0,
                "department": emp.department,
            }
        )

    df = pd.DataFrame(records)
    y = [emp.attrition if emp.attrition is not None else 0 for emp in employees]

    pipeline = build_pipeline()
    pipeline.fit(df[ALL_FEATURES], y)

    _model = pipeline
    return pipeline


def predict_attrition(
    model: Any, employee_data: dict
) -> dict[str, Any]:
    """Predict attrition risk for a single employee.

    Returns a dict with keys: risk_score, risk_level, features_used.
    """
    df = pd.DataFrame([employee_data])

    # Probability of class 1 (attrition)
    proba = model.predict_proba(df[ALL_FEATURES])[0]
    risk_score = float(proba[1]) if len(proba) > 1 else float(proba[0])

    if risk_score >= 0.7:
        risk_level = "HIGH"
    elif risk_score >= 0.4:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score": round(risk_score, 4),
        "risk_level": risk_level,
        "features_used": json.dumps(ALL_FEATURES),
    }
