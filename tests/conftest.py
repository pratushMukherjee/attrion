"""Shared test fixtures: in-memory DB, test client, seed data, ML model."""

import random
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app
from src.models import Employee, Prediction
from src.services.ml import train_model

SQLALCHEMY_TEST_URL = "sqlite://"  # in-memory

engine_test = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine_test
)

DEPARTMENTS = ["Engineering", "Sales", "HR", "Marketing", "Finance", "Support"]


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create all tables once for the test session."""
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)


@pytest.fixture()
def db_session():
    """Yield a fresh database session and roll back after each test."""
    connection = engine_test.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db_session):
    """TestClient that uses the per-test db_session."""

    def _override():
        yield db_session

    app.dependency_overrides[get_db] = _override
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def seed_employees(db_session):
    """Insert 20 test employees into the database and return them."""
    random.seed(99)
    employees = []
    for i in range(1, 21):
        dept = DEPARTMENTS[i % len(DEPARTMENTS)]
        satisfaction = round(random.uniform(1.0, 5.0), 2)
        salary = random.randint(45000, 150000)
        hours = round(random.uniform(35.0, 60.0), 1)
        promotions = random.randint(0, 5)

        attrition_prob = 0.10
        if satisfaction < 2.5:
            attrition_prob += 0.25
        if salary < 65000:
            attrition_prob += 0.15
        if hours > 50:
            attrition_prob += 0.10
        if promotions == 0:
            attrition_prob += 0.10
        attrition = 1 if random.random() < attrition_prob else 0

        emp = Employee(
            employee_id=1000 + i,
            age=random.randint(22, 62),
            department=dept,
            tenure_years=round(random.uniform(0.5, 25.0), 1),
            salary=Decimal(str(salary)),
            satisfaction_score=satisfaction,
            avg_hours_weekly=hours,
            promotions=promotions,
            remote_ratio=round(random.uniform(0.0, 1.0), 2),
            last_evaluation=round(random.uniform(1.0, 5.0), 2),
            attrition=attrition,
        )
        db_session.add(emp)
        employees.append(emp)

    db_session.commit()
    for emp in employees:
        db_session.refresh(emp)
    return employees


@pytest.fixture()
def trained_model(db_session, seed_employees):
    """Train the ML model on the seed employees and return it."""
    model = train_model(db_session)
    return model
