# Document B: Business Case — Smart Building Service Management System

> **Document ID**: `DOC-BC-001` | **Version**: 1.0 (Simulated Case Study) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Disclaimer**: Financial estimates, cost figures, and projected benefits in this Business Case are **hypothetical planning assumptions** for portfolio demonstration. No real corporate budget approval or actual financial savings are claimed.

---

## 1. Existing Situation (AS-IS)
Apex Commercial Properties Pvt. Ltd. (ACP) manages 4 commercial office buildings (`BLD-01` to `BLD-04`) totaling 33 floor levels. Maintenance issues are currently reported informally through phone calls, emails, and verbal walk-ins to the Facilities Coordinator (`Ananya Sharma`). Tracking happens in a local spreadsheet that lacks standardized fields, automated timestamps, SLA alerts, or technician workload visibility.

## 2. Business Need
As occupancy and service complexity grow across all four buildings, informal ticket handling creates measurable operational risk:
- **Safety & Compliance Exposure**: Delayed response to `Critical` issues (stuck elevators, electrical sparking, water leaks) creates occupant safety hazards and lease SLA penalties.
- **Productivity Loss**: Facilities Coordinators spend disproportionate time chasing missing details and calling technicians for verbal status updates rather than managing preventive operations.
- **Zero Accountability Audit**: Management cannot verify response times, technician utilization, or repeat equipment failures across buildings.

## 3. Proposed Solution
Deploy a centralized, web-based **Smart Building Service Management System (SBSM)** featuring:
- Standardized self-service request submission with mandatory location/category fields and image upload.
- Coordinator triage workbench with filtering, priority calibration, technician assignment, and overdue flags.
- Technician execution portal with lifecycle status updates (`Assigned`, `In Progress`, `On Hold`, `Resolved`) and mandatory resolution notes.
- Real-time Manager analytics dashboard plus SQL, Excel, and Power BI reporting on SLA compliance and asset trends.

## 4. Expected Benefits (Proposed / Simulated Targets — Not Measured Results)
| Benefit Category | Proposed Qualitative & Quantitative Target | Rationale |
| :--- | :--- | :--- |
| **Operational Visibility** | 100% centralized ticket capture with unique IDs | Eliminates lost emails/calls and duplicate logging |
| **Triage Speed** | Proposed target: <= 2.0 hrs average assignment time | Eliminates manual phone tag via live coordinator queue |
| **SLA Governance** | Proposed target: >= 90% SLA compliance | Automated priority-based deadlines highlight at-risk tickets early |
| **Technician Efficiency** | Balanced active workload (<= 8 open tickets/technician) | Workload view prevents overloading single specialists |
| **Strategic Maintenance** | Data-backed preventive planning by building & category | Identifies recurring HVAC/plumbing hotspots in SQL/Power BI |

## 5. Illustrative Cost Considerations (Hypothetical Planning Estimates)
For a small-to-midsize property management firm evaluating a lightweight internal web portal:
- **Initial Build / Configuration Effort**: Low (open-source stack: React, FastAPI, SQLite/PostgreSQL — zero software licensing fees for core application).
- **Infrastructure Hosting (Illustrative)**: Modest single-server/cloud VM hosting + automated daily database backup.
- **Change Management & Training**: 2-hour onboarding workshops for Coordinators and Technicians; quick-reference job aids for Employees.
- **Ongoing Maintenance**: Part-time System Administrator (`Arjun Mehta`) managing user accounts, categories, and SLA rule updates.

## 6. Alternatives Considered
| Option | Description | Pros | Cons | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| **Option 1: Status Quo (Phone/Email + Excel)** | Continue manual spreadsheet tracking | Zero upfront cost or training | Missed tickets, zero SLA tracking, high safety/audit risk | **Rejected** — fails core business needs |
| **Option 2: Enterprise SaaS CAFM/CMMS** | Procure commercial facility management suite | Rich out-of-the-box features (IoT, ERP) | High annual per-seat licensing cost, complex configuration, overkill for 4 buildings | **Deferred** — high cost vs. immediate needs |
| **Option 3: Custom Lightweight SBSM Web App (Selected)** | Build tailored RBAC web portal + SQL/BI analytics | Zero licensing fees, tailored to ACP's 7 categories & 4 buildings, fast adoption | Requires internal admin ownership and phased feature roadmap | **Recommended** — optimal cost-to-value fit |

## 7. Business Risks & Mitigations
- **Adoption Risk**: Occupants bypass the portal and keep calling the desk. *Mitigation*: Require Coordinator to log any phone call into SBSM immediately and reply with the portal ticket ID link.
- **Data Quality Risk**: Vague descriptions despite mandatory fields. *Mitigation*: Enforce minimum description length (`>= 15 characters`), structured category/floor dropdowns, and optional photo upload.
- **Scope Creep**: Requests for inventory/billing mid-build. *Mitigation*: Strict Phase 1 scope boundaries documented in Project Charter (`DOC-PC-001`).
