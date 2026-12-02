# Document F: Root Cause Analysis (RCA)

> **Document ID**: `DOC-RCA-001` | **Version**: 1.0 (Simulated Analytical Exercise) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Visual Diagram**: Also rendered as standalone SVG in [fishbone-rca.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/fishbone-rca.svg).

---

## 1. Problem Statement
Apex Commercial Properties Pvt. Ltd. experiences missed or duplicated maintenance requests, delayed technician dispatch, lack of occupant status visibility, and an inability to measure SLA compliance or asset trends across its four office buildings (`BLD-01`–`BLD-04`), because maintenance intake, assignment, and tracking rely on fragmented manual channels and an offline spreadsheet.

---

## 2. 5 Whys Analysis

### Problem Chain A: Delayed Resolution & Undetected SLA Breaches
1. **Why** are maintenance requests frequently delayed past expected resolution windows without early warning?  
   -> *Because Facilities Coordinators and Managers have no automated visibility into ticket age or approaching SLA deadlines.*
2. **Why** do they lack automated visibility into ticket age and deadlines?  
   -> *Because complaints are logged manually in an offline spreadsheet without standardized priority-based SLA timers.*
3. **Why** are complaints still tracked in an offline spreadsheet instead of a unified system?  
   -> *Because ACP lacks a centralized service management platform enforcing structured intake and automated timestamps.*
4. **Why** hasn't structured intake been enforced across buildings?  
   -> *Because employees report issues via phone calls, emails, and verbal walk-ins with no single self-service intake portal.*
5. **Root Cause**: **Absence of a centralized, role-based digital service management platform with standardized intake, automated SLA rules, and real-time audit timestamps.**

### Problem Chain B: Unbalanced Technician Workload & Rework
1. **Why** do technicians arrive at floors unprepared or receive uneven job queues?  
   -> *Because assignments happen verbally with incomplete complaint descriptions and no visibility into each technician's open queue.*
2. **Why** are complaint descriptions incomplete and technician queues invisible?  
   -> *Because phone/email intake lacks mandatory location/category validation and there is no live technician assignment board.*
3. **Root Cause**: **Lack of mandatory intake validation and real-time workload tracking at dispatch.**

---

## 3. Fishbone (Ishikawa) Diagram

```mermaid
flowchart LR
    subgraph PEOPLE["People"]
        P1["Employees call/email informally"]
        P2["No self-service tracking awareness"]
        P3["Technicians update status verbally"]
    end

    subgraph PROCESS["Process"]
        PR1["No standardized intake fields"]
        PR2["Manual availability phone tag"]
        PR3["No formal priority/SLA escalation rule"]
    end

    subgraph TECH["Technology & Tools"]
        T1["Offline single-user spreadsheet"]
        T2["No unique Ticket ID generator"]
        T3["No photo attachment channel"]
    end

    subgraph DATA["Data & Governance"]
        D1["Missing timestamps (assigned/resolved)"]
        D2["Duplicate / missed log entries"]
        D3["No centralized KPI or trend dashboard"]
    end

    EFFECT(("Delayed Maintenance Resolution,<br/>Missed Requests &<br/>Zero SLA Visibility"))

    PEOPLE --> EFFECT
    PROCESS --> EFFECT
    TECH --> EFFECT
    DATA --> EFFECT
```

---

## 4. Root Cause Hypotheses & Validation Evidence Plan
> **Note**: Because this is a simulated case study, the hypotheses below represent analytical propositions that a Business Analyst would test during discovery, along with the synthetic/observational evidence required to validate them.

| Hypothesis ID | Root Cause Hypothesis | Validation Evidence Needed (Planned / Simulated) |
| :--- | :--- | :--- |
| `HYP-01` | Informal phone/email intake causes >= 20% of complaints to lack exact floor, category, or clear symptom details, delaying triage. | Review 30 days of historical coordinator emails/logs and run Observation Checklist tallying clarification callbacks. |
| `HYP-02` | Manual technician availability checks add avoidable assignment latency (pushing average assignment time beyond the proposed 2.0 hr target). | Compare submission-to-dispatch logs during peak morning hours (`09:00–11:00`) via shadowing. |
| `HYP-03` | Absence of live workload visibility causes specialist bottlenecks (e.g., HVAC or Electrical technicians receiving imbalanced active queues). | Audit technician daily job counts across `CAT-01`–`CAT-07` in the synthetic dataset (`Analytics Query 8`). |
| `HYP-04` | Lack of occupant self-service tracking generates unnecessary repeat follow-up calls that consume coordinator triage capacity. | Tally inbound "status check" phone calls/emails during Coordinator desk observation. |
