# Document I: Business Requirements Document (BRD)

> **Document ID**: `DOC-BRD-001` | **Version**: 1.0 (Simulated Portfolio Baseline) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Traceability Note**: All IDs (`BR-xx`, `FR-xx`, `NFR-xx`, `RULE-xx`) are maintained identically across the FRS (`DOC-FRS-001`), User Stories (`DOC-US-001`), RTM (`DOC-RTM-001`), and QA Test Cases (`DOC-TC-001`).

---

## 1. Executive Summary
This Business Requirements Document defines the business needs, functional capabilities, non-functional quality attributes, business rules, dependencies, assumptions, constraints, and acceptance conditions for the **Smart Building Service Management System (SBSM)** at Apex Commercial Properties Pvt. Ltd.

---

## 2. Business Requirements (`BR-01` – `BR-08`)
| ID | Business Requirement Statement | Mapped Objective | Priority |
| :--- | :--- | :--- | :--- |
| `BR-01` | The organization shall centralize all building maintenance requests across its four properties into a single web-based service portal. | Objective 1 | Must Have |
| `BR-02` | The system shall enforce standardized complaint intake data (building, floor, issue category, priority, mandatory description, and optional photo evidence). | Objective 2 | Must Have |
| `BR-03` | The system shall provide Facilities Coordinators with live request queues, filtering, priority adjustment, and technician workload visibility for faster dispatch. | Objective 3 | Must Have |
| `BR-04` | The system shall track every request through a defined lifecycle (`Open`, `Assigned`, `In Progress`, `On Hold`, `Resolved`, `Closed`) visible to relevant stakeholders. | Objective 4 & 7 | Must Have |
| `BR-05` | The system shall automatically calculate SLA targets by priority and flag overdue requests. | Objective 5 | Must Have |
| `BR-06` | The system shall provide Facilities Management with centralized operational KPIs and building/category/technician analytics. | Objective 6 | Must Have |
| `BR-07` | The system shall enforce role-based access control (RBAC) across five user roles and allow Administrators to maintain users, categories, and SLA rules. | Objective 7 | Must Have |
| `BR-08` | The system shall maintain an auditable record of timestamps (`created_at`, `assigned_at`, `resolved_at`), status transitions, and resolution notes. | Objective 5 & 7 | Must Have |

---

## 3. Functional Requirements Summary (`FR-01` – `FR-22`)
*(Full specifications including source, rationale, and verification method are detailed in `DOC-FRS-001`.)*
- **Authentication & RBAC**: `FR-01` (Login/Authentication), `FR-22` (Server-side RBAC enforcement).
- **Employee Portal**: `FR-02` (Submit request with cascading Building/Floor & validation), `FR-03` (Photo upload), `FR-04` (Unique Ticket ID `SBSM-YYYY-NNNN`), `FR-06` (Track my requests & timeline).
- **SLA & Audit Engine**: `FR-05` (Auto SLA due timestamp), `FR-11` (Overdue detection), `FR-15` (Immutable `StatusHistory` logging), `FR-16` (In-app notifications).
- **Coordinator Workbench**: `FR-07` (All requests queue), `FR-08` (Search & multi-filter), `FR-09` (Assign/reassign technician with workload count), `FR-10` (Priority override & SLA recalculation).
- **Technician Console**: `FR-12` (View assigned requests), `FR-13` (Lifecycle status updates), `FR-14` (Mandatory resolution notes & `resolved_at`).
- **Manager Dashboard**: `FR-17` (Executive KPI cards), `FR-18` (Charts: SLA, workload, building/category, monthly trends).
- **Admin Console**: `FR-19` (Manage users/roles), `FR-20` (Manage issue categories), `FR-21` (Configure priorities & SLA rules).

---

