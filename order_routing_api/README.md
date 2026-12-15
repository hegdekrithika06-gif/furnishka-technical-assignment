
# Order Routing API

A FastAPI-based delivery order routing system that assigns eligible drivers and trucks to orders using operational, capacity, safety, depot, and driving-time constraints.

## Features

- Automatic driver and truck selection.
- Validation of driver and truck eligibility.
- Haversine distance calculation.
- Driving-time estimation with handling allowance.
- Express and standard order prioritization.
- Batch order routing.
- Assignment tracking, cancellation, and completion.
- Idempotent order routing to prevent duplicate reservations.
- Thread-safe routing using a lock.
- CSV resource data validation.
- Automated unit, API, and concurrency tests.

## Project Structure

order_routing_api/
|-- data/
|   |-- drivers.csv
|   |-- trucks.csv
|   |-- orders.csv
|-- src/
|   |-- __init__.py
|   |-- main.py
|   |-- routing.py
|-- tests/
|   |-- test_api.py
|   |-- test_concurrency.py
|   |-- test_routing.py
|-- README.md

requirements.txt (shared at submission root)

## Requirements

- Python 3.10 or later
- pip

## Setup

Run these commands from the `order_routing_api` directory.

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate it

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r ../requirements.txt
```

## Run the API

```bash
python -m uvicorn src.main:app --reload
```

The API runs at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/drivers` | List drivers |
| GET | `/trucks` | List trucks |
| POST | `/orders/route` | Route one order |
| POST | `/orders/route-batch` | Route multiple orders |
| GET | `/assignments` | List assignments |
| GET | `/assignments/{order_id}` | Get an assignment |
| DELETE | `/assignments/{order_id}` | Cancel an assignment |
| POST | `/assignments/{order_id}/complete` | Complete an assignment |

Driver and truck listing endpoints support the optional `available_only` query parameter.

Example:

```text
GET /drivers?available_only=true
GET /trucks?available_only=true
```

## Sample Order Request

POST `/orders/route`

```json
{
  "order_id": "ORD1001",
  "customer": "Sample Customer",
  "pickup_lat": 13.0995,
  "pickup_lon": 77.7734,
  "drop_lat": 13.3221,
  "drop_lon": 77.8545,
  "weight_kg": 491,
  "volume_m3": 2.8,
  "temp_controlled": true,
  "hazmat": false,
  "priority": "standard"
}
```

The response includes the selected driver, truck, distance, estimated hours, and selection reason.

## Routing Rules

A driver-truck pair is eligible only when all applicable conditions are satisfied:

1. Truck status must be `available`.
2. Driver must be `on_duty`.
3. Neither resource can already be assigned to another active order.
4. Truck weight and volume capacities must accommodate the order.
5. Temperature-controlled orders require refrigerated trucks.
6. Hazardous-material orders require both a hazmat-approved truck and a hazmat-certified driver.
7. Trucks with GVW above 7,500 kg require an HMV-licensed driver.
8. Driver and truck must belong to the same depot.
9. Pickup must be within 100 km of the depot.
10. The driver's total driving time must not exceed 9 hours.

### Driving Time Estimation

The system uses the Haversine formula to calculate geographical distances.

Estimated trip time:

```text
Trip Hours =
(Depot-to-Pickup Distance + Pickup-to-Drop Distance)
 / 40 km/h + 0.5 hours
```

The estimated trip time is added to the driver's recorded driving hours for the day.

## Scoring and Selection

Only pairs that satisfy all hard routing rules are considered.

**Express orders:**
- Prefer drivers with higher ratings.
- Prefer drivers with fewer hours already driven.
- Use truck capacity efficiency and estimated trip time as subsequent tie-breakers.

**Standard orders:**
- Prefer efficient truck capacity utilization.
- Avoid assigning hazmat-certified drivers to non-hazmat orders when other eligible drivers are available.
- Use driver rating, driving hours, and trip time as subsequent tie-breakers.

Resource IDs provide deterministic final tie-breakers.

## Batch Routing

Batch requests are processed in the following order:

1. Express orders before standard orders.
2. Order ID in ascending order within each priority.

This ensures higher-priority orders are considered first while keeping processing deterministic.

## Assignment Lifecycle

- **Assigned:** Driver and truck are reserved.
- **Cancelled:** Assignment is cancelled and both resources are released.
- **Delivered:** Assignment is completed, the truck is released, and the driver's recorded driving hours are updated.

Repeated requests with the same order ID return the existing assignment rather than reserving additional resources.

## Input and Data Validation

- Required order fields are validated.
- Weight and volume must be positive.
- Latitude and longitude must be within valid geographical ranges.
- Priority must be `express` or `standard`.
- Extra order fields are rejected.
- CSV resource files are checked for required columns, missing identifiers, duplicate identifiers, invalid depot values, and invalid resource values.

Orders that cannot be routed return a failure response with the reasons preventing assignment.

## State Management and Concurrency

Assignment state is maintained in application memory.

A thread lock protects routing and assignment updates so simultaneous requests cannot reserve the same active driver or truck.

**Important:** Assignments are not persisted to a database. They are lost when the application restarts.

## Run Tests

From the `order_routing_api` directory:

```bash
python -m pytest -v
```

The test suite covers routing rules, API endpoints, validation, idempotency, cancellation, completion, batch routing, and concurrent requests.

## Assumptions and Future Improvements

### Assumptions

- Average vehicle speed is assumed to be 40 km/h.
- Handling time is fixed at 30 minutes.
- Depot coordinates are configured in the routing module.
- Assignment state is in memory for the lifetime of the application.

### Future Improvements

- Persist assignments using a relational database.
- Add authentication and role-based access.
- Introduce configurable travel speeds and handling times.
- Add route optimization using real road-network distances.
- Add structured logging and monitoring.
