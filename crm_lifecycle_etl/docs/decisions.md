# CRM Lifecycle ETL – Technical Decisions

## 1. Lead Deduplication

**Decision:** Use normalized email addresses as the primary identifier for duplicate leads.

**Reason:** Email is the person identifier specified in the data dictionary. Normalizing email addresses by trimming whitespace and converting them to lowercase helps identify duplicates reliably.

**Approach:** When multiple leads have the same valid email, retain the earliest created record as the canonical lead. Remap related activities, opportunities, orders, and tickets to that lead ID.

## 2. Invalid Data Handling

**Decision:** Do not silently discard invalid records.

**Reason:** Invalid data should remain traceable for investigation and correction.

**Approach:** Records with unknown lead references are written to a quarantine file with their source table, record ID, and rejection reason. Invalid email and phone values are normalized to missing values.

## 3. Activity Deduplication

**Decision:** Remove exact duplicate activities and separately identify conflicting duplicate activity IDs.

**Reason:** Exact duplicates can inflate engagement scores, while conflicting records require investigation.

**Approach:** Exact duplicates are removed and audited. Conflicting duplicate records are written to a separate quarantine file.

## 4. Future-Dated Activities

**Decision:** Exclude activities occurring after 16 November 2026 from lead scoring.

**Reason:** Future activities should not influence current engagement calculations.

**Approach:** Preserve future-dated activities in `future_activity_audit.csv` and use only eligible activities for scoring.

## 5. Lead Scoring Weights

**Decision:** Use weighted activity-based scoring.

| Activity | Weight |
|---|---:|
| Web visit | 1 |
| Email open | 2 |
| Form submission | 5 |
| Call | 4 |
| Meeting | 6 |
| Demo request | 8 |

**Reason:** Activities that indicate stronger buying intent receive higher weights. A demo request receives the highest score because it generally indicates stronger interest than a passive web visit.

**Assumption:** These are initial business-defined weights, not statistically trained values. They can be tuned using historical conversion data.

## 6. Lifecycle Routing Priority

**Decision:** Apply routing rules in a fixed priority order, with the first matching rule determining the assignment.

**Reason:** Urgent customer support and upcoming renewals should receive attention before general sales and marketing activities.

**Priority approach:**

1. High-severity open or escalated ticket → Support, P1.
2. Contract ending within 90 days → Renewals, P1.
3. Existing customer with at least one order → Account Management, P2.
4. Active opportunity → Sales, P2.
5. Qualified lead → Sales, P2.
6. Working lead → Marketing, P3.
7. New lead → Marketing, P3.
8. Lost, Disqualified, or unmatched lead → Re-engagement, P4.

## 7. Customer Identification

**Decision:** Treat a lead with at least one valid order as a customer.

**Reason:** An order provides stronger evidence of an actual customer relationship than a lead status alone.

**Approach:** Use the orders dataset to identify customers for lifecycle routing and customer value calculations.

## 8. Renewal Window

**Decision:** Use a 90-day renewal window from the fixed reference date of 16 November 2026.

**Reason:** A consistent reference date makes results reproducible and avoids dependence on the machine's current date.

**Approach:** Identify customers with contract end dates between 16 November 2026 and 14 February 2027, inclusive.

## 9. Analytics Definitions

- Lifecycle distribution counts assigned leads by lifecycle stage.
- Team workload counts assignments by team and priority.
- Customer lifetime value is calculated as the sum of all valid order amounts for customers with an upcoming renewal.
- Lead-source performance is measured using Closed Won opportunity revenue share.
- High-severity ticket ranking includes tickets with High severity and Open or Escalated status, ranked by customer lifetime value.

## 10. Warehouse Design

**Decision:** Use SQLite for the analytical warehouse.

**Reason:** SQLite is lightweight, requires no separate database server, and is suitable for this assignment's dataset size.

**Approach:** Load processed CSV datasets into relational tables. Replace existing tables during a warehouse reload to make repeated runs idempotent at the table-loading stage.

## 11. Historical Rule Changes

**Decision:** Treat scoring weights and routing rules as versionable business configuration.

**Reason:** Changes to business rules should not silently rewrite historical assignments or scores.

**Future production approach:** Store rule versions and execution timestamps with each pipeline run so historical results can be reproduced and compared.

## 12. Known Limitations

- Invalid email addresses cannot reliably be used for email-based deduplication.
- The scoring weights are assumptions and need validation against actual conversion outcomes.
- The current pipeline performs full dataset processing rather than incremental loading.
- Routing rules are implemented in Python and require code changes to modify them.
- Production monitoring, alerting, and historical rule-version storage are recommended future enhancements.
