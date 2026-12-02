# Document N: Solution Design Specification

> **Document ID**: `DOC-SDS-001` | **Version**: 1.0 (Simulated Architecture & Design) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)

---

## 1. System Modules Overview
The Smart Building Service Management System (SBSM) is organized into six cohesive functional modules:
1. **Authentication & RBAC Module**: Handles salted PBKDF2 password verification, HMAC-SHA256 signed JWT/Bearer token issuance, and route-level role guards.
2. **Ticket Intake & Lifecycle Engine**: Generates unique Ticket IDs (`SBSM-YYYY-NNNN`), validates mandatory fields and uploaded photos, manages state transitions, and enforces resolution notes.
3. **SLA & Overdue Calculation Engine**: Looks up active `SLARules`, stamps `sla_due_at` on creation/re-prioritization, flags overdue items dynamically, and computes `sla_met` on resolution.
4. **Assignment & Notification Module**: Tracks active technician assignments (`Assignments`), computes live technician workload counts, and logs `Notifications` + `StatusHistory`.
5. **Analytics & Reporting API**: Aggregates KPIs, SLA rates, building/category distributions, workload counts, and monthly trends using SQL queries aligned with `RULE-08`.
6. **Master Data Administration Module**: Provides CRUD controls for `Users`, `Technicians`, `IssueCategories`, and `SLARules`.

---

## 2. Logical Architecture & Data Flow

```text
[Browser: React + Tailwind + Recharts]
   |
   |  1. POST /api/auth/login -> Returns Bearer Token + User Role
   |  2. POST /api/tickets (multipart/form-data) -> Validates, saves photo, creates Ticket + StatusHistory
   |  3. PATCH /api/tickets/{id}/assign -> Coordinator assigns Tech -> Assignment + Notification
   |  4. PATCH /api/tickets/{id}/status -> Tech updates status -> ResolutionRecord + SLA Flag
   |  5. GET /api/analytics/dashboard -> Aggregated KPIs & Chart Series
   v
[FastAPI REST Server (Port 8000)]
   |
   |  SQLite Connection (PRAGMA foreign_keys = ON)
   v
[SQLite DB: application/database/sbsm.db] + [Uploaded Photos: uploads/]
```

---

## 3. Role-Based Access Control (RBAC) Matrix (`FR-22`)

| Capability / API Action | Employee | Coordinator | Technician | Manager | Admin |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Login & View Own Profile | Yes | Yes | Yes | Yes | Yes |
| Submit Maintenance Request & Upload Photo | Yes | Yes | No | No | Yes |
| View Own Submitted Requests | Yes | Yes | No | No | Yes |
| View All Requests Across All Buildings | No | Yes | No | Yes | Yes |
| View Assigned Technician Tasks Only | No | No | Yes | No | No |
| Assign / Reassign Technician | No | Yes | No | No | Yes |
| Override Ticket Priority | No | Yes | No | No | Yes |
| Update Task Status (`In Progress`, `On Hold`, `Resolved`) | No | No* | Yes (Assigned Only) | No | No* |
| Close Verified Resolved Ticket | No | Yes | No | Yes | Yes |
| View Management KPI & Trend Dashboard | No | Limited (Queue Stats) | No | Yes | Yes |
| Manage Users, Categories & SLA Rules | No | No | No | No | Yes |

*\*Note: Coordinators handle triage/assignment/closure; Technicians execute field repair transitions.*

---

## 4. Integration Boundaries (Phase 1 vs. Future Phase)
- **Phase 1 Active Integrations**:
  - Local file storage (`application/backend/uploads/`) served securely via `/uploads/` static route for complaint photographs.
  - Shared SQLite database (`sbsm.db`) + automated CSV exporter generating Power BI & Excel-ready flat tables so operational and analytical layers never drift.
- **Future Extensibility Boundaries (Documented, Out of Scope Phase 1)**:
  - **BMS/IoT Webhook**: Future `/api/integrations/bms-alert` endpoint can auto-create `Critical` HVAC/Elevator tickets from sensor anomalies.
  - **SMTP / Push Gateway**: Current `Notifications` table acts as an internal outbox ready to connect to email/SMS workers.

---

## 5. Key Design Decisions (Beginner-Friendly Rationale)
| Decision | Choice Made | Why This Choice Fits Best |
| :--- | :--- | :--- |
| **Backend Framework** | Python FastAPI | Clean automatic OpenAPI docs (`/docs`), strong Pydantic input validation, easy setup for CS students, and native `sqlite3` support. |
| **Database Engine** | SQLite (`sbsm.db`) | Zero-install single-file relational database enforcing foreign keys and constraints; trivially portable across machines. |
| **Frontend Stack** | React + Vite + Tailwind CSS + Recharts | Industry-standard component UI, clean responsive styling, and built-in interactive SVG charts without heavy boilerplate. |
| **Auth Mechanism** | HMAC-SHA256 Signed Token + PBKDF2-HMAC Password Hashing | Zero fragile native binary compiler issues on Windows while maintaining real salted hashing and cryptographic token verification. |
| **Unified KPI Layer** | Single canonical SQL view/logic shared by FastAPI, SQL scripts, Excel, and Power BI | Guarantees that management numbers never conflict across tools. |
