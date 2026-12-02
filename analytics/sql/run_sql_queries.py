"""
Executes all 12 analytical SQL queries on sbsm.db and generates a structured JSON summary + Markdown report.
"""

import json
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_DIR / "application" / "database" / "sbsm.db"
SQL_PATH = ROOT_DIR / "analytics" / "sql" / "sbsm_analytics_queries.sql"
JSON_OUT = ROOT_DIR / "analytics" / "sql" / "sql_results_summary.json"

QUERIES = [
    ("Q01_Total_Ticket_Count", "Total ticket count",
     "SELECT COUNT(*) AS total_tickets FROM MaintenanceRequests;"),
    ("Q02_Open_vs_Closed", "Open versus closed requests",
     """SELECT CASE WHEN status IN ('Open', 'Assigned', 'In Progress', 'On Hold') THEN 'Open' ELSE 'Closed' END AS ticket_group,
        COUNT(*) AS ticket_count,
        ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM MaintenanceRequests), 2) AS pct_share
        FROM MaintenanceRequests GROUP BY ticket_group ORDER BY ticket_count DESC;"""),
    ("Q03_SLA_Compliance_By_Priority", "SLA compliance by priority",
     """SELECT mr.priority, sr.resolution_sla_hours AS target_sla_hours, COUNT(*) AS total_tickets,
        SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END) AS evaluated_closed_tickets,
        SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) AS sla_met_count,
        SUM(CASE WHEN mr.sla_met = 0 THEN 1 ELSE 0 END) AS sla_breached_count,
        ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
        FROM MaintenanceRequests mr JOIN SLARules sr ON mr.priority = sr.priority
        GROUP BY mr.priority, sr.resolution_sla_hours
        ORDER BY CASE mr.priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;"""),
    ("Q04_Average_Assignment_Time", "Average assignment time (hours)",
     """SELECT priority, COUNT(*) AS assigned_tickets,
        ROUND(AVG((julianday(assigned_at) - julianday(created_at)) * 24.0), 2) AS avg_assignment_hours
        FROM MaintenanceRequests WHERE assigned_at IS NOT NULL GROUP BY priority
        UNION ALL
        SELECT 'OVERALL', COUNT(*), ROUND(AVG((julianday(assigned_at) - julianday(created_at)) * 24.0), 2)
        FROM MaintenanceRequests WHERE assigned_at IS NOT NULL;"""),
    ("Q05_Average_Resolution_Time", "Average resolution time (hours)",
     """SELECT priority, COUNT(*) AS resolved_tickets,
        ROUND(AVG((julianday(resolved_at) - julianday(created_at)) * 24.0), 2) AS avg_resolution_hours
        FROM MaintenanceRequests WHERE resolved_at IS NOT NULL GROUP BY priority
        UNION ALL
        SELECT 'OVERALL', COUNT(*), ROUND(AVG((julianday(resolved_at) - julianday(created_at)) * 24.0), 2)
        FROM MaintenanceRequests WHERE resolved_at IS NOT NULL;"""),
    ("Q06_Building_Volume", "Building-wise maintenance volume",
     """SELECT b.building_id, b.building_name, COUNT(mr.request_id) AS total_requests,
        SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS open_requests,
        SUM(CASE WHEN mr.status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS closed_requests,
        ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
        FROM Buildings b LEFT JOIN MaintenanceRequests mr ON b.building_id = mr.building_id
        GROUP BY b.building_id, b.building_name ORDER BY total_requests DESC;"""),
    ("Q07_Category_Volume", "Category-wise maintenance volume",
     """SELECT c.category_id, c.category_name, COUNT(mr.request_id) AS total_requests,
        ROUND(100.0 * COUNT(mr.request_id) / (SELECT COUNT(*) FROM MaintenanceRequests), 2) AS pct_of_total,
        SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS open_requests,
        ROUND(AVG(CASE WHEN mr.resolved_at IS NOT NULL THEN (julianday(mr.resolved_at) - julianday(mr.created_at)) * 24.0 END), 2) AS avg_resolution_hours
        FROM IssueCategories c LEFT JOIN MaintenanceRequests mr ON c.category_id = mr.category_id
        GROUP BY c.category_id, c.category_name ORDER BY total_requests DESC;"""),
    ("Q08_Technician_Workload", "Technician workload",
     """SELECT t.technician_id, u.full_name AS technician_name, t.specialty, COUNT(mr.request_id) AS total_assigned,
        SUM(CASE WHEN mr.status IN ('Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS active_workload,
        SUM(CASE WHEN mr.status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS completed_tickets,
        ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
        FROM Technicians t JOIN Users u ON t.user_id = u.user_id
        LEFT JOIN MaintenanceRequests mr ON t.technician_id = mr.assigned_technician_id
        GROUP BY t.technician_id, u.full_name, t.specialty ORDER BY total_assigned DESC;"""),
    ("Q09_Overdue_Requests", "Overdue active requests at 2026-12-01 23:59:00",
     """SELECT mr.ticket_id, b.building_name, f.floor_code, c.category_name, mr.priority, mr.status,
        COALESCE(u.full_name, 'UNASSIGNED') AS assigned_technician, mr.sla_due_at,
        ROUND((julianday('2026-12-01 23:59:00') - julianday(mr.sla_due_at)) * 24.0, 2) AS hours_overdue
        FROM MaintenanceRequests mr
        JOIN Buildings b ON mr.building_id = b.building_id
        JOIN Floors f ON mr.floor_id = f.floor_id
        JOIN IssueCategories c ON mr.category_id = c.category_id
        LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
        LEFT JOIN Users u ON t.user_id = u.user_id
        WHERE mr.status IN ('Open','Assigned','In Progress','On Hold') AND '2026-12-01 23:59:00' > mr.sla_due_at
        ORDER BY hours_overdue DESC;"""),
    ("Q10_Monthly_Trends", "Monthly ticket trends",
     """SELECT strftime('%Y-%m', created_at) AS year_month, COUNT(*) AS total_tickets,
        SUM(CASE WHEN status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS closed_tickets,
        ROUND(100.0 * SUM(CASE WHEN sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct,
        ROUND(AVG(CASE WHEN resolved_at IS NOT NULL THEN (julianday(resolved_at) - julianday(created_at)) * 24.0 END), 2) AS avg_resolution_hours
        FROM MaintenanceRequests GROUP BY strftime('%Y-%m', created_at) ORDER BY year_month ASC;"""),
    ("Q11_Critical_Backlog", "Critical backlog",
     """SELECT mr.ticket_id, b.building_name, f.floor_code, c.category_name, mr.status,
        COALESCE(u.full_name, 'UNASSIGNED') AS assigned_technician, mr.created_at, mr.sla_due_at,
        CASE WHEN '2026-12-01 23:59:00' > mr.sla_due_at THEN 'OVERDUE' ELSE 'Within SLA' END AS sla_state
        FROM MaintenanceRequests mr
        JOIN Buildings b ON mr.building_id = b.building_id
        JOIN Floors f ON mr.floor_id = f.floor_id
        JOIN IssueCategories c ON mr.category_id = c.category_id
        LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
        LEFT JOIN Users u ON t.user_id = u.user_id
        WHERE mr.priority = 'Critical' AND mr.status IN ('Open','Assigned','In Progress','On Hold')
        ORDER BY mr.created_at ASC;"""),
    ("Q12_Missing_Assignment", "Requests with missing assignment information",
     """SELECT mr.ticket_id, b.building_name, f.floor_code, c.category_name, mr.priority, mr.status, mr.created_at, mr.sla_due_at
        FROM MaintenanceRequests mr
        JOIN Buildings b ON mr.building_id = b.building_id
        JOIN Floors f ON mr.floor_id = f.floor_id
        JOIN IssueCategories c ON mr.category_id = c.category_id
        WHERE mr.assigned_technician_id IS NULL OR mr.assigned_at IS NULL
        ORDER BY mr.created_at ASC;"""),
]


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    results = {}
    for key, title, sql in QUERIES:
        rows = [dict(r) for r in conn.execute(sql).fetchall()]
        results[key] = {"title": title, "row_count": len(rows), "rows": rows}
        print(f"=== {key}: {title} ({len(rows)} rows) ===")
        for r in rows[:5]:
            print("  ", r)
        if len(rows) > 5:
            print(f"   ... ({len(rows) - 5} more rows)")
    conn.close()
    JSON_OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved full SQL results to {JSON_OUT}")


if __name__ == "__main__":
    main()
