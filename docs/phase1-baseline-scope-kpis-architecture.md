# Phase 1: Project Scope, Business Context, Assumptions, KPIs & Solution Architecture

> [!IMPORTANT]
> **Simulation & Portfolio Disclaimer**: This project is a fictional, simulated Business Analysis and digital transformation case study for **Apex Commercial Properties Pvt. Ltd. (ACP)** — a hypothetical commercial property management firm. No real company deployment, real stakeholder interviews, real business sign-offs, or actual operational improvements are claimed. All organizational names, personas, buildings, maintenance tickets, and performance metrics are **synthetic** and created strictly for educational and portfolio demonstration purposes.

---

## 1. Business Context & Problem Overview

**Apex Commercial Properties Pvt. Ltd.** manages four multi-story commercial office buildings housing corporate tenants and internal staff across a fictional business park (**Apex Tech & Business Park**):

| Building ID | Building Name | Floors | Primary Profile |
| :--- | :--- | :--- | :--- |
| `BLD-01` | Apex Tower A | B1, G, F01–F08 (10 levels) | High-density corporate headquarters & executive suites |
| `BLD-02` | Apex Tower B | B1, G, F01–F08 (10 levels) | Multi-tenant technology & operations offices |
| `BLD-03` | Horizon Corporate Plaza | G, F01–F06 (7 levels) | Client-facing consulting & conference center |
| `BLD-04` | Crest Innovation Hub | G, F01–F05 (6 levels) | Co-working labs, server rooms & training suites |

### Maintenance Service Categories (7 Standard Categories)
| Category ID | Category Name | Typical Examples |
| :--- | :--- | :--- |
| `CAT-01` | Elevators and Lifts | Lift cabin stuck, leveling fault, door sensor failure, abnormal noise |
| `CAT-02` | HVAC and Air Conditioning | Chiller fault, thermostat unresponsive, warm conference room, duct leak |
| `CAT-03` | Electrical Systems | Power trip, socket sparking, UPS alarm, distribution board fault |
| `CAT-04` | Plumbing and Water Leakage | Pipe burst, restroom leak, blocked drain, ceiling water seepage |
| `CAT-05` | Lighting | Flickering fluorescent tube, corridor lights out, emergency exit light dead |
| `CAT-06` | Access Control | RFID card reader offline, turnstile jam, biometric door lock fault |
| `CAT-07` | General Building Maintenance | Broken door closer, ceiling tile loose, window latch jammed, furniture repair |

### Current Pain Points (AS-IS)
Employees report maintenance issues via phone calls, emails, and informal messages. Facilities coordinators manually log entries into ad-hoc spreadsheets, call technicians to check availability, and follow up verbally. This results in:
1. Missed or duplicate maintenance tickets.
2. Incomplete location or asset descriptions delaying triage.
3. Delayed technician dispatch and unbalanced workload across staff.
4. Zero self-service status visibility for employees.
5. No centralized dashboard, SLA tracking, or root-cause trend reporting for management.

---

## 2. Project Scope

### In-Scope
- Centralized web portal for maintenance request submission, triage, technician assignment, execution updates, and management reporting.
- Role-based access control (RBAC) for 5 user roles: **Employee**, **Facilities Coordinator**, **Maintenance Technician**, **Facilities Manager**, and **System Administrator**.
- Automated unique Ticket ID generation (`SBSM-YYYY-NNNN` or `REQ-XXXXXX`), validation, and photo attachment upload.
- Configurable SLA rules by priority (`Critical`, `High`, `Medium`, `Low`) with automated SLA target calculation and overdue flagging.
- Audit trail (`StatusHistory`) and in-app notifications.
- Relational SQLite database + 1,250-record synthetic maintenance dataset.
- SQL analytics suite (12 business queries), Excel analytical workbook, Power BI data model + DAX specifications, UI/UX wireframes, QA/UAT testing package, and final executive presentation.

### Out-of-Scope
- Direct IoT/BMS (Building Management System) hardware sensor telemetry integration (simulated as future phase).
- External third-party vendor procurement, invoicing, and spare-parts ERP billing.
- Native iOS/Android mobile apps (responsive web design covers mobile browsers).
- Real-time SMS/WhatsApp gateway integration (modeled via internal `Notifications` table).

---

## 3. Canonical SLA Definitions & Business Rules

All modules (web prototype, SQL database, synthetic dataset, Excel workbook, and Power BI DAX) share these exact SLA definitions:

| Priority | Assignment SLA Target | Resolution SLA Target | Typical Trigger |
| :--- | :--- | :--- | :--- |
| **Critical** | 1 hour | 4 hours | Safety hazard, trapped elevator, main power outage, major water burst, main gate access failure |
| **High** | 2 hours | 12 hours | Floor-level HVAC outage, localized circuit fault, active pipe leak, lift out of service |
| **Medium** | 4 hours | 24 hours | Single room AC weak, zone lighting outage, faulty card reader on internal door |
| **Low** | 8 hours | 72 hours | Minor cosmetic repair, single bulb replacement, loose cabinet/furniture |

### Canonical Status Lifecycle
- **Active / Open Backlog Statuses**: `Open` -> `Assigned` -> `In Progress` <-> `On Hold`
- **Completed / Closed Statuses**: `Resolved` -> `Closed`
  - Technicians update assigned tickets through `Assigned`, `In Progress`, `On Hold`, and `Resolved` (recording resolution notes and `resolved_at` timestamp).
  - For consistent KPI reporting across SQL, Excel, Power BI, and the web application:
    - **Open Requests** = tickets with `status IN ('Open', 'Assigned', 'In Progress', 'On Hold')`.
    - **Closed Requests** = tickets with `status IN ('Resolved', 'Closed')`.

