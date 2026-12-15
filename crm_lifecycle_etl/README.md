# CRM Lifecycle ETL Pipeline

## Project Overview

This project implements a Python-based CRM Lifecycle ETL pipeline that extracts, cleans, validates, deduplicates, scores, and routes CRM records.

The processed datasets are loaded into a SQLite warehouse and analyzed using SQL queries to generate business insights.

## Technologies Used

- Python 3.12
- Pandas
- SQLite
- SQL
- Pytest

## Project Structure

```text
crm_lifecycle_etl/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   └── decisions.md
│
├── sql/
│   └── analytics.sql
│
├── src/
│   ├── cleaning.py
│   ├── extract.py
│   ├── deduplicate.py
│   ├── quarantine_orphans.py
│   ├── clean_activities.py
│   ├── normalize_datasets.py
│   ├── check_future_activities.py
│   ├── lead_scoring.py
│   ├── lifecycle_routing.py
│   ├── validate_routing.py
│   ├── load_warehouse.py
│   └── run_analytics.py
│
├── tests/
│   └── test_cleaning.py
│
├── warehouse/
│   └── crm_warehouse.db
│
├── lifecycle_design.md
└── README.md
```

## Setup

1. Install Python 3.12 or later.
2. Create and activate a virtual environment.
3. Install the required dependencies:

```bash
pip install pandas pytest
```

SQLite is included with Python's standard library.

## Pipeline Execution

Run the scripts from the project root directory.

### 1. Extract raw datasets

```bash
python -m crm_lifecycle_etl.src.run_extract
```

### 2. Deduplicate leads and map child records

```bash
python -m crm_lifecycle_etl.src.deduplicate
python -m crm_lifecycle_etl.src.quarantine_orphans
```

### 3. Clean and normalize activities and datasets

```bash
python -m crm_lifecycle_etl.src.clean_activities
python -m crm_lifecycle_etl.src.normalize_datasets
python -m crm_lifecycle_etl.src.check_future_activities
```

### 4. Calculate lead scores

```bash
python -m crm_lifecycle_etl.src.lead_scoring
```

### 5. Assign lifecycle stages and teams

```bash
python -m crm_lifecycle_etl.src.lifecycle_routing
python -m crm_lifecycle_etl.src.validate_routing
```

### 6. Load SQLite warehouse

```bash
python -m crm_lifecycle_etl.src.load_warehouse
```

### 7. Execute SQL analytics

```bash
python -m crm_lifecycle_etl.src.run_analytics
```

## Lead Scoring

Lead scores are calculated using weighted customer activities:

| Activity | Weight |
|---|---:|
| Web visit | 1 |
| Email open | 2 |
| Form submission | 5 |
| Call | 4 |
| Meeting | 6 |
| Demo request | 8 |

Reference date: 16 November 2026.

## Lifecycle Routing

Each lead is assigned exactly one lifecycle stage, team, priority, and routing reason.

Routing considers urgent support tickets, upcoming renewals, existing orders, active opportunities, and lead status.

See `lifecycle_design.md` and `docs/decisions.md` for the complete rules and assumptions.

## Warehouse

The SQLite database is stored at:

`warehouse/crm_warehouse.db`

It contains:

- leads
- activities
- opportunities
- orders
- tickets
- lifecycle_assignments

## Analytics

The SQL analytics cover:

1. Leads by lifecycle stage.
2. Team workload by priority.
3. Customer lifetime value for upcoming renewals.
4. Lead-source revenue share.
5. High-severity open and escalated tickets ranked by customer value.

## Testing

Run the cleaning tests:

```bash
python -m pytest crm_lifecycle_etl/tests/test_cleaning.py -v
```

Run routing validation:

```bash
python -m crm_lifecycle_etl.src.validate_routing
```

## Audit and Quarantine Outputs

Important audit files include:

- `duplicate_leads_audit.csv`
- `activity_duplicates_audit.csv`
- `activity_conflicts_quarantine.csv`
- `quarantine_orphan_records.csv`
- `future_activity_audit.csv`

These files help maintain traceability and explain how exceptional records were handled.

## Reference Date

The assignment uses 16 November 2026 as the fixed reference date for scoring and renewal calculations.
