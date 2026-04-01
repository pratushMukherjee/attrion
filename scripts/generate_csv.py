"""Generate realistic synthetic HR seed data."""

import csv
import os
import random

random.seed(42)

DEPARTMENTS = ["Engineering", "Sales", "HR", "Marketing", "Finance", "Support"]

OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "seed_employees.csv"
)

COLUMNS = [
    "employee_id",
    "age",
    "department",
    "tenure_years",
    "salary",
    "satisfaction_score",
    "avg_hours_weekly",
    "promotions",
    "remote_ratio",
    "last_evaluation",
    "attrition",
]


def generate_row(eid: int) -> dict:
    department = random.choice(DEPARTMENTS)
    age = random.randint(22, 62)
    tenure_years = round(random.uniform(0.5, 25.0), 1)
    salary = random.randint(45000, 150000)
    satisfaction_score = round(random.uniform(1.0, 5.0), 2)
    avg_hours_weekly = round(random.uniform(35.0, 60.0), 1)
    promotions = random.randint(0, 5)
    remote_ratio = round(random.uniform(0.0, 1.0), 2)
    last_evaluation = round(random.uniform(1.0, 5.0), 2)

    # Make attrition correlate with negative factors
    attrition_prob = 0.10
    if satisfaction_score < 2.5:
        attrition_prob += 0.25
    if salary < 65000:
        attrition_prob += 0.15
    if avg_hours_weekly > 50:
        attrition_prob += 0.10
    if promotions == 0:
        attrition_prob += 0.10
    if last_evaluation < 2.5:
        attrition_prob += 0.10

    # Cap and clamp
    attrition_prob = min(attrition_prob, 0.85)
    attrition = 1 if random.random() < attrition_prob else 0

    return {
        "employee_id": eid,
        "age": age,
        "department": department,
        "tenure_years": tenure_years,
        "salary": salary,
        "satisfaction_score": satisfaction_score,
        "avg_hours_weekly": avg_hours_weekly,
        "promotions": promotions,
        "remote_ratio": remote_ratio,
        "last_evaluation": last_evaluation,
        "attrition": attrition,
    }


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for eid in range(1, 201):
            writer.writerow(generate_row(eid))
    print(f"Generated 200 rows -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
