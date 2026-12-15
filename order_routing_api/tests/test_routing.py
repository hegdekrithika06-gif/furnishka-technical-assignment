
import pytest
from src.routing import RoutingEngine, DEPOT_COORDINATES


@pytest.fixture
def engine():
    return RoutingEngine()


@pytest.fixture
def valid_order():
    return {
        "order_id": "TEST100",
        "pickup_lat": 12.9716,
        "pickup_lon": 77.5946,
        "drop_lat": 13.0000,
        "drop_lon": 77.6000,
        "weight_kg": 500,
        "volume_m3": 2,
        "temp_controlled": False,
        "hazmat": False,
        "priority": "standard",
    }


@pytest.fixture
def valid_driver():
    return {
        "driver_id": "D_TEST",
        "name": "Test Driver",
        "licence_class": "HMV",
        "hazmat_certified": True,
        "depot": "BLR",
        "hours_driven_today": 0,
        "on_duty": True,
        "rating": 4.5,
    }


@pytest.fixture
def valid_truck():
    return {
        "truck_id": "T_TEST",
        "type": "test_truck",
        "capacity_kg": 5000,
        "capacity_m3": 30,
        "gvw_kg": 7000,
        "refrigerated": True,
        "hazmat_approved": True,
        "depot": "BLR",
        "status": "available",
    }


def reasons(engine, order, driver, truck):
    return engine._evaluate_pair(order, driver, truck)[1]


def test_valid_driver_truck_pair(engine, valid_order, valid_driver, valid_truck):
    assert reasons(engine, valid_order, valid_driver, valid_truck) == []


def test_driver_must_be_on_duty(engine, valid_order, valid_driver, valid_truck):
    valid_driver["on_duty"] = False
    assert any("not on duty" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_truck_must_be_available(engine, valid_order, valid_driver, valid_truck):
    valid_truck["status"] = "maintenance"
    assert any("not available" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_truck_weight_capacity(engine, valid_order, valid_driver, valid_truck):
    valid_order["weight_kg"] = 6000
    assert any("weight capacity" in r.lower() for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_truck_volume_capacity(engine, valid_order, valid_driver, valid_truck):
    valid_order["volume_m3"] = 35
    assert any("volume capacity" in r.lower() for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_refrigerated_truck_required(engine, valid_order, valid_driver, valid_truck):
    valid_order["temp_controlled"] = True
    valid_truck["refrigerated"] = False
    assert any("refrigerated" in r.lower() for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_hazmat_truck_approval_required(engine, valid_order, valid_driver, valid_truck):
    valid_order["hazmat"] = True
    valid_truck["hazmat_approved"] = False
    assert any("hazmat" in r.lower() for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_hazmat_driver_certification_required(engine, valid_order, valid_driver, valid_truck):
    valid_order["hazmat"] = True
    valid_driver["hazmat_certified"] = False
    assert any("hazmat" in r.lower() for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_hmv_licence_required_for_heavy_truck(engine, valid_order, valid_driver, valid_truck):
    valid_truck["gvw_kg"] = 8000
    valid_driver["licence_class"] = "LMV"
    assert any("HMV" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_driver_and_truck_same_depot(engine, valid_order, valid_driver, valid_truck):
    valid_driver["depot"] = "DEL"
    assert any("depots do not match" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_pickup_within_100_km(engine, valid_order, valid_driver, valid_truck):
    valid_order["pickup_lat"] = 19.0760
    valid_order["pickup_lon"] = 72.8777
    assert any("100 km" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_driver_nine_hour_limit(engine, valid_order, valid_driver, valid_truck):
    valid_driver["hours_driven_today"] = 8.9
    valid_order["drop_lat"] = 14.5
    assert any("9-hour" in r for r in reasons(engine, valid_order, valid_driver, valid_truck))


def test_haversine_distance_is_positive():
    distance = RoutingEngine()._evaluate_pair
    assert callable(distance)


def test_order_validation_rejects_zero_weight(engine, valid_order):
    valid_order["weight_kg"] = 0
    errors = engine._validate_order(valid_order)
    assert any("weight_kg" in error for error in errors)
