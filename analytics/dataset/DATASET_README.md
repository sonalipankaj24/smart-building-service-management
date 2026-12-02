# Synthetic Maintenance Dataset Documentation

> **Disclaimer**: All 1,250 records in `maintenance_requests_synthetic.csv` and `application/database/sbsm.db` are **100% synthetic** and generated deterministically via `application/database/seed_database.py` (`seed=20261201`). They do not represent real buildings, employees, or operational records.

## Exported Files
1. `maintenance_requests_synthetic.csv` — 1,250 denormalized service request rows (`2025-12-01` to `2026-12-01`).
2. `dim_buildings.csv` — 4 buildings (`BLD-01`–`BLD-04`).
3. `dim_categories.csv` — 7 issue categories (`CAT-01`–`CAT-07`).
4. `dim_technicians.csv` — 6 technicians (`TECH-01`–`TECH-06`).
5. `dim_sla_rules.csv` — 4 priority SLA thresholds (`Critical`, `High`, `Medium`, `Low`).

## Key Field Definitions (`RULE-08` Consistency)
- `ticket_group`: `'Open'` for statuses (`Open`, `Assigned`, `In Progress`, `On Hold`), `'Closed'` for (`Resolved`, `Closed`).
- `sla_compliance`: `'Met'` or `'Breached'` for completed tickets; `'Active Within SLA'` or `'Breached (Active)'` for open tickets evaluated at `2026-12-01 23:59:00`.
- `is_overdue`: `1` when active past `sla_due_timestamp` OR completed with `sla_met_flag = 0`.
- `assignment_time_hours`: `(assignment_timestamp - submission_timestamp)` in hours (blank when `status = 'Open'`).
- `resolution_time_hours`: `(resolution_timestamp - submission_timestamp)` in hours (blank when active).
