
from concurrent.futures import ThreadPoolExecutor

from src.routing import RoutingEngine


def test_concurrent_orders_do_not_share_resources():
    engine = RoutingEngine()

    order_one = {
        "order_id": "CONCURRENT001",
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

    order_two = order_one.copy()
    order_two["order_id"] = "CONCURRENT002"

    # Submit both orders using the same routing engine.
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_one = executor.submit(engine.route_order, order_one)
        future_two = executor.submit(engine.route_order, order_two)

        result_one = future_one.result()
        result_two = future_two.result()

    assert result_one["success"] is True
    assert result_two["success"] is True

    # Both orders must receive different drivers and trucks.
    assert result_one["driver"]["id"] != result_two["driver"]["id"]
    assert result_one["truck"]["id"] != result_two["truck"]["id"]
