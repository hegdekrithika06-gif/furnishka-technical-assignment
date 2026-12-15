
-- 1. Number of leads in each lifecycle stage
SELECT
    lifecycle_stage,
    COUNT(*) AS total_leads
FROM lifecycle_assignments
GROUP BY lifecycle_stage
ORDER BY total_leads DESC;


-- 2. Workload per team and priority
SELECT
    assigned_team,
    priority,
    COUNT(*) AS assigned_leads
FROM lifecycle_assignments
GROUP BY assigned_team, priority
ORDER BY assigned_team, priority;



-- 3. Customer lifetime value for customers with renewals
-- Reference date: 2026-11-16
-- Renewal window: next 90 days

WITH renewal_customers AS (
    SELECT DISTINCT lead_id
    FROM orders
    WHERE contract_end_date >= '2026-11-16'
      AND contract_end_date <= date('2026-11-16', '+90 days')
)

SELECT
    l.lead_id,
    l.first_name || ' ' || l.last_name AS customer_name,
    SUM(CAST(o.amount AS REAL)) AS lifetime_value,
    MIN(
        CASE
            WHEN o.contract_end_date >= '2026-11-16'
             AND o.contract_end_date <= date('2026-11-16', '+90 days')
            THEN o.contract_end_date
        END
    ) AS next_contract_end_date
FROM renewal_customers r
JOIN leads l ON r.lead_id = l.lead_id
JOIN orders o ON l.lead_id = o.lead_id
GROUP BY l.lead_id, l.first_name, l.last_name
ORDER BY lifetime_value DESC;




-- 4. Best-performing lead sources based on Closed Won revenue
SELECT
    l.source,
    COUNT(DISTINCT o.opp_id) AS won_opportunities,
    SUM(CAST(o.amount AS REAL)) AS won_revenue,
    ROUND(
        100.0 * SUM(CAST(o.amount AS REAL)) /
        NULLIF(
            (
                SELECT SUM(CAST(amount AS REAL))
                FROM opportunities
                WHERE stage = 'Closed Won'
            ),
            0
        ),
        2
    ) AS revenue_share_percentage
FROM leads l
JOIN opportunities o
    ON l.lead_id = o.lead_id
WHERE o.stage = 'Closed Won'
GROUP BY l.source
ORDER BY won_revenue DESC;



-- 5. High-severity open or escalated tickets ranked by customer value
SELECT
    t.ticket_id,
    t.lead_id,
    l.first_name || ' ' || l.last_name AS customer_name,
    t.severity,
    t.status,
    SUM(CAST(o.amount AS REAL)) AS customer_lifetime_value
FROM tickets t
JOIN leads l
    ON t.lead_id = l.lead_id
LEFT JOIN orders o
    ON t.lead_id = o.lead_id
WHERE t.severity = 'High'
  AND t.status IN ('Open', 'Escalated')
GROUP BY
    t.ticket_id,
    t.lead_id,
    l.first_name,
    l.last_name,
    t.severity,
    t.status
ORDER BY customer_lifetime_value DESC;
