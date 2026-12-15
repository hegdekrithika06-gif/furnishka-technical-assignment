# CRM Lifecycle ETL â€“ Analytics Results

**Reference Date:** 16 November 2026
**Database:** SQLite (`crm_warehouse.db`)

## 1. Lead Count by Lifecycle Stage

| Lifecycle Stage | Total Leads |
|---|---:|
| New Lead | 98 |
| Customer | 46 |
| Qualified | 26 |
| Opportunity | 23 |
| Nurture | 22 |
| Inactive | 18 |
| Renewal | 9 |
| Service | 7 |
| **Total** | **249** |

## 2. Workload by Team and Priority

| Team | Priority | Assigned Leads |
|---|---|---:|
| Account Management | P2 | 46 |
| Marketing | P3 | 120 |
| Re-engagement | P4 | 18 |
| Renewals | P1 | 9 |
| Sales | P2 | 49 |
| Support | P1 | 7 |

## 3. Customers with Contracts Ending Within 90 Days

The analysis identified **12 customers** with contracts ending within the renewal window.

| Customer | Lifetime Value | Next Contract End |
|---|---:|---|
| Lucas Khan | 120000 | 2026-12-25 |
| Aarav Silva | 60000 | 2027-01-04 |
| Chloe Kapoor | 60000 | 2027-01-03 |
| Emma Singh | 60000 | 2026-12-15 |
| Nina Mehta | 60000 | 2026-11-28 |
| Kabir Patel | 12000 | 2026-11-23 |
| Omar Singh | 12000 | 2026-11-23 |
| Hana Sharma | 12000 | 2026-11-24 |
| Lucas Silva | 12000 | 2026-12-26 |
| Zara Smith | 5000 | 2026-11-22 |
| Dev Patel | 5000 | 2026-12-21 |
| Omar Rossi | 5000 | 2026-11-27 |

## 4. Best Lead Source by Closed Won Revenue

| Lead Source | Won Opportunities | Won Revenue | Revenue Share |
|---|---:|---:|---:|
| Paid Search | 12 | 622000 | 23.24% |
| Referral | 8 | 418000 | 15.62% |
| Outbound | 8 | 413000 | 15.43% |
| Website | 9 | 406000 | 15.17% |
| Trade Show | 8 | 305000 | 11.40% |
| Webinar | 9 | 262000 | 9.79% |
| Partner | 8 | 250000 | 9.34% |

**Finding:** Paid Search is the highest-performing source by Closed Won revenue, contributing 23.24%.

## 5. High-Severity Open and Escalated Tickets

| Ticket ID | Customer | Severity | Status | Customer Lifetime Value |
|---|---|---|---|---:|
| T00042 | Isha Kapoor | High | Open | 120000 |
| T00053 | Emma Singh | High | Escalated | 60000 |
| T00065 | Nina Mehta | High | Open | 60000 |
| T00079 | Hana Khan | High | Escalated | 24000 |
| T00049 | Rohan Brown | High | Escalated | 12000 |
| T00017 | Kabir Roy | High | Open | 5000 |
| T00044 | Dev Patel | High | Open | 5000 |

**Finding:** Seven high-severity open or escalated tickets were identified and ranked by customer lifetime value.

## Execution Summary

- Total leads processed: 249
- Lifecycle stages: 8
- Analytics queries executed: 5
- All five analytics queries completed successfully.
- Database: SQLite
