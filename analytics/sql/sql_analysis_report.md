# SQL Analytics Report — Smart Building Service Management System

> **Source Database**: `application/database/sbsm.db` (1,250 synthetic maintenance requests, `2025-12-01` to `2026-12-01`)  
> **Query File**: [sbsm_analytics_queries.sql](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/analytics/sql/sbsm_analytics_queries.sql)  
> **Disclaimer**: All figures below are derived strictly from executing the 12 queries on the synthetic portfolio dataset.

---

## Query 1: Total Ticket Count
- **Business Question**: How many total maintenance requests have been captured across all four buildings?
- **SQL Logic**: `COUNT(*)` over `MaintenanceRequests`.
- **Observed Result**: **1,250** total tickets.

## Query 2: Open vs. Closed Requests
- **Business Question**: What proportion of total demand is actively open backlog versus completed work?
- **SQL Logic**: Groups `Open`, `Assigned`, `In Progress`, `On Hold` as `'Open'`, and `Resolved`, `Closed` as `'Closed'` (`RULE-08`).
- **Observed Result**:
  - **Closed**: `1,140` (`91.20%`)
  - **Open**: `110` (`8.80%`)

## Query 3: SLA Compliance by Priority
- **Business Question**: Which priority tiers meet or miss their contractual/operational SLA turnaround targets?
- **SQL Logic**: Joins `MaintenanceRequests` with `SLARules` and computes `SUM(sla_met=1) / COUNT(sla_met IS NOT NULL)`.
- **Observed Result**:
  | Priority | SLA Target (Hrs) | Total Tickets | Evaluated Closed | SLA Met | Breached | SLA Compliance % |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
  | Critical | 4h | 156 | 147 | 119 | 28 | **80.95%** |
  | High | 12h | 354 | 314 | 276 | 38 | **87.90%** |
  | Medium | 24h | 498 | 457 | 409 | 48 | **89.50%** |
  | Low | 72h | 242 | 222 | 206 | 16 | **92.79%** |
  | **Overall Closed** | — | **1,250** | **1,140** | **1,010** | **130** | **88.60%** |
- **BA Insight**: `Critical` tickets show the lowest compliance (`80.95%`), highlighting the need for faster dispatch and spare-part readiness for urgent electrical/HVAC faults.

## Query 4: Average Assignment Time
- **Business Question**: How long does it take the Facilities Coordinator to assign a technician after submission?
- **SQL Logic**: `AVG((julianday(assigned_at) - julianday(created_at)) * 24.0)` where `assigned_at IS NOT NULL`.
- **Observed Result**: Overall **2.61 hours** across 1,235 assigned tickets (`Critical`: `0.78h`, `High`: `1.44h`, `Medium`: `2.67h`, `Low`: `5.41h`).

## Query 5: Average Resolution Time
- **Business Question**: What is the end-to-end turnaround time from submission to resolution?
- **SQL Logic**: `AVG((julianday(resolved_at) - julianday(created_at)) * 24.0)` across 1,140 resolved tickets.
- **Observed Result**: Overall **17.55 hours** (`Critical`: `3.07h`, `High`: `7.95h`, `Medium`: `16.04h`, `Low`: `43.83h`).

## Query 6: Building-wise Maintenance Volume
- **Business Question**: Which building generates the highest maintenance load and open backlog?
- **Observed Result**:
  | Building | Total | Open | Closed | SLA Compliance % |
  | :--- | :---: | :---: | :---: | :---: |
  | Apex Tower A (`BLD-01`) | 427 | 35 | 392 | 88.27% |
  | Apex Tower B (`BLD-02`) | 339 | 30 | 309 | 88.03% |
  | Horizon Corporate Plaza (`BLD-03`) | 283 | 28 | 255 | 87.06% |
  | Crest Innovation Hub (`BLD-04`) | 201 | 17 | 184 | 92.39% |

## Query 7: Category-wise Maintenance Volume
- **Business Question**: Which building systems account for the most maintenance demand?
- **Observed Result**:
  - `CAT-02` **HVAC and Air Conditioning**: `278` (`22.24%`, 32 open, avg 16.32h)
  - `CAT-05` **Lighting**: `208` (`16.64%`, 17 open, avg 20.17h)
  - `CAT-03` **Electrical Systems**: `206` (`16.48%`, 8 open, avg 13.32h)
  - `CAT-04` **Plumbing and Water Leakage**: `187` (`14.96%`, 18 open, avg 20.06h)
  - `CAT-06` **Access Control**: `154` (`12.32%`, 13 open, avg 14.49h)
  - `CAT-07` **General Building Maintenance**: `115` (`9.20%`, 10 open, avg 29.51h)
  - `CAT-01` **Elevators and Lifts**: `102` (`8.16%`, 12 open, avg 10.77h)

## Query 8: Technician Workload
- **Business Question**: Is maintenance work evenly distributed across technicians, or are specialists overloaded?
- **Observed Result**:
  - `TECH-02` **Ramesh Patel** (Electrical): `385` total assigned, `21` active, `89.01%` SLA (handles both Electrical & Lighting overflow).
  - `TECH-01` **Vikram Rao** (HVAC): `265` total assigned, `28` active, `92.41%` SLA.
  - `TECH-04` **Deepak Singh** (Plumbing): `182` total assigned, `13` active, `82.25%` SLA.
  - `TECH-05` **Karthik Menon** (Access Control): `150` total assigned, `13` active, `89.05%` SLA.
  - `TECH-06` **Manoj Kumar** (General): `129` total assigned, `8` active, `90.91%` SLA.
  - `TECH-03` **Suresh Iyer** (Elevators): `124` total assigned, `12` active, `85.71%` SLA.

## Query 9: Overdue Requests
- **Business Question**: Which active open tickets have breached their `sla_due_at` deadline and require immediate escalation?
- **Observed Result**: **101** active open tickets are past `sla_due_at` as of the `2026-12-01 23:59:00` snapshot (including `SBSM-2026-1126` and `SBSM-2026-1127` Critical Electrical tickets).

## Query 10: Monthly Ticket Trends
- **Business Question**: How do ticket volume, SLA compliance, and resolution time vary across months?
- **Observed Result**: Volume rises during warmer months (`2026-07`: 115, `2026-08`: 126, `2026-09`: 114) and spikes in the active November intake window (`2026-11`: 182 total, 76 closed, 106 carried open; `2026-12-01` partial day: 7 tickets).

## Query 11: Critical Backlog
- **Business Question**: Which `Critical` priority tickets remain unresolved right now?
- **Observed Result**: **9** active Critical tickets (`SBSM-2026-1126`, `1127`, `1142`, `1157`, `1159`, `1177`, `1208`, `1237`, `1250`), all flagged `OVERDUE` at the `2026-12-01 23:59:00` snapshot.

## Query 12: Requests with Missing Assignment Information
- **Business Question**: Which requests currently lack an assigned technician or assignment timestamp?
- **Observed Result**: **15** `Open` requests (`assigned_technician_id IS NULL`), surfacing the exact triage queue waiting for Coordinator dispatch.
