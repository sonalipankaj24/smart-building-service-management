# Test Strategy & Test Plan — Smart Building Service Management System

> **Document ID**: `DOC-TP-001` | **Version**: 1.0 | **Organization**: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)

---

## 1. Test Objectives
Verify that the implemented SBSM web prototype (`application/backend` + `application/frontend` + `application/database/sbsm.db`) satisfies all 22 Functional Requirements (`FR-01`–`FR-22`), Business Rules (`RULE-01`–`RULE-08`), and Non-Functional security/validation controls (`NFR-03`, `NFR-04`, `NFR-06`).

## 2. Test Scope
- **In-Scope**:
  - Role-based authentication (`Employee`, `Coordinator`, `Technician`, `Manager`, `Admin`) and token validation.
  - Ticket creation, cascading floor validation, photo upload validation, Ticket ID generation, and SLA calculation.
  - Coordinator queue filtering, technician assignment/reassignment, priority calibration, and overdue detection.
  - Technician workflow transitions (`In Progress`, `On Hold`, `Resolved`), mandatory resolution notes, `StatusHistory`, and `Notifications`.
  - Management KPI reconciliation against SQL analytics queries.
  - Admin user, category, and SLA rule configuration + strict HTTP `403` RBAC isolation.
  - Production frontend bundle compilation (`vite build`).
- **Out-of-Scope**:
  - Load/stress testing beyond local 1,250-row SQLite dataset.
  - External SMTP/IoT hardware integrations (out of Phase 1 scope).

## 3. Test Types & Environment
- **Automated API & Business Logic Suite**: `pytest` executing `testing/test-cases/test_sbsm_e2e.py` against FastAPI `TestClient` with an isolated temporary copy of `sbsm.db`.
- **Frontend Build Verification**: `npm run build` (`vite build`) verifying React + Tailwind + Recharts bundle compilation.
- **Test Categories Covered (30 Test Cases)**:
  - Positive Functional Tests (`19` cases)
  - Negative Input / Validation Tests (`5` cases)
  - Boundary Tests (`2` cases)
  - Role-Based Access Control (RBAC) Security Tests (`4` cases)

## 4. Entry & Exit Criteria
- **Entry Criteria**: Database seeded (`1,250` rows), backend routes loaded, frontend production build passes.
- **Exit Criteria**: 100% of automated test cases executed with Pass/Fail status and observed evidence logged in `test-execution-report.md` and `DOC-RTM-001`.
