"""Prediction endpoints for attrition risk scoring."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Employee, Prediction
from src.schemas import PredictionResponse
from src.services.ml import get_model, predict_attrition

router = APIRouter(prefix="/api/predictions", tags=["predictions"])


def _employee_to_features(emp: Employee) -> dict:
    """Convert an Employee ORM object to a feature dict for the ML model."""
    return {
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


@router.post(
    "/{employee_id}",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
def predict_single(employee_id: int, db: Session = Depends(get_db)):
    """Predict attrition risk for a single employee."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} not found",
        )

    model = get_model()
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model is not trained yet",
        )

    features = _employee_to_features(employee)
    result = predict_attrition(model, features)

    prediction = Prediction(
        employee_id=employee.id,
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        features_used=result["features_used"],
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction


@router.get("/", response_model=list[PredictionResponse])
def list_predictions(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """List all stored predictions with pagination."""
    predictions = db.query(Prediction).offset(skip).limit(limit).all()
    return predictions


@router.post("/batch", response_model=list[PredictionResponse])
def predict_batch(db: Session = Depends(get_db)):
    """Predict attrition risk for all employees."""
    model = get_model()
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model is not trained yet",
        )

    employees = db.query(Employee).all()
    results = []
    for emp in employees:
        features = _employee_to_features(emp)
        result = predict_attrition(model, features)

        prediction = Prediction(
            employee_id=emp.id,
            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            features_used=result["features_used"],
        )
        db.add(prediction)
        results.append(prediction)

    db.commit()
    for pred in results:
        db.refresh(pred)

    return results
