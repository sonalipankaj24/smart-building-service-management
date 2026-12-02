# Document L: Requirements Traceability Matrix (RTM)

> **Document ID**: `DOC-RTM-001` | **Version**: 2.0 (Updated with Phase 7 Executed Test Results) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)

---

## End-to-End Traceability Matrix (`BR` -> `FR` -> `US` -> `TC` -> `Test Result`)

| Business Req | Functional Req | Req Summary | User Story | Test Case ID(s) | Executed Test Result (Phase 7) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `BR-07` | `FR-01` | Role-based authentication & login routing | `US-01` | `TC-01`, `TC-02` | **PASS** (2/2 Automated API) |
| `BR-01`, `BR-02` | `FR-02` | Structured submission form + validation + cascading floor | `US-02` | `TC-03`, `TC-04`, `TC-05` | **PASS** (3/3 Automated API) |
| `BR-02` | `FR-03` | Optional photo upload & file type/size validation | `US-03` | `TC-06`, `TC-07` | **PASS** (2/2 Automated API) |
| `BR-01`, `BR-04` | `FR-04` | Unique Ticket ID (`SBSM-YYYY-NNNN`) generation | `US-02` | `TC-03` | **PASS** (1/1 Automated API) |
| `BR-05` | `FR-05` | Automated SLA deadline calculation (`sla_due_at`) | `US-02` | `TC-08` | **PASS** (1/1 Automated API) |
| `BR-04` | `FR-06` | Employee "My Requests" tracking & history timeline | `US-04` | `TC-09`, `TC-24` | **PASS** (2/2 Automated API) |
| `BR-01`, `BR-03` | `FR-07` | Coordinator all-requests triage queue | `US-05` | `TC-10` | **PASS** (1/1 Automated API) |
| `BR-03`, `BR-05` | `FR-08` | Multi-criteria search & filtering | `US-05` | `TC-11` | **PASS** (1/1 Automated API) |
| `BR-03` | `FR-09` | Technician assignment & reassignment with workload count | `US-06` | `TC-12` | **PASS** (1/1 Automated API) |
| `BR-03`, `BR-05` | `FR-10` | Coordinator priority calibration & SLA recalculation | `US-07` | `TC-13` | **PASS** (1/1 Automated API) |
| `BR-05` | `FR-11` | Overdue request detection & highlighting | `US-08` | `TC-14` | **PASS** (1/1 Automated API) |
| `BR-03`, `BR-04` | `FR-12` | Technician "My Tasks" queue | `US-09` | `TC-15`, `TC-25` | **PASS** (2/2 Automated API) |
| `BR-04`, `BR-08` | `FR-13` | Technician lifecycle status updates (`In Progress`, `On Hold`, `Resolved`) | `US-10` | `TC-16`, `TC-17` | **PASS** (2/2 Automated API) |
| `BR-02`, `BR-08` | `FR-14` | Mandatory resolution notes & `resolved_at` + `sla_met` | `US-11` | `TC-18`, `TC-19` | **PASS** (2/2 Automated API) |
| `BR-08` | `FR-15` | Immutable `StatusHistory` audit log | `US-12` | `TC-20` | **PASS** (1/1 Automated API) |
| `BR-04` | `FR-16` | In-app notifications & read toggle | `US-13` | `TC-21` | **PASS** (1/1 Automated API) |
| `BR-06` | `FR-17` | Manager KPI dashboard metrics | `US-14` | `TC-22` | **PASS** (1/1 Automated API) |
| `BR-06` | `FR-18` | Manager charts (SLA, workload, building, category, trend) | `US-15` | `TC-23` | **PASS** (1/1 Automated API) |
| `BR-07` | `FR-19` | Admin user & role management | `US-16` | `TC-26` | **PASS** (1/1 Automated API) |
| `BR-07` | `FR-20` | Admin issue category management | `US-17` | `TC-27` | **PASS** (1/1 Automated API) |
| `BR-05`, `BR-07` | `FR-21` | Admin priority SLA rule configuration | `US-18` | `TC-28` | **PASS** (1/1 Automated API) |
| `BR-07` | `FR-22` | Strict server-side RBAC enforcement (HTTP 403) | `US-18` | `TC-24`, `TC-25`, `TC-29`, `TC-30` | **PASS** (4/4 Automated API) |

---

## Coverage & Verification Summary
- **Business Requirements Covered**: 8 / 8 (100%)
- **Functional Requirements Covered**: 22 / 22 (100%)
- **User Stories Mapped**: 18 / 18 (100%)
- **Automated Test Cases Executed**: 30 / 30 Passed (`test_sbsm_e2e.py`, 0 failures)
- **Frontend Production Build**: Passed (`vite build`)
- **Interactive UAT Sign-Off**: Template provided in [uat-sign-off-template.md](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/testing/UAT/uat-sign-off-template.md) (Pending formal stakeholder review — simulated case study).
