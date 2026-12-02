# Document M: Use Case Specifications

> **Document ID**: `DOC-UC-001` | **Version**: 1.0 (Simulated System Specification) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)

---

## Use Case Index
- `UC-01`: User Login & Role Routing
- `UC-02`: Submit Maintenance Request (with Photo Upload)
- `UC-03`: Track Maintenance Request & View Audit History
- `UC-04`: Triage, Filter & Calibrate Priority
- `UC-05`: Assign / Reassign Maintenance Technician
- `UC-06`: Update Repair Status & Resolve Request
- `UC-07`: Monitor Executive KPIs & Analytics Dashboard
- `UC-08`: Configure Users, Categories & SLA Rules

---

### `UC-01`: User Login & Role Routing
- **Primary Actor**: Any Registered User (Employee, Coordinator, Technician, Manager, Admin)
- **Preconditions**: User account exists and `is_active = 1` in `Users` table.
- **Trigger**: User opens the SBSM application and enters email + password.
- **Main Flow**:
  1. User submits email and password on the login screen.
  2. Backend verifies password hash and active flag.
  3. Backend issues signed JWT/Bearer token with `user_id` and `role`.
  4. Frontend stores session token and opens the role-appropriate dashboard.
- **Alternative Flow**:
  - *A1*: User clicks a Demo Quick-Fill credential button in the portfolio login panel; form populates and signs in cleanly.
- **Exceptions**:
  - *E1*: Incorrect email/password -> HTTP `401 Unauthorized`; inline error shown.
  - *E2*: Account deactivated -> HTTP `403 Forbidden`; "Account inactive, contact administrator" shown.

---

### `UC-02`: Submit Maintenance Request (with Photo Upload)
- **Primary Actor**: Employee (`STK-01`)
- **Preconditions**: Employee is authenticated (`role = Employee`, or any role permitted to raise a ticket).
- **Trigger**: Employee clicks "Submit New Request".
- **Main Flow**:
  1. Employee selects Building (`BLD-01`–`BLD-04`).
  2. System dynamically filters Floor dropdown to valid floors for that Building.
  3. Employee selects Floor, Issue Category (`CAT-01`–`CAT-07`), Priority (`Critical`–`Low`), enters Description (>= 15 chars), and optionally attaches a photo.
  4. Employee clicks "Submit Request".
  5. System validates inputs, saves image file (if present), generates Ticket ID (`SBSM-YYYY-NNNN`), computes `sla_due_at`, inserts `MaintenanceRequests` (`status = 'Open'`) + `StatusHistory` + Coordinator notification.
  6. System displays confirmation banner with Ticket ID and SLA target.
- **Alternative Flow**:
  - *A1*: Employee submits without photo -> system creates ticket with `attachment_path = NULL`.
- **Exceptions**:
  - *E1*: Description < 15 chars or missing Building/Floor/Category -> HTTP `422/400`; field validation error displayed.
  - *E2*: Attachment exceeds 5 MB or non-image extension -> upload rejected with explicit format/size error.

---

### `UC-03`: Track Maintenance Request & View Audit History
- **Primary Actor**: Employee (`STK-01`)
- **Preconditions**: Employee has submitted at least one ticket.
- **Trigger**: Employee opens "My Requests" and clicks a ticket row.
- **Main Flow**:
  1. System queries tickets filtered by `requester_id = current_user.id`.
  2. Employee views status badge, SLA due indicator, and assigned technician.
  3. Clicking a ticket fetches `StatusHistory` and `ResolutionRecords` (if resolved).
- **Exceptions**:
  - *E1*: Employee attempts to request another employee's ticket ID via URL/API -> HTTP `403 Forbidden`.

---

### `UC-04`: Triage, Filter & Calibrate Priority
- **Primary Actor**: Facilities Coordinator (`STK-02`)
- **Preconditions**: Coordinator is authenticated; requests exist in system.
- **Trigger**: Coordinator opens the Coordinator Queue to inspect incoming requests.
- **Main Flow**:
  1. System loads all requests across all buildings.
  2. Coordinator filters by `Status = Open`, `Priority`, `Building`, `Category`, or `Overdue Only`.
  3. Coordinator inspects ticket description and photo.
  4. If employee misclassified severity, Coordinator updates Priority and enters rationale.
  5. System updates `priority`, recalculates `sla_due_at`, and appends `StatusHistory`.
