# Document A: Project Charter — Smart Building Service Management System

> **Document ID**: `DOC-PC-001` | **Version**: 1.0 (Simulated Portfolio Baseline) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Disclaimer**: This Project Charter is part of a simulated Business Analysis case study. No real company approval, funding, or operational deployment is implied.

---

## 1. Project Background
**Apex Commercial Properties Pvt. Ltd. (ACP)** manages four commercial office buildings across the fictional Apex Tech & Business Park (`BLD-01` Apex Tower A, `BLD-02` Apex Tower B, `BLD-03` Horizon Corporate Plaza, and `BLD-04` Crest Innovation Hub). Across these properties, occupants frequently encounter maintenance issues spanning seven core facility domains: Elevators and Lifts (`CAT-01`), HVAC and Air Conditioning (`CAT-02`), Electrical Systems (`CAT-03`), Plumbing and Water Leakage (`CAT-04`), Lighting (`CAT-05`), Access Control (`CAT-06`), and General Building Maintenance (`CAT-07`).

Currently, ACP relies on unstructured communication channels (phone calls, emails, hallway requests) and manual tracking spreadsheets maintained by the Facilities Coordinator.

## 2. Business Problem Statement
Ad-hoc maintenance reporting creates operational blind spots across ACP's building portfolio:
- Service requests are lost, delayed, or logged multiple times by different occupants.
- Incomplete complaint details (missing floor, unclear category, no photo) force repeated follow-up calls before triage.
- Technician assignments are manual and opaque, creating uneven workloads and slow dispatch.
- Building occupants have zero visibility into ticket progress, causing repeat escalation calls.
- Facilities management cannot measure SLA compliance, identify overdue tickets, or spot recurring asset failures by building or category.

## 3. Project Objectives
1. **Centralize Request Intake**: Replace phone/email reporting with a single web portal capturing 100% of facility complaints.
2. **Standardize Complaint Data**: Enforce structured selection of Building, Floor, Issue Category, Priority, and mandatory issue description (with optional photo upload).
3. **Streamline Dispatch & Execution**: Give Facilities Coordinators a live triage queue and Technicians a dedicated task console with lifecycle status updates.
4. **Enforce SLA Governance**: Automatically compute assignment and resolution SLA deadlines (`Critical`: 1h/4h, `High`: 2h/12h, `Medium`: 4h/24h, `Low`: 8h/72h) and highlight overdue tickets.
5. **Enable Data-Driven Management**: Deliver SQL, Excel, Power BI, and in-app KPI dashboards covering backlog, SLA compliance, technician workload, and building/category trends.

## 4. Project Scope

### In-Scope
- Web-based functional prototype supporting 5 RBAC roles: Employee, Facilities Coordinator, Maintenance Technician, Facilities Manager, and System Administrator.
- Automated unique ticket ID generation (`SBSM-YYYY-NNNN`), form validation, photo upload, status audit trail (`StatusHistory`), and notification records.
- SQLite relational database with 10 normalized tables and 1,250 synthetic maintenance records (`2025-12-01` to `2026-11-30`).
- Complete BA documentation suite (BRD, FRS, User Stories, Use Cases, RTM, AS-IS/TO-BE models, RCA, Gap Analysis, Solution Design, Implementation Plan).
- Analytics package (12 SQL queries, Excel workbook with pivot tables, Power BI data model + DAX specifications).
- UI/UX wireframes, QA test plan, 30 test cases with executed prototype verification, and a 15-slide presentation.

### Out-of-Scope
- Real-time IoT/BMS hardware sensor integration or automated PLC alerts.
- External vendor procurement, spare-parts inventory ERP, and financial billing/invoicing.
- Native iOS/Android mobile apps (covered via responsive web interface).
- Live enterprise SSO/Active Directory integration and paid SMS gateway integration.

## 5. Key Deliverables
| Deliverable Group | Key Artifacts |
| :--- | :--- |
| Business Analysis | Charter, Business Case, Stakeholder Register, Elicitation Plan, AS-IS & TO-BE Models, RCA, Gap Analysis |
| Requirements & Design | BRD, FRS, User Stories, RTM, Use Cases, Solution Design Spec, Wireframes |
| Working Prototype | React + Tailwind CSS Frontend, Python FastAPI Backend, SQLite Database |
| Data & Analytics | 1,250-row Synthetic Dataset, 12 SQL Queries, Excel Workbook, Power BI Data Model & DAX |
| QA & Delivery | Test Plan, 30 Test Cases (with execution evidence), UAT Template, 15-Slide Deck |

## 6. Assumptions & Constraints
- **Assumptions**:
  - `A-01`: All entities, personnel, buildings, and tickets are synthetic simulations.
  - `A-02`: SLA clocks operate on continuous calendar hours (`created_at + resolution_sla_hours`) for uniform cross-tool auditability.
  - `A-03`: Building occupants and technicians have access to a modern desktop or mobile web browser.
- **Constraints**:
  - `C-01`: Prototype must execute locally on a single developer workstation without paid cloud services.
  - `C-02`: Power BI `.pbix` binary files require Windows Power BI Desktop GUI; import-ready CSVs, schema diagrams, and DAX scripts are supplied instead of claiming a binary `.pbix` export.

## 7. High-Level Project Risks
| Risk ID | Risk Description | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `RSK-01` | Resistance from staff accustomed to calling/emailing the facilities desk | High | Medium | Phased rollout, quick-submit UI (<60 seconds), and coordinator transition rule redirecting phone requests into portal |
| `RSK-02` | Inaccurate priority selection by employees (e.g., marking minor issues Critical) | Medium | Medium | Clear priority guidelines in form UI + Coordinator authority to re-prioritize during triage |
| `RSK-03` | Inconsistent KPI definitions between web app, SQL, Excel, and Power BI | Medium | High | Single canonical KPI/SLA baseline documented in Phase 1 and verified across all tools |
| `RSK-04` | Technicians forgetting to update ticket status in real time | Medium | High | Mobile-responsive Technician Console with one-click status transitions and mandatory resolution notes |

## 8. Simulated Project Success Criteria
> **Note**: These are *proposed evaluation criteria* for the simulated solution, not measured business outcomes.
- 100% of functional requirements (`FR-01`–`FR-22`) implemented and traced to executed test cases.
- Application achieves complete end-to-end ticket lifecycle from submission to resolution across all 5 user roles.
- Proposed target benchmarks defined for TO-BE operations: >= 90% overall SLA compliance, <= 2.0 hrs average assignment time, and 0 unmonitored Critical overdue tickets.
