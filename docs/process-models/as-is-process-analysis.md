# Document E: AS-IS Process Analysis — Current Maintenance Request Workflow

> **Document ID**: `DOC-PM-ASIS-001` | **Version**: 1.0 (Simulated Process Model) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Visual Diagram Artifact**: Also exported as standalone SVG in [as-is-workflow.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/as-is-workflow.svg).

---

## 1. Narrative Overview of the AS-IS Process
In the current state at Apex Commercial Properties Pvt. Ltd., maintenance requests follow an unstructured, manual, and communication-heavy path:
1. **Unstructured Reporting**: When an Employee discovers a fault (e.g., leaking pipe or warm AC), they call the Facilities Desk, send an email, or stop a coordinator in the lobby.
2. **Incomplete Intake**: Without mandatory fields, building/floor details, asset category, or photos are often omitted.
3. **Manual Logging & Duplicate Risk**: The Facilities Coordinator manually types the complaint into an offline spreadsheet (`Facilities_Log.xlsx`), risking missed entries during busy hours or duplicate rows when multiple employees report the same outage.
4. **Ad-Hoc Availability Check**: The Coordinator phones or texts technicians one by one to find someone available with the right skill.
5. **Verbal Assignment & Field Discovery**: The Technician walks to the floor, often discovering missing details or wrong priority, requiring another call back to the occupant or coordinator.
6. **Zero Status Visibility**: Employees have no ticket ID or portal to check progress, triggering repeated follow-up calls/emails to the Coordinator.
7. **Delayed Closure & Reporting Blindness**: Technicians report completion verbally or at end-of-day. SLA timestamps are unrecorded, making overdue detection and management trend reporting unreliable.

---

## 2. Visual AS-IS Process Diagram (Swimlane Flow)

```mermaid
flowchart TD
    subgraph EMP["Employee / Building Occupant"]
        E1["Notices Building Issue"] --> E2["Calls, Emails, or Walks to Facilities Desk<br/>(Unstructured / Often Missing Floor or Photo)"]
        E2 --> E3["Receives No Ticket ID<br/>Waits Without Status Visibility"]
        E3 --> E4["Sends Follow-up Calls / Emails Asking Status"]
    end

    subgraph COORD["Facilities Coordinator"]
        C1["Receives Complaint via Multiple Channels"] --> C2{"Details Complete?"}
        C2 -- "No (Frequent)" --> C3["Calls/Emails Employee Back for Missing Info<br/>(Delay & Rework)"]
        C3 --> C4["Manually Types Entry into Local Spreadsheet<br/>(Risk of Missed or Duplicate Entries)"]
        C2 -- "Yes" --> C4
        C4 --> C5["Manually Calls Technicians to Check Availability & Workload"]
        C5 --> C6["Assigns Work Verbally / Via Chat<br/>(No SLA Clock or Audit Timestamp)"]
        C6 --> C7["Answers Repeated Employee Follow-Up Calls"]
    end

    subgraph TECH["Maintenance Technician"]
        T1["Receives Verbal / Text Job Instruction"] --> T2["Visits Floor; May Lack Photo or Exact Context"]
        T2 --> T3["Performs Repair or Waits for Parts<br/>(No Formal 'On Hold' Tracking)"]
        T3 --> T4["Reports Completion Verbally at End of Shift<br/>(Resolution Time Not Standardized)"]
    end

    subgraph MGR["Facilities Manager"]
        M1["Requests Weekly Status Summary"] --> M2["Receives Incomplete Manual Spreadsheet<br/>(Cannot Measure SLA Compliance or Trends)"]
    end

    E2 --> C1
    E4 --> C7
    C6 --> T1
    T4 --> C7
    C7 -.-> M1
```

---

## 3. Identified AS-IS Process Bottlenecks
| Step | Pain Point | Business Impact |
| :--- | :--- | :--- |
| **Intake (`E2` -> `C1`)** | Multi-channel informal submission (phone, email, verbal) | Missed complaints and duplicate logging |
| **Triage (`C2` -> `C3`)** | Missing building, floor, category, or visual proof | Extra back-and-forth calls delaying dispatch |
| **Dispatch (`C5` -> `C6`)** | Manual technician availability checks without workload view | Slow assignment times and uneven technician utilization |
| **Tracking (`E3` -> `E4`)** | No unique Ticket ID or status portal | High repeat inquiry burden on Coordinator |
| **Closure & Audit (`T4` -> `M2`)** | Verbal completion updates and no SLA deadline tracking | Undetected SLA breaches and lack of management KPIs |