- **Exceptions**:
  - *E1*: Priority calibration attempted on a `Closed` ticket -> rejected with validation message.

---

### `UC-05`: Assign / Reassign Maintenance Technician
- **Primary Actor**: Facilities Coordinator (`STK-02`)
- **Preconditions**: Ticket is in active state (`Open`, `Assigned`, `In Progress`, `On Hold`); active technicians exist.
- **Trigger**: Coordinator clicks "Assign Technician" on a ticket.
- **Main Flow**:
  1. System displays active technicians along with their specialty and current open ticket count.
  2. Coordinator chooses a technician and optional assignment note.
  3. System inserts an `Assignments` record, updates `assigned_technician_id`, sets `assigned_at` (if null), transitions `Open` -> `Assigned`, logs `StatusHistory`, and notifies Technician and Employee.
- **Alternative Flow**:
  - *A1 (Reassignment)*: Ticket is already `Assigned`/`On Hold`; Coordinator selects a new technician -> previous assignment marked inactive, new `Assignments` row inserted, `StatusHistory` records reassignment.
- **Exceptions**:
  - *E1*: Selected technician is inactive -> HTTP `400 Bad Request`.

---

### `UC-06`: Update Repair Status & Resolve Request
- **Primary Actor**: Maintenance Technician (`STK-03`)
- **Preconditions**: Ticket is assigned to the logged-in Technician.
- **Trigger**: Technician opens "My Tasks" and selects a ticket to work on.
- **Main Flow**:
  1. Technician moves ticket from `Assigned` to `In Progress`.
  2. After completing repair, Technician selects `Resolved`, enters `resolution_notes` (>= 10 chars), and submits.
  3. System sets `resolved_at = now()`, calculates `sla_met` (`1` if `resolved_at <= sla_due_at` else `0`), inserts `ResolutionRecords`, logs `StatusHistory`, and notifies Requester + Coordinator.
- **Alternative Flow**:
  - *A1 (Parts/Access Delay)*: Technician updates status to `On Hold` with note (e.g., "Awaiting chiller valve part") before resuming `In Progress`.
- **Exceptions**:
  - *E1*: Technician submits `Resolved` with blank or < 10 char notes -> blocked with HTTP `400` and inline error.
  - *E2*: Technician tries to modify a ticket assigned to another technician -> HTTP `403 Forbidden`.

---

### `UC-07`: Monitor Executive KPIs & Analytics Dashboard
- **Primary Actor**: Facilities Manager (`STK-04`)
- **Preconditions**: Manager is authenticated; historical/live tickets exist in database.
- **Trigger**: Manager opens the Management Dashboard.
- **Main Flow**:
  1. System queries summary KPIs (Total, Open, Closed, Avg Assignment Time, Avg Resolution Time, SLA Compliance %, Overdue, Critical Backlog).
  2. System loads chart aggregations (SLA by Priority, Technician Workload, Building Volume, Category Volume, Monthly Trends).
  3. Manager filters by Building or Date window to inspect trends and identify overdue/high-load hotspots.
- **Exceptions**:
  - *E1*: Zero tickets match filter -> dashboard renders `0` / `N/A` gracefully without division-by-zero errors.

---

### `UC-08`: Configure Users, Categories & SLA Rules
- **Primary Actor**: System Administrator (`STK-05`)
- **Preconditions**: Admin is authenticated.
- **Trigger**: Admin opens System Administration panel.
- **Main Flow**:
  1. Admin creates or updates user accounts, roles, active status, and technician specialty.
  2. Admin adds or toggles `IssueCategories`.
  3. Admin modifies `assignment_sla_hours` / `resolution_sla_hours` in `SLARules`.
  4. Subsequent tickets use updated rules immediately.
- **Exceptions**:
  - *E1*: Admin attempts to deactivate their own active Admin account -> prevented to avoid system lockout.
  - *E2*: Invalid SLA hours (`<= 0`) -> rejected with validation error.
