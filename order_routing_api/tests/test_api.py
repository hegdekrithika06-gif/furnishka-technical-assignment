
import pytest
from fastapi.testclient import TestClient

from src import main
from src.routing import RoutingEngine


@pytest.fixture
def client(monkeypatch):
    # Use a fresh routing engine for every test.
    monkeypatch.setattr(main, "engine", RoutingEngine())
    return TestClient(main.app)


@pytest.fixture
def sample_order():
    return {
        "order_id": "API_TEST001",
        "customer": "Test Customer",
        "pickup_lat": 13.0995,
        "pickup_lon": 77.7734,
        "drop_lat": 13.3221,
        "drop_lon": 77.8545,
        "weight_kg": 491,
        "volume_m3": 2.8,
        "temp_controlled": True,
        "hazmat": False,
        "priority": "standard",
    }


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_list_drivers(client):
    response = client.get("/drivers?available_only=false")

    assert response.status_code == 200
    assert len(response.json()) == 30


def test_list_trucks(client):
    response = client.get("/trucks?available_only=false")

    assert response.status_code == 200
    assert len(response.json()) == 32


def test_route_order_success(client, sample_order):
    response = client.post("/orders/route", json=sample_order)

    assert response.status_code == 200

    result = response.json()
    assert result["success"] is True
    assert result["order_id"] == "API_TEST001"
    assert result["status"] == "assigned"
    assert "driver" in result
    assert "truck" in result
    assert result["estimated_hours"] > 0


def test_route_order_is_idempotent(client, sample_order):
    first = client.post("/orders/route", json=sample_order)
    second = client.post("/orders/route", json=sample_order)

    assert first.status_code == 200
    assert second.status_code == 200

    first_result = first.json()
    second_result = second.json()

    assert first_result["driver"]["id"] == second_result["driver"]["id"]
    assert first_result["truck"]["id"] == second_result["truck"]["id"]


def test_get_assignment(client, sample_order):
    client.post("/orders/route", json=sample_order)

    response = client.get("/assignments/API_TEST001")

    assert response.status_code == 200
    assert response.json()["order_id"] == "API_TEST001"


def test_list_assignments(client, sample_order):
    client.post("/orders/route", json=sample_order)

    response = client.get("/assignments")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_cancel_assignment(client, sample_order):
    client.post("/orders/route", json=sample_order)

    response = client.delete("/assignments/API_TEST001")

    assert response.status_code == 200
    assert response.json()["assignment"]["status"] == "cancelled"


def test_complete_assignment(client, sample_order):
    client.post("/orders/route", json=sample_order)

    response = client.post("/assignments/API_TEST001/complete")

    assert response.status_code == 200
    assert response.json()["assignment"]["status"] == "delivered"


def test_invalid_zero_weight(client, sample_order):
    sample_order["weight_kg"] = 0

    response = client.post("/orders/route", json=sample_order)

    assert response.status_code == 422


def test_invalid_priority(client, sample_order):
    sample_order["priority"] = "urgent"

    response = client.post("/orders/route", json=sample_order)

    assert response.status_code == 422


def test_missing_order_field(client, sample_order):
    del sample_order["pickup_lat"]

    response = client.post("/orders/route", json=sample_order)

    assert response.status_code == 422


def test_unknown_assignment_returns_404(client):
    response = client.get("/assignments/UNKNOWN_ORDER")

    assert response.status_code == 404


def test_route_batch(client, sample_order):
    second_order = sample_order.copy()
    second_order["order_id"] = "API_TEST002"
    second_order["priority"] = "express"

    response = client.post(
        "/orders/route-batch",
        json=[sample_order, second_order],
    )

    assert response.status_code == 200

    results = response.json()
    assert len(results) == 2
    assert results[0]["order_id"] == "API_TEST002"
    assert results[1]["order_id"] == "API_TEST001"
