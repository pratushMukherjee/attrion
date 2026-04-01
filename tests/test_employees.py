"""Tests for employee CRUD endpoints."""

import pytest


class TestEmployeeCRUD:
    """Employee API endpoint tests."""

    def test_create_employee(self, client):
        """POST /api/employees creates a new employee and returns 201."""
        payload = {
            "employee_id": 9001,
            "age": 30,
            "department": "Engineering",
            "tenure_years": 3.5,
            "salary": "85000.00",
            "satisfaction_score": 4.2,
            "avg_hours_weekly": 42.0,
            "promotions": 1,
            "remote_ratio": 0.8,
            "last_evaluation": 4.0,
            "attrition": 0,
        }
        response = client.post("/api/employees/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["employee_id"] == 9001
        assert data["department"] == "Engineering"
        assert float(data["salary"]) == 85000.00
        assert data["id"] is not None

    def test_get_employee(self, client, seed_employees):
        """GET /api/employees/{id} returns the correct employee."""
        emp = seed_employees[0]
        response = client.get(f"/api/employees/{emp.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["employee_id"] == emp.employee_id
        assert data["department"] == emp.department

    def test_list_employees(self, client, seed_employees):
        """GET /api/employees returns a paginated list."""
        response = client.get("/api/employees/?skip=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 10

    def test_delete_employee(self, client, seed_employees):
        """DELETE /api/employees/{id} removes the employee."""
        emp = seed_employees[-1]
        response = client.delete(f"/api/employees/{emp.id}")
        assert response.status_code == 204

        # Verify it is gone
        response = client.get(f"/api/employees/{emp.id}")
        assert response.status_code == 404
