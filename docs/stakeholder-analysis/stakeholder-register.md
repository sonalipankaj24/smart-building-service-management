# Document C: Stakeholder Register — Smart Building Service Management System

> **Document ID**: `DOC-SR-001` | **Version**: 1.0 (Simulated Portfolio Baseline) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Disclaimer**: All stakeholder names and personas below are fictional archetypes created for Business Analysis simulation.

---

## 1. Stakeholder Register & Power/Interest Matrix

| Stakeholder ID | Role / Group | Representative Persona (Simulated) | Influence | Interest | Primary Interests & Concerns | System Responsibilities | Communication Needs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `STK-01` | **Employees / Building Occupants** | Priya Nair (`employee@apexprop.sim`), Rahul Verma, Sneha Kapoor | Medium | High | Fast issue resolution, minimal disruption, simple 1-minute submission, transparent status updates | Submit accurate maintenance requests, attach photos, track ticket progress | Portal notifications on ticket creation, assignment, and resolution; quick-start guide |
| `STK-02` | **Facilities Coordinator** | Ananya Sharma (`coordinator@apexprop.sim`) | High | High | Eliminating phone/email chaos, complete complaint data, quick technician availability check, spotting overdue tickets | Review incoming tickets, validate/adjust priority, assign technicians, monitor overdue alerts | Daily triage dashboard alerts, training workshop, escalation protocol guide |
| `STK-03` | **Maintenance Technicians** | Vikram Rao, Ramesh Patel, Suresh Iyer, Deepak Singh, Karthik Menon, Manoj Kumar | Medium | High | Clear job instructions, exact building/floor location, realistic workload balance, mobile-friendly updates | View assigned queue, update status (`Assigned` -> `In Progress` -> `On Hold` -> `Resolved`), log resolution notes & timestamps | Assignment notifications, hands-on mobile/tablet walkthrough, clear status definitions |
| `STK-04` | **Facilities Manager** | Meera Deshmukh (`manager@apexprop.sim`) | High | High | Portfolio-wide SLA compliance, zero unaddressed Critical backlogs, balanced technician utilization, recurring defect trends | Monitor KPIs, review SLA breaches, rebalance resources, approve operational changes | Executive Power BI / web analytics dashboard, weekly KPI summary, UAT sign-off review |
| `STK-05` | **System Administrator** | Arjun Mehta (`admin@apexprop.sim`) | High | Medium | System security, clean RBAC enforcement, data integrity, minimal manual maintenance | Manage user accounts & roles, configure issue categories, maintain priority SLA rules | Technical architecture doc, admin configuration runbook, UAT defect triage |

---

## 2. Stakeholder Engagement Strategy (Power-Interest Quadrant)

```text
High Influence
   ^
   |  [Keep Satisfied]              [Manage Closely]
   |  - System Administrator        - Facilities Manager (Sponsor)
   |    (STK-05)                    - Facilities Coordinator (Key Operator)
   |                                  (STK-04, STK-02)
   |
   |  [Monitor]                     [Keep Informed]
   |  (External Vendors -           - Employees / Occupants (STK-01)
   |   Out of Scope Phase 1)        - Maintenance Technicians (STK-03)
   +--------------------------------------------------------------> High Interest
```

- **Manage Closely (`STK-04`, `STK-02`)**: Involve in weekly requirements validation, wireframe reviews, UAT sign-off, and SLA rule calibration.
- **Keep Satisfied (`STK-05`)**: Consult early on database schema, authentication security, backup routines, and configurable master tables.
- **Keep Informed (`STK-01`, `STK-03`)**: Engage via short surveys, usability walkthroughs of submission and task-update screens, and launch communication flyers.
