"""FastAPI application entry point."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.database import Base, SessionLocal, engine
from src.api import employees, predictions, analytics
from src.models import Employee  # noqa: F401 -- ensure models are registered
from src.services.etl import run_pipeline
from src.services.ml import train_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown logic: create tables, seed data, train model."""
    # Create all tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Seed from CSV if database is empty
        count = db.query(Employee).count()
        if count == 0:
            csv_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data",
                "seed_employees.csv",
            )
            if os.path.exists(csv_path):
                run_pipeline(csv_path, db)

        # Train the ML model
        if db.query(Employee).count() > 0:
            train_model(db)
    finally:
        db.close()

    yield  # application runs


app = FastAPI(
    title="Attrion - HR Analytics API",
    description="AI-powered HR analytics for predicting employee attrition risk.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(employees.router)
app.include_router(predictions.router)
app.include_router(analytics.router)


@app.get("/", tags=["root"])
def root():
    """Health check / welcome endpoint."""
    return {
        "name": "Attrion - HR Analytics API",
        "version": "1.0.0",
        "status": "running",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
