"""Seed the database from the CSV file.

Usage:
    python -m scripts.seed_db
"""

import os
import sys

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.database import Base, SessionLocal, engine
from src.models import Employee  # noqa: F401
from src.services.etl import run_pipeline


def main():
    csv_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data",
        "seed_employees.csv",
    )

    if not os.path.exists(csv_path):
        print(f"CSV not found at {csv_path}. Run scripts/generate_csv.py first.")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(Employee).count()
        if existing > 0:
            print(f"Database already has {existing} employees. Skipping seed.")
            return
        count = run_pipeline(csv_path, db)
        print(f"Seeded {count} employees into the database.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
