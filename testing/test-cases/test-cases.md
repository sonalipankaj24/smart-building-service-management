# QA Test Cases Specification (`TC-01` – `TC-30`)

> **Linked Artifacts**: Maps directly to `FR-01`–`FR-22` in `DOC-FRS-001` and `DOC-RTM-001`.  
> **Automated Execution Script**: [test_sbsm_e2e.py](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/testing/test-cases/test_sbsm_e2e.py)

| Test ID | Category | Linked FR | Test Case Title | Test Data / Input | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TC-01` | Positive | `FR-01` | Valid role login (all 5 roles) | `employee@apexprop.sim` / `Demo@123`, etc. | HTTP 200, JWT token returned with matching `role` |
| `TC-02` | Negative | `FR-01` | Invalid password login rejected | `employee@apexprop.sim` / `WrongPass` | HTTP 401 Unauthorized, no token issued |
| `TC-03` | Positive | `FR-02`, `FR-04` | Submit valid maintenance request | `BLD-01`, valid floor, `CAT-02`, `High`, title+desc >=15 chars | HTTP 201, unique `SBSM-YYYY-NNNN` ID returned, status `Open` |
| `TC-04` | Negative | `FR-02` | Reject short complaint description | Description = `"Broken AC"` (9 chars < 15) | HTTP 400 validation error blocking submission |
| `TC-05` | Boundary | `FR-02` | Reject mismatched Building/Floor & accept exact 15-char desc | `BLD-01` + floor from `BLD-02`; then valid floor + exact 15-char desc | Mismatched floor returns HTTP 400; exact 15-char desc returns HTTP 201 |
| `TC-06` | Positive | `FR-03` | Upload valid PNG photo attachment | Valid `.png` image <= 5 MB | HTTP 201, `photo_path` saved under `/uploads/` |
| `TC-07` | Negative | `FR-03` | Reject invalid `.exe` attachment & >5 MB file | `malware.exe` or 6 MB `.jpg` payload | HTTP 400 rejecting unsupported extension / oversized file |
| `TC-08` | Positive | `FR-05` | Auto-calculate SLA deadline on creation | `Critical` (4h) vs `Low` (72h) ticket | `sla_target_hours` matches rule & `sla_due_at = created_at + target` |
| `TC-09` | Positive | `FR-06` | Employee views own tickets & audit trail | Logged in as `Priya Nair` (`GET /api/tickets`) | Returns only tickets where `requester_id = Priya`; detail includes `history` |
| `TC-10` | Positive | `FR-07` | Coordinator views full multi-building queue | Logged in as `Ananya Sharma` (`GET /api/tickets`) | Returns tickets across all 4 buildings (`total >= 1250`) |
| `TC-11` | Positive | `FR-08` | Multi-criteria search & filtering | Filter `building_id=BLD-01`, `priority=Critical`, `overdue_only=true` | Only matching Critical overdue tickets in `Apex Tower A` returned |
| `TC-12` | Positive | `FR-09` | Coordinator assigns technician & logs workload | `PATCH /api/tickets/{id}/assign` with `TECH-01` | Status becomes `Assigned`, `assigned_at` set, notification created |
| `TC-13` | Positive | `FR-10` | Coordinator priority override recalculates SLA | `PATCH /api/tickets/{id}/priority` `Low` -> `Critical` | Priority updates to `Critical`, `sla_target_hours=4`, `sla_due_at` recalculated |
| `TC-14` | Boundary | `FR-11` | Overdue flag detection on expired SLA | Active ticket with `sla_due_at` in past vs future | Past-due active ticket returns `is_overdue = True`; future returns `False` |
| `TC-15` | Positive | `FR-12` | Technician views only assigned tasks | Logged in as `TECH-01` (`GET /api/tickets`) | Every returned ticket has `assigned_technician_id == 'TECH-01'` |
| `TC-16` | Positive | `FR-13` | Technician transitions `Assigned -> In Progress -> On Hold` | Valid assigned ticket | HTTP 200 for each step, `StatusHistory` records both transitions |
| `TC-17` | Negative | `FR-13` | Reject invalid status & editing Closed ticket | Status = `'Deleted'`; or updating a `'Closed'` ticket | HTTP 400 rejecting invalid status / terminal modification |
| `TC-18` | Negative | `FR-14` | Reject `Resolved` without >=10 char resolution notes | `status='Resolved'`, `resolution_notes='Fixed'` (5 chars) | HTTP 400 requiring >= 10 characters |
| `TC-19` | Positive | `FR-14` | Resolve ticket with valid notes & stamp SLA | `status='Resolved'`, 25-char `resolution_notes` | HTTP 200, `resolved_at` set, `ResolutionRecords` inserted, `sla_met` computed |
| `TC-20` | Positive | `FR-15` | Verify immutable `StatusHistory` sequence | Inspect `GET /api/tickets/{id}` after lifecycle | Chronological entries: `Open -> Assigned -> In Progress -> Resolved` |
| `TC-21` | Positive | `FR-16` | In-app notifications generated & marked read | Technician & Employee check `GET /api/notifications` + `PATCH .../read` | Unread notification created on assign/resolve and flips `is_read = 1` |
| `TC-22` | Positive | `FR-17` | Manager KPI dashboard matches SQL totals | `GET /api/analytics/dashboard` as Manager | Totals, Open, Closed, SLA %, Avg Times match SQL baseline |
| `TC-23` | Positive | `FR-18` | Manager analytics charts return full series | Check `sla_by_priority`, `building_volume`, `category_volume`, `technician_workload`, `monthly_trends` | Non-empty series with 4 buildings, 7 categories, 6 technicians, 13 months |
| `TC-24` | RBAC | `FR-06`, `FR-22` | Employee blocked from viewing another Employee's ticket | Employee 1 requests Employee 2's `ticket_id` | HTTP 403 Forbidden |
| `TC-25` | RBAC | `FR-12`, `FR-22` | Technician blocked from updating unassigned ticket | `TECH-01` tries `PATCH /status` on `TECH-02`'s ticket | HTTP 403 Forbidden |
| `TC-26` | Positive | `FR-19` | Admin creates new Technician user & verifies login | `POST /api/admin/users` (`role='Technician'`) | HTTP 201, `TECH-07` created and new user can log in |
| `TC-27` | Positive | `FR-20` | Admin creates & toggles Issue Category | `POST /api/admin/categories` + `PATCH` disable | HTTP 201, appears in `/api/meta` when active, hidden when disabled |
| `TC-28` | Positive | `FR-21` | Admin updates SLA Rule & new ticket uses new target | Update `Medium` resolution SLA `24 -> 18`, create `Medium` ticket | New ticket receives `sla_target_hours = 18` |
| `TC-29` | RBAC | `FR-22` | Non-Admin blocked from Admin endpoints | Employee, Coordinator, Manager call `/api/admin/users` | HTTP 403 Forbidden for all non-Admin roles |
| `TC-30` | RBAC | `FR-22` | Employee blocked from Coordinator `/assign` & Manager `/analytics/dashboard` | Employee token calls `/assign` and `/analytics/dashboard` | HTTP 403 Forbidden |
