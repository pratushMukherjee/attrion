# Attrion - Project Plan

## Project Goals

Attrion is a portfolio project demonstrating full-stack Python engineering skills relevant to the Leidos Digital Modernization sector, specifically HR/ERP systems. The project showcases:

1. **Data Engineering**: An ETL pipeline that ingests, cleans, validates, and loads HR employee data from CSV into a relational database.
2. **Machine Learning**: A scikit-learn Random Forest classifier trained on employee features to predict attrition risk, deployed behind a REST API.
3. **API Development**: A FastAPI-based REST API providing CRUD operations for employee records, on-demand attrition predictions, and aggregate analytics.
4. **Software Quality**: A comprehensive test suite (pytest) covering all layers of the application.

## Technical Decisions

### Why FastAPI?
FastAPI provides automatic OpenAPI documentation, async support, and Pydantic-based request validation. It is widely adopted in modern Python services and aligns with Leidos's emphasis on digital modernization.

### Why SQLite?
SQLite requires zero configuration, ships with Python, and allows reviewers to clone the repo and run the project immediately. The SQLAlchemy ORM layer makes it trivial to swap in PostgreSQL or another production database.

### Why Random Forest?
Random Forest classifiers handle mixed feature types well, resist overfitting on small datasets, provide feature importance rankings, and output class probabilities that map naturally to a risk score.

### Why Numeric for Salary?
Floating-point types introduce rounding errors in financial calculations. SQLAlchemy's `Numeric(10, 2)` and Python's `Decimal` type preserve exact dollar-and-cent values.

## Implementation Approach

### Layer Architecture
```
REST API (FastAPI routers)
    |
Services (ETL, ML, Analytics)
    |
Data Layer (SQLAlchemy ORM + SQLite)
```

### Startup Sequence
1. Create all database tables via SQLAlchemy `create_all`.
2. Check if the employees table is empty; if so, run the ETL pipeline against `data/seed_employees.csv`.
3. Train the Random Forest model on all employee records currently in the database.
4. The model is held in memory for the lifetime of the process.

### Testing Strategy
- An in-memory SQLite database is created fresh for each test session, ensuring test isolation.
- A seed fixture populates 20 employees with known feature distributions so prediction tests are deterministic.
- The ML model is trained once per test session via a session-scoped fixture.

## Milestones

1. Scaffold project structure and configuration.
2. Implement SQLAlchemy models and database setup.
3. Build the ETL pipeline and generate seed data.
4. Implement the ML pipeline (training + prediction).
5. Build all API endpoints.
6. Write and pass all tests.
7. Polish documentation (README, CLAUDE.md).
