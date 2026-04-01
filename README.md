# Attrion -- AI-Powered HR Analytics Pipeline

Predict employee attrition risk using machine learning, served through a modern REST API.

## Description

Attrion is a full-stack Python application that ingests HR employee data through an ETL pipeline, trains a Random Forest classifier to predict attrition risk, and exposes predictions and analytics through a FastAPI REST API. The project uses SQLite so it runs out of the box with zero external dependencies beyond Python packages.

## Architecture

```
+--------------+     +---------------+     +--------------+
|  REST API    |---->|   Services    |---->|  Database     |
|  (FastAPI)   |     |  (ETL, ML)    |     |  (SQLite)    |
+--------------+     +---------------+     +--------------+
                           |
                     +-----v------+
                     |  ML Model  |
                     | (sklearn)  |
                     +------------+
```

**Layers:**

- **REST API** -- FastAPI routers handle HTTP requests, validate input with Pydantic, and return JSON responses.
- **Services** -- Business logic is separated into three service modules: ETL (data ingestion), ML (training and prediction), and Analytics (aggregate computations).
- **ML Model** -- A scikit-learn Pipeline combining a ColumnTransformer (StandardScaler + OneHotEncoder) with a RandomForestClassifier. Trained at startup and held in memory.
- **Database** -- SQLAlchemy ORM backed by SQLite. Tables are auto-created on first run. Salary is stored as Numeric(10, 2) for financial precision.

## Tech Stack

| Layer        | Technology                     |
|--------------|--------------------------------|
| API          | FastAPI 0.115, Uvicorn 0.34    |
| ML           | scikit-learn 1.6 (Random Forest) |
| Data         | pandas 2.2, numpy 2.2         |
| ORM          | SQLAlchemy 2.0                 |
| Database     | SQLite (built-in)              |
| Validation   | Pydantic 2.10                  |
| Testing      | pytest 8.3, httpx 0.28         |

## Setup

```bash
# Clone the repository
git clone <repo-url> && cd attrion

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn src.main:app --reload
```

The server starts at http://localhost:8000. On first launch it will:
1. Create the SQLite database and tables.
2. Seed 200 employees from `data/seed_employees.csv`.
3. Train the Random Forest model.

Interactive API docs are available at http://localhost:8000/docs.

## API Endpoints

### Root

| Method | Path | Description |
|--------|------|-------------|
| GET    | `/`  | Health check |

### Employees

| Method | Path                    | Description                          |
|--------|-------------------------|--------------------------------------|
| GET    | `/api/employees/`       | List employees (pagination: skip, limit) |
| GET    | `/api/employees/{id}`   | Get employee by database ID          |
| POST   | `/api/employees/`       | Create a new employee (returns 201)  |
| PUT    | `/api/employees/{id}`   | Update an existing employee          |
| DELETE | `/api/employees/{id}`   | Delete an employee (returns 204)     |

### Predictions

| Method | Path                         | Description                          |
|--------|------------------------------|--------------------------------------|
| POST   | `/api/predictions/{id}`      | Predict attrition for one employee   |
| GET    | `/api/predictions/`          | List all stored predictions          |
| POST   | `/api/predictions/batch`     | Predict attrition for all employees  |

### Analytics

| Method | Path                              | Description                       |
|--------|-----------------------------------|-----------------------------------|
| GET    | `/api/analytics/summary`          | Overall workforce statistics      |
| GET    | `/api/analytics/department`       | Statistics grouped by department  |
| GET    | `/api/analytics/risk-distribution`| Count of predictions per risk level |

## Database Schema

### employees

| Column              | Type          | Constraints               |
|---------------------|---------------|---------------------------|
| id                  | INTEGER       | PK, autoincrement         |
| employee_id         | INTEGER       | UNIQUE, INDEXED           |
| age                 | INTEGER       | NOT NULL                  |
| department          | VARCHAR       | NOT NULL                  |
| tenure_years        | FLOAT         | NOT NULL                  |
| salary              | NUMERIC(10,2) | NOT NULL                 |
| satisfaction_score  | FLOAT         |                           |
| avg_hours_weekly    | FLOAT         |                           |
| promotions          | INTEGER       | DEFAULT 0                 |
| remote_ratio        | FLOAT         |                           |
| last_evaluation     | FLOAT         |                           |
| attrition           | INTEGER       | 0 or 1                    |
| created_at          | DATETIME      | DEFAULT utcnow            |

### predictions

| Column         | Type     | Constraints                    |
|----------------|----------|--------------------------------|
| id             | INTEGER  | PK, autoincrement              |
| employee_id    | INTEGER  | FK -> employees.id, INDEXED    |
| risk_score     | FLOAT    | NOT NULL, 0.0 - 1.0            |
| risk_level     | VARCHAR  | NOT NULL (LOW/MEDIUM/HIGH)     |
| features_used  | VARCHAR  | JSON string                    |
| predicted_at   | DATETIME | DEFAULT utcnow                 |

## Testing

```bash
pytest tests/ -v
```

The test suite uses an in-memory SQLite database, so no setup is required. Tests cover:

- **Employee CRUD** (4 tests) -- create, read, list, delete
- **Predictions** (4 tests) -- single prediction, risk level validation, listing, 404 handling
- **ETL Pipeline** (3 tests) -- CSV loading, null handling, full pipeline
- **ML Model** (3 tests) -- training, score validation, risk level assignment

## Project Structure

```
attrion/
|-- README.md
|-- CLAUDE.md
|-- project_plan.md
|-- .gitignore
|-- requirements.txt
|-- src/
|   |-- __init__.py
|   |-- main.py
|   |-- config.py
|   |-- database.py
|   |-- models.py
|   |-- schemas.py
|   |-- api/
|   |   |-- __init__.py
|   |   |-- employees.py
|   |   |-- predictions.py
|   |   +-- analytics.py
|   |-- services/
|   |   |-- __init__.py
|   |   |-- etl.py
|   |   |-- ml.py
|   |   +-- analytics.py
|   +-- ml/
|       |-- __init__.py
|       +-- pipeline.py
|-- data/
|   +-- seed_employees.csv
|-- tests/
|   |-- __init__.py
|   |-- conftest.py
|   |-- test_employees.py
|   |-- test_predictions.py
|   |-- test_etl.py
|   +-- test_ml.py
+-- scripts/
    |-- generate_csv.py
    +-- seed_db.py
```
