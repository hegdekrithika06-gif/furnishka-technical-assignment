
import csv
import math
import threading
from pathlib import Path


DEPOT_COORDINATES = {
    "DEL": (28.6139, 77.2090),
    "BOM": (19.0760, 72.8777),
    "BLR": (12.9716, 77.5946),
    "HYD": (17.3850, 78.4867),
}

EARTH_RADIUS_KM = 6371.0
MAX_DRIVING_HOURS = 9.0
MAX_PICKUP_DISTANCE_KM = 100.0
AVERAGE_SPEED_KMH = 40.0
HANDLING_HOURS = 0.5


def parse_bool(value):
    return str(value).strip().lower() in {"true", "1", "yes"}


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance between two coordinates."""
    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


class RoutingEngine:
    def __init__(self, data_dir=None):
        self.lock = threading.RLock()

        if data_dir is None:
            data_dir = Path(__file__).resolve().parents[1] / "data"

        self.data_dir = Path(data_dir)
        self.drivers = self._load_csv("drivers.csv")
        self.trucks = self._load_csv("trucks.csv")

        self.assignments = {}

        self._validate_resources()

    def _load_csv(self, filename):
        path = self.data_dir / filename

        if not path.exists():
            raise FileNotFoundError(f"Required data file not found: {path}")

        records = {}

        with path.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError(f"{filename} has no header row")

            id_column = "driver_id" if filename == "drivers.csv" else "truck_id"

            if id_column not in reader.fieldnames:
                raise ValueError(f"{filename} is missing {id_column}")

            for row_number, row in enumerate(reader, start=2):
                resource_id = str(row.get(id_column, "")).strip()

                if not resource_id:
                    raise ValueError(
                        f"{filename}, row {row_number}: missing {id_column}"
                    )

                if resource_id in records:
                    raise ValueError(
                        f"{filename}: duplicate ID {resource_id}"
                    )

                records[resource_id] = row

        return records

    def _validate_resources(self):
        required_driver_fields = {
            "driver_id", "name", "licence_class", "hazmat_certified",
            "depot", "hours_driven_today", "on_duty", "rating"
        }

        required_truck_fields = {
            "truck_id", "capacity_kg", "capacity_m3", "gvw_kg",
            "refrigerated", "hazmat_approved", "depot", "status"
        }

        for driver_id, driver in self.drivers.items():
            missing = required_driver_fields - set(driver.keys())
            if missing:
                raise ValueError(
                    f"Driver {driver_id} is missing fields: {sorted(missing)}"
                )

            try:
                driver["hours_driven_today"] = float(
                    driver["hours_driven_today"]
                )
                driver["rating"] = float(driver["rating"])
            except (ValueError, TypeError):
                raise ValueError(f"Invalid numeric data for driver {driver_id}")

            driver["hazmat_certified"] = parse_bool(
                driver["hazmat_certified"]
            )
            driver["on_duty"] = parse_bool(driver["on_duty"])
            driver["depot"] = driver["depot"].strip().upper()

            if driver["depot"] not in DEPOT_COORDINATES:
                raise ValueError(f"Unknown depot for driver {driver_id}")

            if driver["hours_driven_today"] < 0:
                raise ValueError(f"Negative driving hours for {driver_id}")

        for truck_id, truck in self.trucks.items():
            missing = required_truck_fields - set(truck.keys())
            if missing:
                raise ValueError(
                    f"Truck {truck_id} is missing fields: {sorted(missing)}"
                )

            try:
                truck["capacity_kg"] = float(truck["capacity_kg"])
                truck["capacity_m3"] = float(truck["capacity_m3"])
                truck["gvw_kg"] = float(truck["gvw_kg"])
            except (ValueError, TypeError):
                raise ValueError(f"Invalid numeric data for truck {truck_id}")

            truck["refrigerated"] = parse_bool(truck["refrigerated"])
            truck["hazmat_approved"] = parse_bool(
                truck["hazmat_approved"]
            )
            truck["depot"] = truck["depot"].strip().upper()
            truck["status"] = truck["status"].strip().lower()

            if truck["depot"] not in DEPOT_COORDINATES:
                raise ValueError(f"Unknown depot for truck {truck_id}")

            if truck["capacity_kg"] <= 0 or truck["capacity_m3"] <= 0:
                raise ValueError(f"Invalid capacity for truck {truck_id}")

    def _validate_order(self, order):
        required = {
            "order_id", "pickup_lat", "pickup_lon",
            "drop_lat", "drop_lon", "weight_kg", "volume_m3",
            "temp_controlled", "hazmat", "priority"
        }

        missing = required - set(order.keys())
        if missing:
            return [f"Missing required fields: {sorted(missing)}"]

        try:
            for field in (
                "pickup_lat", "pickup_lon", "drop_lat", "drop_lon",
                "weight_kg", "volume_m3"
            ):
                order[field] = float(order[field])
        except (ValueError, TypeError):
            return ["Coordinates, weight and volume must be numeric"]

        if not str(order["order_id"]).strip():
            return ["order_id cannot be empty"]

        if order["weight_kg"] <= 0:
            return ["weight_kg must be greater than zero"]

        if order["volume_m3"] <= 0:
            return ["volume_m3 must be greater than zero"]

        for field in ("pickup_lat", "drop_lat"):
            if not -90 <= order[field] <= 90:
                return [f"{field} must be between -90 and 90"]

        for field in ("pickup_lon", "drop_lon"):
            if not -180 <= order[field] <= 180:
                return [f"{field} must be between -180 and 180"]

        order["temp_controlled"] = parse_bool(order["temp_controlled"])
        order["hazmat"] = parse_bool(order["hazmat"])
        order["priority"] = str(order["priority"]).strip().lower()

        if order["priority"] not in {"express", "standard"}:
            return ["priority must be express or standard"]

        return []

    def _is_resource_assigned(self, resource_id, resource_type):
        for assignment in self.assignments.values():
            if assignment["status"] == "assigned":
                if assignment[resource_type]["id"] == resource_id:
                    return True
        return False

    def _evaluate_pair(self, order, driver, truck):
        reasons = []

        if truck["status"] != "available":
            reasons.append("Truck is not available")

        if not driver["on_duty"]:
            reasons.append("Driver is not on duty")

        if self._is_resource_assigned(truck["truck_id"], "truck"):
            reasons.append("Truck is already assigned")

        if self._is_resource_assigned(driver["driver_id"], "driver"):
            reasons.append("Driver is already assigned")

        if truck["capacity_kg"] < order["weight_kg"]:
            reasons.append("Truck weight capacity is insufficient")

        if truck["capacity_m3"] < order["volume_m3"]:
            reasons.append("Truck volume capacity is insufficient")

        if order["temp_controlled"] and not truck["refrigerated"]:
            reasons.append("Order requires a refrigerated truck")

        if order["hazmat"]:
            if not truck["hazmat_approved"]:
                reasons.append("Truck is not hazmat approved")
            if not driver["hazmat_certified"]:
                reasons.append("Driver is not hazmat certified")

        if truck["gvw_kg"] > 7500 and driver["licence_class"] != "HMV":
            reasons.append("Truck requires an HMV licence")

        if driver["depot"] != truck["depot"]:
            reasons.append("Driver and truck depots do not match")

        depot_lat, depot_lon = DEPOT_COORDINATES[truck["depot"]]

        depot_to_pickup = haversine_distance(
            depot_lat, depot_lon,
            order["pickup_lat"], order["pickup_lon"]
        )

        pickup_to_drop = haversine_distance(
            order["pickup_lat"], order["pickup_lon"],
            order["drop_lat"], order["drop_lon"]
        )

        if depot_to_pickup > MAX_PICKUP_DISTANCE_KM:
            reasons.append("Pickup is more than 100 km from depot")

        trip_hours = (
            (depot_to_pickup + pickup_to_drop) / AVERAGE_SPEED_KMH
            + HANDLING_HOURS
        )

        total_hours = driver["hours_driven_today"] + trip_hours

        if total_hours > MAX_DRIVING_HOURS:
            reasons.append("Driver would exceed the 9-hour driving limit")

        if reasons:
            return None, reasons

        return {
            "depot_to_pickup_km": round(depot_to_pickup, 2),
            "pickup_to_drop_km": round(pickup_to_drop, 2),
            "total_distance_km": round(
                depot_to_pickup + pickup_to_drop, 2
            ),
            "trip_hours": round(trip_hours, 2),
            "capacity_waste": (
                (truck["capacity_kg"] - order["weight_kg"])
                / truck["capacity_kg"]
                +
                (truck["capacity_m3"] - order["volume_m3"])
                / truck["capacity_m3"]
            ),
        }, []

    def _score_pair(self, order, driver, truck, trip):
        # Express orders prioritize driver rating.
        # Standard orders prioritize efficient truck capacity usage.
        if order["priority"] == "express":
            return (
                -driver["rating"],
                driver["hours_driven_today"],
                trip["capacity_waste"],
                trip["trip_hours"],
                driver["driver_id"],
                truck["truck_id"],
            )

        # For non-hazmat orders, avoid using a hazmat-certified
        # driver when a suitable non-certified driver is available.
        unnecessary_hazmat = (
            1 if not order["hazmat"] and driver["hazmat_certified"] else 0
        )

        return (
            trip["capacity_waste"],
            unnecessary_hazmat,
            -driver["rating"],
            driver["hours_driven_today"],
            trip["trip_hours"],
            driver["driver_id"],
            truck["truck_id"],
        )

    def route_order(self, order):
        with self.lock:
            order = dict(order)
            order_id = str(order.get("order_id", "")).strip()

            # Idempotency: never create a second assignment for an
            # order ID that has already been processed.
            if order_id and order_id in self.assignments:
                return dict(self.assignments[order_id])

            errors = self._validate_order(order)
            if errors:
                return {
                    "success": False,
                    "order_id": order_id or None,
                    "reasons": errors,
                }

            candidates = []
            blocking_reasons = set()

            for driver in self.drivers.values():
                for truck in self.trucks.values():
                    trip, reasons = self._evaluate_pair(
                        order, driver, truck
                    )

                    if trip is None:
                        blocking_reasons.update(reasons)
                        continue

                    score = self._score_pair(order, driver, truck, trip)
                    candidates.append((score, driver, truck, trip))

            if not candidates:
                return {
                    "success": False,
                    "order_id": order_id,
                    "reasons": sorted(blocking_reasons)
                    or ["No eligible driver-truck combination found"],
                }

            candidates.sort(key=lambda item: item[0])
            _, driver, truck, trip = candidates[0]

            assignment = {
                "success": True,
                "order_id": order_id,
                "status": "assigned",
                "driver": {
                    "id": driver["driver_id"],
                    "name": driver["name"],
                },
                "truck": {
                    "id": truck["truck_id"],
                    "type": truck.get("type", "unknown"),
                },
                "distance_km": trip["total_distance_km"],
                "estimated_hours": trip["trip_hours"],
                "reason": (
                    f"Selected the best eligible pair for "
                    f"{order['priority']} priority based on capacity "
                    f"efficiency, driver suitability and availability."
                ),
                "trip_hours": trip["trip_hours"],
            }

            self.assignments[order_id] = assignment
            return dict(assignment)

    def route_batch(self, orders):
        # Express orders are routed first. Ties are resolved by order ID.
        sorted_orders = sorted(
            orders,
            key=lambda order: (
                0 if str(order.get("priority", "")).lower() == "express"
                else 1,
                str(order.get("order_id", "")),
            ),
        )

        results = []
        for order in sorted_orders:
            results.append(self.route_order(order))

        return results

    def get_assignments(self):
        with self.lock:
            return [dict(item) for item in self.assignments.values()]

    def get_assignment(self, order_id):
        with self.lock:
            assignment = self.assignments.get(order_id)
            return dict(assignment) if assignment else None

    def cancel_assignment(self, order_id):
        with self.lock:
            assignment = self.assignments.get(order_id)

            if not assignment or assignment["status"] != "assigned":
                return None

            assignment["status"] = "cancelled"
            return dict(assignment)

    def complete_assignment(self, order_id):
        with self.lock:
            assignment = self.assignments.get(order_id)

            if not assignment or assignment["status"] != "assigned":
                return None

            driver_id = assignment["driver"]["id"]
            driver = self.drivers[driver_id]

            driver["hours_driven_today"] += assignment["trip_hours"]
            assignment["status"] = "delivered"

            return dict(assignment)

    def get_drivers(self, available_only=False):
        with self.lock:
            result = []

            for driver in self.drivers.values():
                item = dict(driver)
                item["available"] = (
                    driver["on_duty"]
                    and not self._is_resource_assigned(
                        driver["driver_id"], "driver"
                    )
                )

                if not available_only or item["available"]:
                    result.append(item)

            return result

    def get_trucks(self, available_only=False):
        with self.lock:
            result = []

            for truck in self.trucks.values():
                item = dict(truck)
                item["available"] = (
                    truck["status"] == "available"
                    and not self._is_resource_assigned(
                        truck["truck_id"], "truck"
                    )
                )

                if not available_only or item["available"]:
                    result.append(item)

            return result
