"""Tests for prediction endpoints."""

import pytest


class TestPredictions:
    """Prediction API endpoint tests."""

    def test_predict_single_employee(self, client, trained_model, seed_employees):
        """POST /api/predictions/{id} returns a prediction with 201."""
        emp = seed_employees[0]
        response = client.post(f"/api/predictions/{emp.id}")
        assert response.status_code == 201
        data = response.json()
        assert "risk_score" in data
        assert "risk_level" in data
        assert 0.0 <= data["risk_score"] <= 1.0

    def test_predict_returns_risk_level(self, client, trained_model, seed_employees):
        """The returned risk_level is one of LOW, MEDIUM, HIGH."""
        emp = seed_employees[1]
        response = client.post(f"/api/predictions/{emp.id}")
        assert response.status_code == 201
        data = response.json()
        assert data["risk_level"] in ("LOW", "MEDIUM", "HIGH")

    def test_list_predictions(self, client, trained_model, seed_employees):
        """GET /api/predictions returns stored predictions."""
        # Create a prediction first
        emp = seed_employees[2]
        client.post(f"/api/predictions/{emp.id}")

        response = client.get("/api/predictions/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_predict_nonexistent_employee_returns_404(self, client, trained_model):
        """POST /api/predictions/{id} for a missing employee returns 404."""
        response = client.post("/api/predictions/999999")
        assert response.status_code == 404
