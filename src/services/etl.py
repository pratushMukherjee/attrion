"""ETL pipeline: CSV -> clean -> transform -> database."""

from decimal import Decimal

import pandas as pd
from sqlalchemy.orm import Session

from src.models import Employee


def load_csv(filepath: str) -> pd.DataFrame:
    """Load a CSV file into a pandas DataFrame."""
    df = pd.read_csv(filepath)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the raw DataFrame.

    - Drop fully-duplicate rows.
    - Fill missing numeric columns with their median.
    - Fill missing categorical columns with the mode.
    - Clip values to valid ranges.
    """
    df = df.drop_duplicates()

    numeric_cols = [
        "age",
        "tenure_years",
        "salary",
        "satisfaction_score",
        "avg_hours_weekly",
        "promotions",
        "remote_ratio",
        "last_evaluation",
    ]
    for col in numeric_cols:
        if col in df.columns and df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    if "department" in df.columns and df["department"].isna().any():
        df["department"] = df["department"].fillna(df["department"].mode()[0])

    if "attrition" in df.columns:
        df["attrition"] = df["attrition"].fillna(0).astype(int)

    # Clip ranges
    if "age" in df.columns:
        df["age"] = df["age"].clip(18, 99).astype(int)
    if "satisfaction_score" in df.columns:
        df["satisfaction_score"] = df["satisfaction_score"].clip(1.0, 5.0)
    if "last_evaluation" in df.columns:
        df["last_evaluation"] = df["last_evaluation"].clip(1.0, 5.0)
    if "remote_ratio" in df.columns:
        df["remote_ratio"] = df["remote_ratio"].clip(0.0, 1.0)
    if "attrition" in df.columns:
        df["attrition"] = df["attrition"].clip(0, 1)

    return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """Transform the cleaned DataFrame so it is ready for DB insertion.

    - Ensure correct dtypes.
    - Round salary to 2 decimal places.
    """
    df = df.copy()

    if "employee_id" in df.columns:
        df["employee_id"] = df["employee_id"].astype(int)
    if "age" in df.columns:
        df["age"] = df["age"].astype(int)
    if "promotions" in df.columns:
        df["promotions"] = df["promotions"].astype(int)
    if "salary" in df.columns:
        df["salary"] = df["salary"].round(2)

    return df


def run_pipeline(filepath: str, db_session: Session) -> int:
    """Execute the full ETL pipeline: load -> clean -> transform -> insert.

    Returns the number of rows inserted.
    """
    df = load_csv(filepath)
    df = clean_data(df)
    df = transform_data(df)

    count = 0
    for _, row in df.iterrows():
        employee = Employee(
            employee_id=int(row["employee_id"]),
            age=int(row["age"]),
            department=str(row["department"]),
            tenure_years=float(row["tenure_years"]),
            salary=Decimal(str(row["salary"])),
            satisfaction_score=float(row["satisfaction_score"]),
            avg_hours_weekly=float(row["avg_hours_weekly"]),
            promotions=int(row["promotions"]),
            remote_ratio=float(row["remote_ratio"]),
            last_evaluation=float(row["last_evaluation"]),
            attrition=int(row["attrition"]),
        )
        db_session.add(employee)
        count += 1

    db_session.commit()
    return count
