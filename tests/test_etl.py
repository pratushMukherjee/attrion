"""Tests for the ETL pipeline."""

import os
import tempfile
from decimal import Decimal

import pandas as pd
import pytest

from src.models import Employee
from src.services.etl import clean_data, load_csv, run_pipeline


class TestETL:
    """ETL pipeline tests."""

    def test_load_csv(self):
        """load_csv reads a CSV file into a DataFrame."""
        csv_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "seed_employees.csv",
        )
        df = load_csv(csv_path)
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 200
        assert "employee_id" in df.columns
        assert "attrition" in df.columns

    def test_clean_data_handles_nulls(self):
        """clean_data fills missing values with medians / modes."""
        df = pd.DataFrame(
            {
                "employee_id": [1, 2, 3],
                "age": [30, None, 40],
                "department": ["Engineering", None, "Sales"],
                "tenure_years": [2.0, 3.0, None],
                "salary": [60000, 70000, 80000],
                "satisfaction_score": [3.5, None, 4.0],
                "avg_hours_weekly": [40.0, 45.0, None],
                "promotions": [1, None, 2],
                "remote_ratio": [0.5, 0.6, None],
                "last_evaluation": [3.0, None, 4.0],
                "attrition": [0, None, 1],
            }
        )
        cleaned = clean_data(df)
        assert cleaned["age"].isna().sum() == 0
        assert cleaned["department"].isna().sum() == 0
        assert cleaned["satisfaction_score"].isna().sum() == 0
        assert cleaned["attrition"].isna().sum() == 0

    def test_run_pipeline(self, db_session):
        """run_pipeline loads a CSV into the database."""
        # Create a small temporary CSV
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, newline=""
        )
        try:
            tmp.write(
                "employee_id,age,department,tenure_years,salary,"
                "satisfaction_score,avg_hours_weekly,promotions,"
                "remote_ratio,last_evaluation,attrition\n"
            )
            tmp.write(
                "5001,28,Engineering,2.0,75000,3.8,42.0,1,0.5,3.5,0\n"
            )
            tmp.write(
                "5002,35,Sales,5.5,60000,2.1,55.0,0,0.3,2.0,1\n"
            )
            tmp.close()

            count = run_pipeline(tmp.name, db_session)
            assert count == 2

            emps = db_session.query(Employee).all()
            assert len(emps) == 2
            assert emps[0].employee_id == 5001
        finally:
            os.unlink(tmp.name)
