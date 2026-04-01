# Attrion - HR Analytics Pipeline

## Quick Start
pip install -r requirements.txt
python -m src.main  # or: uvicorn src.main:app --reload

## Run Tests
pytest tests/ -v

## Architecture
- FastAPI REST API with SQLAlchemy ORM
- scikit-learn Random Forest for attrition prediction
- ETL pipeline for data ingestion
- SQLite database (auto-created on startup)
