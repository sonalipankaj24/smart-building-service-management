# Document D: Requirements Elicitation Plan

> **Document ID**: `DOC-EL-001` | **Version**: 1.0 (Simulated BA Plan) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Disclaimer**: This elicitation plan defines the *planned methodology and instruments* for a simulated Business Analysis engagement. No actual human interviews or workshops were conducted.

---

## 1. Elicitation Strategy Overview
To capture accurate functional, data, and workflow requirements across all five stakeholder groups (`STK-01` to `STK-05`), a blended four-technique elicitation approach is planned:
1. **Structured Interviews** — Deep-dive 1-on-1 sessions with Facilities Manager, Coordinator, and System Admin to uncover SLA policies, escalation rules, and security needs.
2. **Job Shadowing / Observation** — Observing the Facilities Coordinator's desk and Maintenance Technicians during peak morning intake (`09:00–11:00`) to capture undocumented workarounds.
3. **Targeted Questionnaire** — Short 8-question digital survey distributed to Building Occupants (`STK-01`) and Technicians (`STK-03`) for broad pain-point quantification.
4. **Joint Requirements Workshop (JAD)** — Cross-functional 90-minute session to align on standard categories, priority definitions, SLA hours, and TO-BE handoffs.

---

## 2. Stakeholder-Specific Interview Questions

### Facilities Manager (`STK-04` — Meera Deshmukh)
1. Which KPIs do you review weekly vs. monthly to evaluate building service quality?
2. How are `Critical`, `High`, `Medium`, and `Low` priorities currently distinguished, and what resolution SLA targets are contractually or operationally expected?
3. Which building or asset category causes the highest tenant escalation volume today?
4. When a ticket breaches SLA, what escalation action should trigger?

### Facilities Coordinator (`STK-02` — Ananya Sharma)
1. What information is most frequently missing when employees report a complaint via phone or email?
2. How do you currently decide which technician gets assigned to a specific issue (skill, building proximity, current workload)?
3. Under what circumstances do you override an employee's suggested priority?
4. How do you spot duplicate requests (e.g., two occupants reporting the same AC outage on Floor 4)?

### Maintenance Technicians (`STK-03` — Vikram Rao, Ramesh Patel, etc.)
1. What details do you need before walking to a job site so you don't make wasted trips?
2. Why do repairs get delayed or placed `On Hold` (missing parts, locked room, vendor dependency)?
3. What is the fastest way for you to update job status and resolution notes while on the floor?

### Building Occupants / Employees (`STK-01` — Priya Nair, etc.)
1. How long does it currently take to report an issue and hear back with an update?
2. Would uploading a photo from your phone or laptop help explain the problem faster?
3. What status milestones do you expect to see when tracking your ticket?

### System Administrator (`STK-05` — Arjun Mehta)
1. What role permissions must be strictly separated (e.g., preventing Employees from altering SLA rules or viewing other users' admin settings)?
2. How often do issue categories, buildings, or SLA thresholds change?
3. What audit fields (`created_at`, `assigned_at`, `resolved_at`, status history) are required for compliance?

---

## 3. Occupant & Technician Questionnaire (Sample Instrument)
| Q# | Target Group | Question | Response Format |
| :--- | :--- | :--- | :--- |
| Q1 | Occupants | How do you primarily report maintenance issues today? | Multiple Choice (Phone / Email / Walk-in / Chat) |
| Q2 | Occupants | How often do you have to follow up because you received no status update? | Scale (Never / Rarely / Sometimes / Always) |
| Q3 | Occupants | Which building & category issues impact your workday most? | Dropdown + Multi-select |
| Q4 | Occupants | How valuable is photo attachment when submitting a complaint? | Likert 1–5 |
| Q5 | Technicians | How often do you arrive at a location with incomplete or wrong details? | Scale (Never / Rarely / Sometimes / Frequently) |
| Q6 | Technicians | How many active tickets can you realistically manage simultaneously without SLA risk? | Numeric range (1–5, 6–8, 9–12, 12+) |
| Q7 | Technicians | What is the primary reason tickets go `On Hold`? | Multiple Choice (Spare parts / Access / Vendor / Info) |
| Q8 | Both | What single feature would make the new system easiest to adopt? | Open text |

---

## 4. Observation Checklist (AS-IS Desk & Field Shadowing)
- [ ] Time elapsed from phone/email arrival to spreadsheet entry.
- [ ] Number of follow-up calls required per incomplete complaint.
- [ ] Method used to check technician availability (phone call, radio, whiteboard, memory).
- [ ] Frequency of duplicate complaints recorded for the same floor/issue.
- [ ] Delay between physical repair completion and spreadsheet status update.
- [ ] How urgent/safety complaints interrupt standard workflow.

---

## 5. Joint Requirements Workshop (JAD) Agenda (90 Minutes)
| Time | Agenda Item | Lead | Expected Output |
| :--- | :--- | :--- | :--- |
| `00–10 min` | Project Scope & Problem Recap | Business Analyst | Shared agreement on boundaries & objectives |
| `10–30 min` | AS-IS Walkthrough & Pain Points Validation | Coordinator + BA | Validated AS-IS bottlenecks and root causes |
| `30–55 min` | TO-BE Workflow & Status Lifecycle Alignment | BA + All Roles | Signed-off statuses (`Open` -> `Assigned` -> `In Progress` -> `On Hold` -> `Resolved` -> `Closed`) |
| `55–75 min` | Priority Matrix & SLA Target Calibration | Manager + Coordinator | Approved SLA table (`1h/4h`, `2h/12h`, `4h/24h`, `8h/72h`) |
| `75–90 min` | Dashboard KPIs & Next Steps | Manager + BA | Finalized KPI list & wireframe review schedule |

---

## 6. Expected Elicitation Outputs
1. Validated AS-IS workflow diagram (`DOC-PM-ASIS-001`) and Root Cause Analysis (`DOC-RCA-001`).
2. Approved Priority & SLA Matrix (`RULE-01` to `RULE-08`).
3. Traceable Business & Functional Requirements (`BRD` + `FRS`) and User Stories (`US-01`–`US-18`).
4. Agreed KPI definitions for operational and executive reporting.
