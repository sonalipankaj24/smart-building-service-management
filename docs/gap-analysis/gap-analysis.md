# Document G: Gap Analysis (AS-IS vs. TO-BE)

> **Document ID**: `DOC-GAP-001` | **Version**: 1.0 (Simulated BA Deliverable) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)

---

## Five-Pillar Gap Analysis Matrix

| Dimension | AS-IS (Current State) | TO-BE (Target State) | Identified Gap | Recommended Remediation Action |
| :--- | :--- | :--- | :--- | :--- |
| **Process** | Unstructured intake via phone, email, and walk-ins; manual spreadsheet logging; verbal technician assignment; ad-hoc closure updates. | Single standardized intake workflow (`Open` -> `Assigned` -> `In Progress` -> `On Hold` -> `Resolved` -> `Closed`) with SLA timers and digital audit trail. | No standardized intake, triage, escalation, or closure workflow. | Implement TO-BE BPMN workflow (`DOC-PM-TOBE-001`) in SBSM portal and retire informal email/phone logging. |
| **People** | Employees depend on Coordinator for every update; Coordinator acts as manual human router; Technicians lack structured job context. | Employees self-submit & self-track; Coordinator focuses on exception triage & load balancing; Technicians self-update tasks on floor. | Over-reliance on manual coordinator memory and verbal handoffs; role boundaries undocumented. | Conduct role-based training workshops (`DOC-IMP-001`) and enforce clear RACI responsibilities. |
| **Technology** | Fragmented email clients, phone logs, and local Excel file with no concurrent access, validation, or image attachment storage. | Role-based React + FastAPI web application backed by relational SQLite database with photo upload and automated notifications. | Absence of a multi-user web platform, automated Ticket IDs, and RBAC authentication. | Deploy SBSM web prototype with role-specific consoles (`FR-01`–`FR-22`). |
| **Data** | Free-text descriptions, missing floor/category tags, duplicate rows, inconsistent timestamps, no resolution notes or SLA flags. | Normalized relational database (`MaintenanceRequests`, `StatusHistory`, `ResolutionRecords`, `SLARules`) enforcing mandatory fields and ISO timestamps. | Lack of structured master data, unique keys, referential integrity, and consistent KPI definitions. | Enforce form validation, cascading Building->Floor dropdowns, and canonical KPI/SQL definitions. |
| **Governance** | No formal SLA targets per priority, no audit log of priority overrides, no role permission boundaries, no management KPI review cadence. | Admin-configurable SLA rules (`Critical` 1h/4h, `High` 2h/12h, `Medium` 4h/24h, `Low` 8h/72h), immutable `StatusHistory`, strict RBAC, and weekly Manager KPI review. | Missing SLA policy enforcement, security separation of duties, and performance accountability. | Implement RBAC matrix (`FR-22`), immutable audit logging (`FR-15`), and Manager/Power BI governance dashboards. |
