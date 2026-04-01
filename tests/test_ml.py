"""Tests for the ML model training and prediction."""

import pytest

from src.services.ml import predict_attrition, train_model


class TestML:
    """ML pipeline tests."""

    def test_model_trains_successfully(self, db_session, seed_employees):
        """train_model returns a fitted sklearn pipeline."""
        model = train_model(db_session)
        assert model is not None
        # The pipeline should have a predict method
        assert hasattr(model, "predict")
        assert hasattr(model, "predict_proba")

    def test_prediction_returns_valid_score(self, trained_model):
        """predict_attrition returns a risk_score between 0 and 1."""
        features = {
            "age": 35,
            "tenure_years": 5.0,
            "salary": 70000.0,
            "satisfaction_score": 3.5,
            "avg_hours_weekly": 42.0,
            "promotions": 1,
            "remote_ratio": 0.5,
            "last_evaluation": 3.5,
            "department": "Engineering",
        }
        result = predict_attrition(trained_model, features)
        assert 0.0 <= result["risk_score"] <= 1.0
        assert "features_used" in result

    def test_risk_level_assignment(self, trained_model):
        """predict_attrition assigns LOW, MEDIUM, or HIGH risk level."""
        features = {
            "age": 25,
            "tenure_years": 0.5,
            "salary": 45000.0,
            "satisfaction_score": 1.5,
            "avg_hours_weekly": 58.0,
            "promotions": 0,
            "remote_ratio": 0.1,
            "last_evaluation": 1.5,
            "department": "Sales",
        }
        result = predict_attrition(trained_model, features)
        assert result["risk_level"] in ("LOW", "MEDIUM", "HIGH")
