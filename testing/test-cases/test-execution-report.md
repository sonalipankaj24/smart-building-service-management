# QA Test Execution Report — Smart Building Service Management System

> **Execution Date**: 2026-12-02 | **Test Suite**: [test_sbsm_e2e.py](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/testing/test-cases/test_sbsm_e2e.py) | **Runner**: Python `unittest` + FastAPI `TestClient` against isolated copy of `sbsm.db`  
> **Frontend Build Check**: `npm run build` (`vite build`) -> **PASS** (2,180 modules transformed, built in 18.90s, 0 errors).  
> **Scope Disclosure**: Automated execution verified all 30 API, validation, SLA, RBAC, and KPI reconciliation test cases (`TC-01`–`TC-30`). Interactive browser click-through UAT in Power BI Desktop / browser GUI is left for live user UAT (`uat-sign-off-template.md`).

---

## Execution Summary
- **Total Test Cases**: 30
- **Executed (Automated API + DB)**: 30
- **Passed**: 30
- **Failed**: 0
- **Execution Time**: `2.596s` (`Ran 8 tests in 2.596s — OK`)

---

## Detailed Test Results (`TC-01` – `TC-30`)

| Test ID | Linked FR | Expected Result | Actual Observed Result | Status | Evidence |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-01` | `FR-01` | All 5 roles authenticate with HTTP 200 & role token | All 5 demo accounts returned HTTP 200, matching `role`, and Bearer token | **PASS** | `test_01_valid_role_login_all_5_roles` |
| `TC-02` | `FR-01` | Wrong password returns HTTP 401 | Returned HTTP 401 Unauthorized | **PASS** | `test_02_invalid_password_rejected` |
| `TC-03` | `FR-02`, `FR-04` | Valid submission returns HTTP 201 & `SBSM-YYYY-NNNN` | Returned HTTP 201, `SBSM-2026-...` ID, status `Open` | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-04` | `FR-02` | Description < 15 chars rejected with HTTP 400 | `"Broken AC"` returned HTTP 400 | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-05` | `FR-02` | Cross-building floor rejected (400); 15-char exact accepted (201) | `BLD-01` + `BLD-02` floor returned 400; 15-char desc returned 201 | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-06` | `FR-03` | Valid `.png` photo saved under `/uploads/` | Returned HTTP 201 with `/uploads/req_*.png` | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-07` | `FR-03` | `.exe` file & >5 MB `.jpg` rejected with HTTP 400 | Both `payload.exe` and >5 MB upload returned HTTP 400 | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-08` | `FR-05` | Critical=4h, Low=72h `sla_target_hours` auto-computed | Critical returned `sla_target_hours=4`; Low returned `72` | **PASS** | `test_03_to_08_ticket_creation_validation_photo_sla` |
| `TC-09` | `FR-06` | Employee sees only own tickets | All returned rows had `requester_name == 'Priya Nair'` | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-10` | `FR-07` | Coordinator sees full multi-building queue (`>=1250`) | Returned `total >= 1250` across all buildings | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-11` | `FR-08` | Filter `BLD-01`, `Critical`, `overdue_only=true` | All returned tickets matched `BLD-01`, `Critical`, `is_overdue=True` | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-12` | `FR-09` | Coordinator assigns `TECH-01`, status becomes `Assigned` | Returned HTTP 200 and `status == 'Assigned'` | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-13` | `FR-10` | Priority override `Low -> Critical` updates `sla_target_hours=4` | Returned HTTP 200 and `sla_target_hours == 4` | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-14` | `FR-11` | Future SLA ticket has `is_overdue=False`; past SLA has `True` | Newly created Low ticket returned `is_overdue=False`; overdue query returned `True` | **PASS** | `test_09_to_14_coordinator_triage_filtering_priority_overdue` |
| `TC-15` | `FR-12` | Technician sees only own assigned tasks (`TECH-01`) | All returned tickets had `assigned_technician_id == 'TECH-01'` | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-16` | `FR-13` | Valid transitions `Assigned -> In Progress -> On Hold` succeed | Both PATCH calls returned HTTP 200 | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-17` | `FR-13` | Invalid status `'Deleted'` & editing `'Closed'` rejected (400) | Both invalid requests returned HTTP 400 | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-18` | `FR-14` | `Resolved` with `<10` char notes rejected (400) | `"Fixed"` returned HTTP 400 | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-19` | `FR-14` | `Resolved` with valid notes succeeds & stamps `resolved_at` | Returned HTTP 200 and persisted resolution | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-20` | `FR-15` | `StatusHistory` logs full ordered lifecycle | `['Open','Assigned','In Progress','On Hold','Resolved','Closed']` verified | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-21` | `FR-16` | Notifications generated & marked read | `unread_count >= 1` and `PATCH .../read` returned HTTP 200 | **PASS** | `test_15_to_21_technician_workflow_audit_notifications` |
| `TC-22` | `FR-17` | Manager KPIs match SQLite query counts | API `total_requests` & `open_requests` matched direct SQLite counts | **PASS** | `test_22_23_manager_dashboard_kpis_and_charts` |
| `TC-23` | `FR-18` | Dashboard returns all 5 chart series | Verified 4 priorities, 4 buildings, 7 categories, 6 techs, 13+ months | **PASS** | `test_22_23_manager_dashboard_kpis_and_charts` |
| `TC-24` | `FR-06`, `FR-22` | Employee 1 blocked from Employee 2 ticket (`403`) | Returned HTTP 403 Forbidden | **PASS** | `test_24_25_29_30_rbac_security_boundaries` |
| `TC-25` | `FR-12`, `FR-22` | `TECH-01` blocked from updating another tech's ticket (`403`) | Returned HTTP 403 Forbidden | **PASS** | `test_24_25_29_30_rbac_security_boundaries` |
| `TC-26` | `FR-19` | Admin creates Technician user & new account logs in | HTTP 201 create + HTTP 200 login verified | **PASS** | `test_26_to_28_admin_management_and_sla_rule_effect` |
| `TC-27` | `FR-20` | Admin adds category & toggles active flag | Appeared in `/api/meta` when active, excluded when disabled | **PASS** | `test_26_to_28_admin_management_and_sla_rule_effect` |
| `TC-28` | `FR-21` | Admin updates `Medium` SLA `24h -> 18h` & new ticket uses `18h` | New Medium ticket stamped `sla_target_hours == 18` | **PASS** | `test_26_to_28_admin_management_and_sla_rule_effect` |
| `TC-29` | `FR-22` | Non-Admin roles blocked from `/api/admin/users` (`403`) | Employee, Coordinator, Technician, Manager all received HTTP 403 | **PASS** | `test_24_25_29_30_rbac_security_boundaries` |
| `TC-30` | `FR-22` | Employee blocked from `/assign` & `/analytics/dashboard` (`403`) | Both endpoints returned HTTP 403 Forbidden | **PASS** | `test_24_25_29_30_rbac_security_boundaries` |
