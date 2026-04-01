"""SQLAlchemy ORM models for the Attrion database."""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Numeric,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from src.database import Base


class Employee(Base):
    """Employee record with HR attributes used for attrition prediction."""

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=False)
    department = Column(String, nullable=False)
    tenure_years = Column(Float, nullable=False)
    salary = Column(Numeric(10, 2), nullable=False)
    satisfaction_score = Column(Float)
    avg_hours_weekly = Column(Float)
    promotions = Column(Integer, default=0)
    remote_ratio = Column(Float)
    last_evaluation = Column(Float)
    attrition = Column(Integer)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    predictions = relationship(
        "Prediction", back_populates="employee", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Employee id={self.id} employee_id={self.employee_id}>"


class Prediction(Base):
    """Stored attrition prediction result for an employee."""

    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id"), index=True, nullable=False
    )
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    features_used = Column(String)  # JSON string of feature names
    predicted_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    employee = relationship("Employee", back_populates="predictions")

    def __repr__(self) -> str:
        return (
            f"<Prediction id={self.id} employee_id={self.employee_id} "
            f"risk_level={self.risk_level}>"
        )
