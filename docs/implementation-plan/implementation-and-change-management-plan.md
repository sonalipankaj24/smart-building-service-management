# Document O: Implementation & Change Management Plan

> **Document ID**: `DOC-IMP-001` | **Version**: 1.0 (Simulated Rollout Plan) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)  
> **Disclaimer**: Milestones, timelines, and training schedules below represent a **simulated rollout plan** for portfolio demonstration.

---

## 1. Phased Implementation Roadmap (10-Week Simulated Schedule)

| Phase | Target Weeks | Key Activities & Milestones | Exit Gate |
| :--- | :--- | :--- | :--- |
| **Phase 1: Initiation & Discovery** | Weeks 1–2 | Stakeholder alignment, AS-IS shadowing, JAD workshop, Charter & Business Case sign-off | Approved `DOC-PC-001` & `DOC-BRD-001` |
| **Phase 2: Design & Prototyping** | Weeks 3–4 | Database schema, UI/UX wireframes, RBAC & SLA rules freeze | Wireframe & Schema Sign-off |
| **Phase 3: Build & Data Migration** | Weeks 5–7 | FastAPI + React build, unit/integration testing, seed 4 buildings & master data | Feature-complete Staging Build |
| **Phase 4: QA & UAT** | Week 8 | Execute 30 QA test cases, pilot UAT with Coordinator (`STK-02`) & Technicians (`STK-03`) | Zero Sev-1/Sev-2 Defects; UAT Sign-off |
| **Phase 5: Pilot Rollout (`BLD-01`)** | Week 9 | Soft launch in `Apex Tower A`; parallel phone/portal monitoring; tune workflows | 90%+ portal intake in pilot building |
| **Phase 6: Full Portfolio Go-Live** | Week 10 | Rollout to `BLD-02`, `BLD-03`, `BLD-04`; retire legacy Excel log; hand over to Operations | Go-Live & Hypercare Closure |

---

## 2. RACI Governance Matrix
*(**R** = Responsible, **A** = Accountable, **C** = Consulted, **I** = Informed)*

| Activity | Business Analyst | Facilities Manager (`STK-04`) | Facilities Coordinator (`STK-02`) | Technicians (`STK-03`) | System Admin (`STK-05`) | Employees (`STK-01`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Requirements Elicitation & BRD | **R** | **A** | **C** | **C** | **C** | **C** |
| SLA Rules & Priority Policy | **R** | **A** | **C** | **I** | **C** | **I** |
| System Build & Configuration | **C** | **I** | **C** | **I** | **R/A** | **I** |
| QA Execution & UAT Coordination | **R** | **A** | **R** | **C** | **C** | **I** |
| Staff Training & Job Aids | **R** | **A** | **C** | **I** | **I** | **I** |
| Production Go-Live & RBAC Ops | **I** | **A** | **C** | **I** | **R** | **I** |

---

## 3. Change Management, Communication & Training Plan

### Communication Plan
| Audience | Message Focus | Channel | Timing |
| :--- | :--- | :--- | :--- |
| **All Building Occupants (`STK-01`)** | "Faster, trackable repairs in 60 seconds — submit via SBSM Portal" | Lobby digital screens, QR posters near elevators, launch email | T-7 days & Go-Live Day |
| **Facilities Coordinator (`STK-02`)** | Queue triage rules, priority calibration, redirecting phone callers | 1-on-1 coaching + SOP handbook | T-14 days |
| **Maintenance Technicians (`STK-03`)** | Mobile status updates (`In Progress` / `On Hold` / `Resolved`) | Hands-on floor simulation session | T-10 days |
| **Facilities Manager (`STK-04`)** | Weekly KPI review cadence & Power BI SLA interpretation | Executive walkthrough | T-5 days |

### Training Curriculum
- **Track A (Occupants — 15-min Self-Serve Guide)**: Logging in, selecting Building/Floor, uploading clear photos, tracking Ticket ID.
- **Track B (Coordinator — 90-min Workshop)**: Filtering queues, reading workload counters, reassigning tickets, spotting overdue alerts.
- **Track C (Technicians — 60-min Hands-On Lab)**: Opening My Tasks on tablet/phone, marking `On Hold` with parts note, entering quality resolution notes.
- **Track D (Admin — 60-min Runbook Walkthrough)**: Creating users, toggling categories, updating SLA thresholds safely.

---

## 4. Rollout Risks & Mitigation
| Rollout Risk | Likelihood | Impact | Contingency Action |
| :--- | :--- | :--- | :--- |
| Employees still call the facilities desk during Week 9–10 | High | Medium | Coordinator logs phone calls directly into SBSM on caller's behalf and shares Ticket ID link to build habit |
| Legacy spreadsheet kept alive as a shadow system | Medium | High | Freeze legacy spreadsheet to Read-Only archive on Day 1 of Week 10 Go-Live |
| Technicians skip `In Progress` and jump straight to `Resolved` | Medium | Low | Coach technicians during Week 9 hypercare; allow direct `Assigned -> Resolved` fallback in prototype while encouraging `In Progress` |
