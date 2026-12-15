# CRM Lifecycle ETL – Design Document

## 1. Project Overview

The CRM Lifecycle ETL pipeline processes raw CRM data, cleans and validates records, removes duplicates, calculates lead engagement scores, assigns lifecycle stages and teams, and loads the processed data into a SQLite warehouse for analytics.

The pipeline is designed to be repeatable, auditable, and suitable for scheduled execution.

## 2. Architecture

The pipeline follows these stages:

1. **Extract:** Read leads, activities, opportunities, orders, and tickets from CSV files.
2. **Clean:** Normalize email addresses, phone numbers, dates, amounts, and text fields.
3. **Deduplicate:** Identify duplicate leads using normalized email addresses and retain the earliest valid lead record.
4. **Map records:** Remap child records to their canonical lead IDs.
5. **Validate:** Identify invalid references and quarantine orphan records with reasons.
6. **Activity processing:** Remove exact duplicate activities, audit duplicates, and quarantine conflicting records.
7. **Normalize:** Standardize activity types, opportunity stages, ticket statuses, severities, dates, and amounts.
8. **Score leads:** Calculate engagement scores using activity-based weights.
9. **Route leads:** Assign each lead exactly one lifecycle stage, team, priority, and routing reason.
10. **Load warehouse:** Store processed datasets in SQLite.
11. **Analytics:** Execute SQL queries for lifecycle reporting and business insights.

## 3. Data Sources

The pipeline processes five input datasets:

| Dataset | Description |
|---|---|
| Leads | Customer and prospect information |
| Activities | Customer engagement history |
| Opportunities | Sales opportunities and deal values |
| Orders | Customer purchases and contract details |
| Tickets | Customer support issues |

The processed datasets and audit files are stored under `data/processed/`.

## 4. Data Cleaning and Validation

The pipeline applies the following rules:

- Email addresses are trimmed and converted to lowercase.
- Invalid or missing email addresses are identified.
- Phone numbers are normalized by removing non-numeric characters.
- Dates are converted into ISO format (`YYYY-MM-DD`).
- Currency symbols and thousands separators are removed from amounts.
- Negative or invalid amounts are rejected.
- Text values such as stages, activity types, statuses, and severities are standardized.
- Child records with unknown lead IDs are quarantined rather than silently discarded.
- Future-dated activities are retained in an audit file and excluded from lead scoring.

## 5. Deduplication Strategy

Leads are deduplicated using normalized email addresses.

When multiple records share the same valid email address, the earliest created lead is retained as the canonical record.

All child records are mapped to the canonical lead ID.

Duplicate records are preserved in an audit file for traceability.

Exact duplicate activities are removed. Conflicting duplicate activity IDs are quarantined for review.

## 6. Lead Scoring

Lead engagement is calculated using activity-based weights.

| Activity | Score |
|---|---:|
| Web visit | 1 |
| Email open | 2 |
| Form submission | 5 |
| Call | 4 |
| Meeting | 6 |
| Demo request | 8 |

The total lead score is the sum of the weights of all eligible activities associated with that lead.

Only activities dated on or before the reference date are considered.

Reference date: **16 November 2026**.

These weights are configurable business assumptions and can be adjusted as engagement patterns change.

## 7. Lifecycle Routing Rules

Each lead receives exactly one lifecycle stage and one assigned team.

Rules are evaluated in priority order. The first matching rule determines the assignment.

| Priority | Condition | Lifecycle Stage | Assigned Team |
|---|---|---|---|
| P1 | High-severity open or escalated support ticket | Service | Support |
| P1 | Contract ending within 90 days | Renewal | Renewals |
| P2 | At least one order exists | Customer | Account Management |
| P2 | Active sales opportunity exists | Opportunity | Sales |
| P2 | Lead status is Qualified | Qualified | Sales |
| P3 | Lead status is Working | Nurture | Marketing |
| P3 | Lead status is New | New Lead | Marketing |
| P4 | Lead status is Lost or Disqualified, or no earlier rule matches | Inactive | Re-engagement |

The routing rules ensure that urgent support and renewal requirements take precedence over general customer or prospect handling.

Each assignment includes a human-readable routing reason.

## 8. SQLite Warehouse

The pipeline loads the following tables into `warehouse/crm_warehouse.db`:

- `leads`
- `activities`
- `opportunities`
- `orders`
- `tickets`
- `lifecycle_assignments`

Tables are replaced during each warehouse load to prevent duplicate rows when the loading script is executed again.

Indexes are created on lead ID columns to improve join performance.

## 9. Analytics

The SQL analytics layer provides:

1. Lead counts by lifecycle stage.
2. Team workload by priority.
3. Customer lifetime value for customers with contracts ending within the next 90 days.
4. Lead-source performance based on Closed Won revenue share.
5. High-severity open or escalated tickets ranked by customer lifetime value.

## 10. Reliability and Auditability

The pipeline uses separate processing outputs and audit files to preserve traceability.

Important audit outputs include:

- `duplicate_leads_audit.csv`
- `activity_duplicates_audit.csv`
- `activity_conflicts_quarantine.csv`
- `quarantine_orphan_records.csv`
- `future_activity_audit.csv`

The scripts can be rerun using the same input files without appending duplicate records to the processed outputs or SQLite tables.

For production scheduling, the pipeline can be executed as a nightly job. Row counts, rejected records, processing failures, and unexpected changes should be monitored to detect bad runs.

## 11. Future Improvements

- Add structured application logging and run IDs.
- Add automated data-quality thresholds and failure alerts.
- Store routing rule versions to preserve historical decisions.
- Move configurable scoring weights and routing rules into database tables or configuration files.
- Add incremental processing for larger datasets.
- Add automated integration tests for the complete pipeline.
