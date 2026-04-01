"""Analytics computations for HR data."""

from sqlalchemy.orm import Session
from sqlalchemy import func

from src.models import Employee, Prediction


def compute_overall_stats(db_session: Session) -> dict:
    """Compute overall workforce statistics."""
    total = db_session.query(func.count(Employee.id)).scalar() or 0
    if total == 0:
        return {
            "total_employees": 0,
            "avg_salary": 0.0,
            "avg_satisfaction": 0.0,
            "attrition_rate": 0.0,
        }

    avg_salary = float(
        db_session.query(func.avg(Employee.salary)).scalar() or 0
    )
    avg_satisfaction = float(
        db_session.query(func.avg(Employee.satisfaction_score)).scalar() or 0
    )
    attrition_count = (
        db_session.query(func.count(Employee.id))
        .filter(Employee.attrition == 1)
        .scalar()
        or 0
    )

    return {
        "total_employees": total,
        "avg_salary": round(avg_salary, 2),
        "avg_satisfaction": round(avg_satisfaction, 2),
        "attrition_rate": round(attrition_count / total, 4),
    }


def compute_department_stats(db_session: Session) -> list[dict]:
    """Compute statistics grouped by department."""
    departments = (
        db_session.query(Employee.department).distinct().all()
    )

    results = []
    for (dept,) in departments:
        dept_query = db_session.query(Employee).filter(
            Employee.department == dept
        )
        count = dept_query.count()
        if count == 0:
            continue

        avg_salary = float(
            db_session.query(func.avg(Employee.salary))
            .filter(Employee.department == dept)
            .scalar()
            or 0
        )
        avg_satisfaction = float(
            db_session.query(func.avg(Employee.satisfaction_score))
            .filter(Employee.department == dept)
            .scalar()
            or 0
        )
        attrition_count = (
            db_session.query(func.count(Employee.id))
            .filter(Employee.department == dept, Employee.attrition == 1)
            .scalar()
            or 0
        )

        results.append(
            {
                "department": dept,
                "employee_count": count,
                "avg_salary": round(avg_salary, 2),
                "avg_satisfaction": round(avg_satisfaction, 2),
                "attrition_rate": round(attrition_count / count, 4),
            }
        )

    return results


def compute_risk_distribution(db_session: Session) -> list[dict]:
    """Count predictions per risk level (LOW / MEDIUM / HIGH)."""
    rows = (
        db_session.query(
            Prediction.risk_level, func.count(Prediction.id)
        )
        .group_by(Prediction.risk_level)
        .all()
    )

    distribution = []
    for level, count in rows:
        distribution.append({"risk_level": level, "count": count})

    # Ensure all three levels are present
    existing_levels = {d["risk_level"] for d in distribution}
    for level in ("LOW", "MEDIUM", "HIGH"):
        if level not in existing_levels:
            distribution.append({"risk_level": level, "count": 0})

    return sorted(distribution, key=lambda d: d["risk_level"])