---

## 4. Standardized KPI Definitions & Proposed Targets

> [!NOTE]
> **Targets vs. Measured Results**: The targets below represent **proposed design goals** for the simulated TO-BE system. They are **not** measured real-world operational improvements.

| KPI Name | Exact Formula / Definition | Proposed Target (Simulated Goal) |
| :--- | :--- | :--- |
| **Total Requests** | `COUNT(ticket_id)` across selected period | Baseline tracking (100% capture) |
| **Open Requests** | `COUNT(ticket_id)` where `status IN ('Open','Assigned','In Progress','On Hold')` | Keep active backlog < 15% of monthly volume |
| **Closed Requests** | `COUNT(ticket_id)` where `status IN ('Resolved','Closed')` | >= 85% monthly closure rate |
| **Average Assignment Time (hrs)** | `AVG((assigned_at - created_at) in hours)` for assigned tickets | <= 2.0 hours overall |
| **Average Resolution Time (hrs)** | `AVG((resolved_at - created_at) in hours)` for resolved/closed tickets | <= 18.0 hours overall |
| **SLA Compliance (%)** | `(COUNT(sla_met = 1 among resolved/closed) / COUNT(resolved/closed)) * 100` | >= 90% overall; >= 95% for Critical |
| **Overdue Requests** | Active tickets where `reference_now > sla_due_at` OR completed tickets where `resolved_at > sla_due_at` | < 8% of active open backlog |
| **Critical Request Backlog** | `COUNT(ticket_id)` where `priority = 'Critical'` AND `status IN ('Open','Assigned','In Progress','On Hold')` | 0 Critical tickets overdue |
| **Technician Workload** | Active assigned tickets & total handled tickets per technician | Max 8 active tickets per technician |
| **Building-wise Volume** | `COUNT(ticket_id)` grouped by `building_id` | Identify top hotspot buildings |
| **Category-wise Volume** | `COUNT(ticket_id)` grouped by `category_id` | Identify top recurring asset failures |

---

## 5. Key Assumptions & Constraints

### Assumptions (Explicitly Labeled)
- **A-01 (Simulated Organization)**: Apex Commercial Properties Pvt. Ltd. and all four buildings, users, and technicians are fictional.
- **A-02 (Synthetic Historical Data)**: The 1,250-ticket historical dataset covers a 12-month simulated window (`2025-12-01` to `2026-11-30`, evaluated against reference snapshot `2026-12-01 00:00:00`) to enable realistic trend and SLA analysis.
- **A-03 (24/7 SLA Clock)**: SLA deadlines are calculated using calendar hours (`created_at + sla_hours`) consistently across the app, SQL, Excel, and Power BI for clarity and auditability.
- **A-04 (Authentication Scope)**: The local prototype uses JWT/session token authentication with salted password hashes in SQLite and pre-seeded demo accounts for immediate portfolio evaluation.

### Constraints
- **C-01 (Single-Machine Local Execution)**: Prototype must run locally with zero external cloud dependencies using Python FastAPI, React (Vite + Tailwind CSS), and SQLite.
- **C-02 (Environment Tooling)**: Power BI Desktop `.pbix` binary files cannot be compiled natively outside Power BI Desktop; therefore, clean CSV/SQLite exports, exact star-schema relationships, DAX measure scripts, and visual layout specifications are provided for 1-click import into Power BI Desktop.

---

## 6. Target Solution Architecture

```text
+-----------------------------------------------------------------------+
|                        React + Tailwind CSS UI                        |
|  - Employee Portal (Submit Ticket, Upload Photo, Track Status)        |
|  - Coordinator Workbench (Triage, Filter, Assign Tech, Priority)      |
|  - Technician Console (My Tasks, Status Workflow, Resolution Notes)   |
|  - Manager Dashboard (KPIs, SLA, Workload, Trends via Recharts)       |
|  - Admin Panel (Users, Categories, Priorities & SLA Rules)            |
+-----------------------------------+-----------------------------------+
                                    | REST API (JSON + Multipart Upload)
                                    v
+-----------------------------------------------------------------------+
|                       Python FastAPI Backend                          |
|  - JWT Role-Based Auth (Employee, Coordinator, Tech, Manager, Admin)  |
|  - Ticket Lifecycle Engine & SLA Deadline Calculator                  |
|  - Audit Logger (StatusHistory) & Notification Dispatcher             |
|  - Analytics Endpoints (/api/analytics/summary, trends, workload)     |
+-----------------------------------+-----------------------------------+
                                    | SQL / SQLite3 Driver
                                    v
+-----------------------------------------------------------------------+
|                         SQLite Database                               |
|  Users | Buildings | Floors | IssueCategories | SLARules              |
|  Technicians | MaintenanceRequests | Assignments | StatusHistory      |
|  ResolutionRecords | Notifications                                    |
+-----------------------------------------------------------------------+
                                    | Export / Shared Definitions
                                    v
+-----------------------------------------------------------------------+
|                  Analytics & Reporting Layer                          |
|  - 1,250+ Synthetic Dataset (CSV + Seeded DB)                         |
|  - 12 SQL Analytical Queries                                          |
|  - Excel Workbook (Pivot Tables, Formulas, Conditional Formatting)    |
|  - Power BI Star Schema + DAX Measures + 4-Page Visual Spec           |
+-----------------------------------------------------------------------+
```
