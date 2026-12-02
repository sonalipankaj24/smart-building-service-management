# Document H: TO-BE Process Analysis — Proposed Maintenance Workflow

> **Document ID**: `DOC-PM-TOBE-001` | **Version**: 1.0 (Simulated Process Model) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Visual Diagram Artifact**: Also exported as standalone SVG in [to-be-workflow.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/to-be-workflow.svg).

---

## 1. Proposed TO-BE Process Overview
The TO-BE workflow transforms maintenance operations at Apex Commercial Properties Pvt. Ltd. into a closed-loop, auditable digital lifecycle:
1. **Standardized Intake (Employee)**: Employee logs into SBSM, selects Building, Floor, Category, Priority, enters a detailed description (>= 15 chars), and optionally attaches a photo.
2. **Automated Registration & SLA Start (System)**: System validates inputs, generates unique Ticket ID (`SBSM-YYYY-NNNN`), computes `sla_due_at` from `SLARules`, records `StatusHistory` (`Open`), and notifies the Coordinator.
3. **Triage & Dispatch (Facilities Coordinator)**: Coordinator reviews the incoming queue, calibrates priority if needed, checks technician active workloads, and assigns a Maintenance Technician -> status becomes `Assigned` (`assigned_at` recorded; notification sent to Technician & Employee).
4. **Field Execution (Maintenance Technician)**: Technician opens "My Assigned Tasks", starts work (`In Progress`), optionally pauses (`On Hold` if awaiting parts/access), completes repair, logs mandatory resolution notes, and marks `Resolved` (`resolved_at` + SLA compliance recorded).
5. **Tracking, Verification & Analytics (Employee, Manager, Admin)**: Employee tracks live progress; Manager monitors real-time KPIs, overdue tickets, and trends; System Admin maintains users, categories, and SLA policies.

---

## 2. Visual TO-BE Swimlane Process Diagram

```mermaid
flowchart TD
    subgraph EMP["Employee / Building Occupant"]
        E1["Logs into SBSM Portal"] --> E2["Fills Request Form:<br/>Building, Floor, Category,<br/>Priority, Description, Photo"]
        E2 --> E3["Receives Unique Ticket ID<br/>(SBSM-YYYY-NNNN)"]
        E3 --> E4["Tracks Live Status &<br/>Resolution Updates"]
    end

    subgraph SYS["SBSM System (Automated Engine)"]
        S1["Validates Mandatory Fields<br/>& Image Format/Size"] --> S2["Generates Ticket ID &<br/>Calculates SLA Deadline"]
        S2 --> S3["Writes StatusHistory &<br/>Sends Notifications"]
        S4["Updates assigned_at &<br/>Logs Assignment Audit"]
        S5["Flags Overdue Tickets<br/>(now > sla_due_at)"]
        S6["Records resolved_at,<br/>ResolutionRecord & SLA Met"]
    end

    subgraph COORD["Facilities Coordinator"]
        C1["Reviews 'Open' Queue<br/>(Filter by Bldg/Priority/Status)"] --> C2{"Priority Accurate?"}
        C2 -- "Adjust" --> C3["Updates Priority<br/>(Recalculates SLA Due)"]
        C2 -- "Confirm" --> C4["Checks Technician Workload<br/>& Assigns Technician"]
        C3 --> C4
        C4 --> C5["Monitors Overdue Backlog<br/>& Reassigns if Needed"]
    end

    subgraph TECH["Maintenance Technician"]
        T1["Views 'My Tasks' Queue<br/>with Photo & Location"] --> T2["Updates Status:<br/>In Progress"]
        T2 --> T3{"Parts / Access<br/>Available?"}
        T3 -- "No" --> T4["Updates Status: On Hold<br/>(Logs Hold Reason)"]
        T4 --> T2
        T3 -- "Yes" --> T5["Completes Repair & Enters<br/>Mandatory Resolution Notes"]
        T5 --> T6["Marks Status: Resolved"]
    end

    subgraph MGR["Facilities Manager & Admin"]
        M1["Reviews KPI Dashboard:<br/>SLA %, Backlog, Workload"] --> M2["Identifies Recurring Trends<br/>& Overdue Bottlenecks"]
        A1["Admin Configures Users,<br/>Categories & SLA Rules"]
    end

    E2 --> S1
    S3 --> E3
    S3 --> C1
    C4 --> S4
    S4 --> T1
    S4 --> E4
    T6 --> S6
    S6 --> E4
    S5 --> C5
    S6 --> M1
    S5 --> M1
    A1 -.-> S2
```

---

## 3. Role Responsibilities Summary
| Role | Primary Actions in TO-BE Process | Key System Guarantees |
| :--- | :--- | :--- |
| **Employee** | Submit structured ticket, attach photo, track status | Always receives unique ID and real-time updates |
| **Coordinator** | Triage queue, calibrate priority, assign/reassign technicians | Sees live technician active workload & overdue alerts |
| **Technician** | Execute repair, manage `In Progress`/`On Hold`, resolve with notes | Cannot mark `Resolved` without resolution notes |
| **Manager** | Monitor KPIs, SLA compliance, backlog & trends | Single source of truth synced with operational DB |
| **Admin** | Manage users, roles, categories, and SLA policies | Strictly enforced RBAC (`FR-22`) |
