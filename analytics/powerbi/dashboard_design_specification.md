# Power BI 4-Page Dashboard Design Specification

> **Theme Palette**: Primary Navy `#0F172A`, Accent Blue `#2563EB`, Success Emerald `#10B981`, Warning Amber `#F59E0B`, Danger Red `#DC2626`, Background `#F8FAFC`.  
> **Global Slicers (Top Filter Pane on Pages 1–4)**: `Year-Month`, `Building Name`, `Issue Category`, `Priority`.

---

## Page 1: Executive Overview
**Business Purpose**: Give the Facilities Manager (`Meera Deshmukh`) a 10-second portfolio health check.
- **Top KPI Card Row (5 Cards)**:
  1. `Total Requests` (`1,250`)
  2. `Open Requests` (`110`)
  3. `Closed Requests` (`1,140`)
  4. `SLA Compliance %` (`88.6%` — Target reference line `90%`)
  5. `Average Resolution Time (Hrs)` (`17.55h`)
- **Left Visual (Clustered Column Chart)**: Requests by `dim_buildings[building_name]` split by `ticket_group` (`Open` vs `Closed`).
- **Right Visual (Donut Chart)**: Requests by `status` (`Open`, `Assigned`, `In Progress`, `On Hold`, `Resolved`, `Closed`).
- **Bottom Visual (Line & Clustered Column Chart)**: Monthly `Total Requests` (bars) vs `SLA Compliance %` (line) by `DimDate[Year-Month]`.

---

## Page 2: SLA Performance
**Business Purpose**: Isolate SLA compliance gaps, breach trends, and urgent overdue queues requiring escalation.
- **Top KPI Strip**: `SLA Compliance %` (`88.6%`), `SLA Met Count` (`1,010`), `SLA Breached Count` (`130`), `Critical & High Overdue Active` (`41`).
- **Top-Left Visual (Clustered Bar Chart)**: `SLA Compliance %` by `priority` (`Critical` `80.95%`, `High` `87.90%`, `Medium` `89.50%`, `Low` `92.79%`) with constant `90%` target line.
- **Top-Right Visual (Stacked Area / Line Chart)**: `SLA Breached Count` over time (`DimDate[Year-Month]`) stacked by `priority`.
- **Bottom Visual (Detailed Escalation Table)**: Filtered to `ticket_group = "Open"`, `is_overdue = 1`, `priority IN ("Critical", "High")`.
  - Columns: `ticket_id`, `building_name`, `floor_code`, `category_name`, `priority`, `status`, `assigned_technician`, `sla_due_timestamp`, `BacklogAgingDays`.
  - Conditional formatting: Red pill background on `priority = "Critical"`.

---

## Page 3: Operational Analysis
**Business Purpose**: Identify workload imbalances across technicians, high-maintenance buildings, and aging backlogs.
- **Top-Left Visual (Clustered Bar Chart)**: `Total Requests` and `Open Requests` by `dim_buildings[building_name]`.
- **Top-Right Visual (Horizontal Bar Chart)**: `Total Requests` by `dim_categories[category_name]` (`HVAC` #1 at `278`).
- **Bottom-Left Visual (Clustered Bar Chart / Matrix)**: `Technician Workload` — `assigned_technician` vs `Open Requests` (Active Queue), `Closed Requests`, and `SLA Compliance %` (Conditional Color Scale on Active Queue highlighting `Vikram Rao` at `28` and `Ramesh Patel` at `21`).
- **Bottom-Right Visual (Column Chart)**: `Backlog Aging` — `Open Requests` grouped by `BacklogAgingBucket` (`0-1 Days`, `2-3 Days`, `4-7 Days`, `8+ Days`).

---

## Page 4: Trend Analysis
**Business Purpose**: Support preventive maintenance planning and staffing decisions using 12-month historical patterns.
- **Top Visual (Line Chart)**: Monthly Ticket Volume (`Total Requests`) by `DimDate[Year-Month]` with legend by top categories (`HVAC`, `Lighting`, `Electrical`, `Plumbing`) showing seasonal summer peak (`Jul–Sep`).
- **Bottom-Left Visual (Line Chart)**: `Average Resolution Time (Hrs)` trend by `DimDate[Year-Month]` with target line at `18.0 hrs`.
- **Bottom-Right Visual (Matrix / Decomposition Tree)**: Recurring maintenance categories by Building (`dim_buildings[building_name]` rows x `dim_categories[category_name]` columns, values = `Total Requests` & `Recurring Category Share %`, with heatmap background).
