-- Smart Building Service Management System (SBSM)
-- 12 Analytical SQL Queries (SQLite 3 Compatible)
-- Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)
-- Canonical KPI Rule (RULE-08):
--   Open Requests   = status IN ('Open', 'Assigned', 'In Progress', 'On Hold')
--   Closed Requests = status IN ('Resolved', 'Closed')

-- 1. Total Ticket Count
SELECT COUNT(*) AS total_tickets
FROM MaintenanceRequests;

-- 2. Open vs. Closed Requests
SELECT
    CASE
        WHEN status IN ('Open', 'Assigned', 'In Progress', 'On Hold') THEN 'Open'
        ELSE 'Closed'
    END AS ticket_group,
    COUNT(*) AS ticket_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM MaintenanceRequests), 2) AS pct_share
FROM MaintenanceRequests
GROUP BY ticket_group
ORDER BY ticket_count DESC;

-- 3. SLA Compliance by Priority (Completed Requests)
SELECT
    mr.priority,
    sr.resolution_sla_hours AS target_sla_hours,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END) AS evaluated_closed_tickets,
    SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN mr.sla_met = 0 THEN 1 ELSE 0 END) AS sla_breached_count,
    ROUND(
        100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM MaintenanceRequests mr
JOIN SLARules sr ON mr.priority = sr.priority
GROUP BY mr.priority, sr.resolution_sla_hours
ORDER BY CASE mr.priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;

-- 4. Average Assignment Time (in Hours) Overall and by Priority
SELECT
    priority,
    COUNT(*) AS assigned_tickets,
    ROUND(AVG((julianday(assigned_at) - julianday(created_at)) * 24.0), 2) AS avg_assignment_hours,
    ROUND(MIN((julianday(assigned_at) - julianday(created_at)) * 24.0), 2) AS min_assignment_hours,
    ROUND(MAX((julianday(assigned_at) - julianday(created_at)) * 24.0), 2) AS max_assignment_hours
FROM MaintenanceRequests
WHERE assigned_at IS NOT NULL
GROUP BY priority
UNION ALL
SELECT
    'OVERALL' AS priority,
    COUNT(*) AS assigned_tickets,
    ROUND(AVG((julianday(assigned_at) - julianday(created_at)) * 24.0), 2),
    ROUND(MIN((julianday(assigned_at) - julianday(created_at)) * 24.0), 2),
    ROUND(MAX((julianday(assigned_at) - julianday(created_at)) * 24.0), 2)
FROM MaintenanceRequests
WHERE assigned_at IS NOT NULL;

-- 5. Average Resolution Time (in Hours) Overall and by Priority
SELECT
    priority,
    COUNT(*) AS resolved_tickets,
    ROUND(AVG((julianday(resolved_at) - julianday(created_at)) * 24.0), 2) AS avg_resolution_hours,
    ROUND(MIN((julianday(resolved_at) - julianday(created_at)) * 24.0), 2) AS min_resolution_hours,
    ROUND(MAX((julianday(resolved_at) - julianday(created_at)) * 24.0), 2) AS max_resolution_hours
FROM MaintenanceRequests
WHERE resolved_at IS NOT NULL
GROUP BY priority
UNION ALL
SELECT
    'OVERALL' AS priority,
    COUNT(*) AS resolved_tickets,
    ROUND(AVG((julianday(resolved_at) - julianday(created_at)) * 24.0), 2),
    ROUND(MIN((julianday(resolved_at) - julianday(created_at)) * 24.0), 2),
    ROUND(MAX((julianday(resolved_at) - julianday(created_at)) * 24.0), 2)
FROM MaintenanceRequests
WHERE resolved_at IS NOT NULL;

-- 6. Building-wise Maintenance Volume & Open Backlog
SELECT
    b.building_id,
    b.building_name,
    COUNT(mr.request_id) AS total_requests,
    SUM(CASE WHEN mr.status IN ('Open', 'Assigned', 'In Progress', 'On Hold') THEN 1 ELSE 0 END) AS open_requests,
    SUM(CASE WHEN mr.status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS closed_requests,
    ROUND(
        100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM Buildings b
LEFT JOIN MaintenanceRequests mr ON b.building_id = mr.building_id
GROUP BY b.building_id, b.building_name
ORDER BY total_requests DESC;

-- 7. Category-wise Maintenance Volume & Avg Resolution Hours
SELECT
    c.category_id,
    c.category_name,
    COUNT(mr.request_id) AS total_requests,
    ROUND(100.0 * COUNT(mr.request_id) / (SELECT COUNT(*) FROM MaintenanceRequests), 2) AS pct_of_total,
    SUM(CASE WHEN mr.status IN ('Open', 'Assigned', 'In Progress', 'On Hold') THEN 1 ELSE 0 END) AS open_requests,
    ROUND(AVG(CASE WHEN mr.resolved_at IS NOT NULL THEN (julianday(mr.resolved_at) - julianday(mr.created_at)) * 24.0 END), 2) AS avg_resolution_hours
FROM IssueCategories c
LEFT JOIN MaintenanceRequests mr ON c.category_id = mr.category_id
GROUP BY c.category_id, c.category_name
ORDER BY total_requests DESC;

-- 8. Technician Workload & SLA Performance
SELECT
    t.technician_id,
    u.full_name AS technician_name,
    t.specialty,
    COUNT(mr.request_id) AS total_assigned,
    SUM(CASE WHEN mr.status IN ('Assigned', 'In Progress', 'On Hold') THEN 1 ELSE 0 END) AS active_workload,
    SUM(CASE WHEN mr.status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS completed_tickets,
    ROUND(
        100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM Technicians t
JOIN Users u ON t.user_id = u.user_id
LEFT JOIN MaintenanceRequests mr ON t.technician_id = mr.assigned_technician_id
GROUP BY t.technician_id, u.full_name, t.specialty
ORDER BY total_assigned DESC;

-- 9. Overdue Requests (Active Open Requests Past SLA Deadline at Evaluation Snapshot '2026-12-01 23:59:00')
SELECT
    mr.ticket_id,
    b.building_name,
    f.floor_code,
    c.category_name,
    mr.priority,
    mr.status,
    COALESCE(u.full_name, 'UNASSIGNED') AS assigned_technician,
    mr.created_at,
    mr.sla_due_at,
    ROUND((julianday('2026-12-01 23:59:00') - julianday(mr.sla_due_at)) * 24.0, 2) AS hours_overdue
FROM MaintenanceRequests mr
JOIN Buildings b ON mr.building_id = b.building_id
JOIN Floors f ON mr.floor_id = f.floor_id
JOIN IssueCategories c ON mr.category_id = c.category_id
LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
LEFT JOIN Users u ON t.user_id = u.user_id
WHERE mr.status IN ('Open', 'Assigned', 'In Progress', 'On Hold')
  AND '2026-12-01 23:59:00' > mr.sla_due_at
ORDER BY hours_overdue DESC;

-- 10. Monthly Ticket Trends
SELECT
    strftime('%Y-%m', created_at) AS year_month,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS closed_tickets,
    ROUND(
        100.0 * SUM(CASE WHEN sla_met = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN sla_met IS NOT NULL THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct,
    ROUND(AVG(CASE WHEN resolved_at IS NOT NULL THEN (julianday(resolved_at) - julianday(created_at)) * 24.0 END), 2) AS avg_resolution_hours
FROM MaintenanceRequests
GROUP BY strftime('%Y-%m', created_at)
ORDER BY year_month ASC;

-- 11. Critical Backlog (Active Critical Priority Tickets)
SELECT
    mr.ticket_id,
    b.building_name,
    f.floor_code,
    c.category_name,
    mr.status,
    COALESCE(u.full_name, 'UNASSIGNED') AS assigned_technician,
    mr.created_at,
    mr.sla_due_at,
    CASE WHEN '2026-12-01 23:59:00' > mr.sla_due_at THEN 'OVERDUE' ELSE 'Within SLA' END AS sla_state
FROM MaintenanceRequests mr
JOIN Buildings b ON mr.building_id = b.building_id
JOIN Floors f ON mr.floor_id = f.floor_id
JOIN IssueCategories c ON mr.category_id = c.category_id
LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
LEFT JOIN Users u ON t.user_id = u.user_id
WHERE mr.priority = 'Critical'
  AND mr.status IN ('Open', 'Assigned', 'In Progress', 'On Hold')
ORDER BY mr.created_at ASC;

-- 12. Requests with Missing Assignment Information
SELECT
    mr.ticket_id,
    b.building_name,
    f.floor_code,
    c.category_name,
    mr.priority,
    mr.status,
    mr.created_at,
    mr.sla_due_at
FROM MaintenanceRequests mr
JOIN Buildings b ON mr.building_id = b.building_id
JOIN Floors f ON mr.floor_id = f.floor_id
JOIN IssueCategories c ON mr.category_id = c.category_id
WHERE mr.assigned_technician_id IS NULL
   OR mr.assigned_at IS NULL
ORDER BY mr.created_at ASC;