## 4. Non-Functional Requirements (`NFR-01` – `NFR-08`)
| ID | Category | Requirement | Target Metric / Verification |
| :--- | :--- | :--- | :--- |
| `NFR-01` | **Usability** | The UI shall be clean, intuitive, and responsive across desktop (>=1280px) and mobile (>=375px) viewports. | Verified via responsive browser testing |
| `NFR-02` | **Performance** | Standard API read/write operations (ticket list, submit, assign) shall respond rapidly under local prototype load. | < 500 ms API response on 1,250+ rows |
| `NFR-03` | **Security** | Passwords shall be stored using cryptographic salted hashing (PBKDF2/SHA-256 or bcrypt), never plaintext; APIs require signed Bearer tokens. | Code & DB inspection + negative auth tests |
| `NFR-04` | **Data Integrity** | Foreign key constraints (`PRAGMA foreign_keys = ON`) and server-side validation shall prevent orphan records or invalid statuses. | SQLite schema constraint checks |
| `NFR-05` | **Auditability** | Every ticket creation, assignment, priority override, and status change shall write an immutable UTC/ISO timestamp and actor ID. | `StatusHistory` inspection |
| `NFR-06` | **Reliability / Error Handling** | Invalid inputs or unauthorized actions shall return structured JSON errors and user-friendly UI banners without crashing. | Negative & boundary QA tests |
| `NFR-07` | **Maintainability** | Frontend, backend, database schema, and analytics SQL must share consistent naming and modular structure. | Code review & README setup test |
| `NFR-08` | **Portability** | The prototype shall run locally on Windows/macOS/Linux with Python 3.10+ and Node 18+ without paid external services. | Clean local installation verification |

---

## 5. Business Rules (`RULE-01` – `RULE-08`)
| Rule ID | Business Rule Definition |
| :--- | :--- |
| `RULE-01` | **Mandatory Complaint Fields**: A request cannot be submitted unless `building_id`, `floor_id`, `category_id`, `priority`, and `description` (>= 15 non-whitespace characters) are provided. |
| `RULE-02` | **SLA Target Assignment**: Upon creation (or priority override), `sla_due_at` is calculated as `created_at + resolution_sla_hours` from the active `SLARules` table (`Critical`=4h, `High`=12h, `Medium`=24h, `Low`=72h). |
| `RULE-03` | **Unique Ticket ID Format**: Every request receives a non-editable sequential identifier formatted `SBSM-YYYY-NNNN` (e.g., `SBSM-2026-1251`). |
| `RULE-04` | **Assignment Prerequisite**: Assigning a technician transitions an `Open` ticket to `Assigned` and records `assigned_at` (on first assignment) plus an `Assignments` record. |
| `RULE-05` | **Valid Technician Transitions**: Technicians may only update tickets assigned to them along permitted statuses: `Assigned` -> `In Progress` / `On Hold`; `In Progress` <-> `On Hold`; `In Progress` / `Assigned` / `On Hold` -> `Resolved`. |
| `RULE-06` | **Mandatory Resolution Evidence**: A ticket cannot move to `Resolved` unless non-empty `resolution_notes` (>= 10 characters) are provided; the system automatically sets `resolved_at` and computes `sla_met` (`resolved_at <= sla_due_at`). |
| `RULE-07` | **Role Separation**: Employees can view only their own submitted tickets; Technicians can update only tickets assigned to them; only Coordinators/Managers/Admins view all tickets; only Admins modify master users, categories, or SLA rules. |
| `RULE-08` | **KPI Consistency Rule**: Across the app, SQL, Excel, and Power BI, `Open Requests` counts statuses (`Open`, `Assigned`, `In Progress`, `On Hold`), and `Closed Requests` counts statuses (`Resolved`, `Closed`). |

---

## 6. Dependencies, Assumptions & Constraints
- **Dependencies**: Accurate seeding of master tables (`Buildings`, `Floors`, `IssueCategories`, `SLARules`, `Users`, `Technicians`) before ticket creation.
- **Assumptions**: `A-01` (Fictional organization), `A-02` (1,250 synthetic historical tickets), `A-03` (24/7 calendar-hour SLA calculation), `A-04` (Local demo credentials for evaluation).
- **Constraints**: `C-01` (Zero external cloud dependencies), `C-02` (Power BI `.pbix` not compiled headlessly; import-ready CSV + DAX supplied).

---

## 7. Solution Acceptance Conditions
The simulated SBSM solution is considered ready for UAT sign-off when:
1. All `FR-01`–`FR-22` requirements pass functional verification in the live web prototype.
2. All 5 user roles demonstrate isolated permissions (`TC` role-access tests pass).
3. KPI figures computed by the FastAPI dashboard match the SQL analytics queries on the seeded SQLite database.
4. Complete traceability from `BR` -> `FR` -> `US` -> `TC` is verified in `DOC-RTM-001`.
