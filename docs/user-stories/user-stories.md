# Document K: User Stories & Acceptance Criteria

> **Document ID**: `DOC-US-001` | **Version**: 1.0 (Simulated Agile Backlog) | **Organization**: Apex Commercial Properties Pvt. Ltd. (Fictional)

---

### `US-01`: Role-Based Portal Login (`FR-01`)
**As a** registered user (Employee, Coordinator, Technician, Manager, or Admin),  
**I want** to log in securely with my email and password,  
**So that** I access only the tools and data relevant to my role.
- **Acceptance Criteria**:
  - **Given** valid credentials for an active account, **when** I submit the login form, **then** the system authenticates me, stores a Bearer token, and routes me to my role's home view.
  - **Given** an invalid password or deactivated account, **when** I attempt login, **then** an explicit error message is displayed and no session is created.

### `US-02`: Submit Structured Maintenance Request (`FR-02`, `FR-04`, `FR-05`)
**As an** Employee,  
**I want** to submit a maintenance complaint by selecting Building, Floor, Issue Category, Priority, and entering a clear description,  
**So that** the facilities team receives complete information and I get an instant Ticket ID.
- **Acceptance Criteria**:
  - **Given** I select a Building (e.g., `Apex Tower A`), **when** the Floor dropdown loads, **then** only floors belonging to `Apex Tower A` (`B1`, `G`, `F01`–`F08`) are selectable.
  - **Given** all mandatory fields are filled and description >= 15 characters, **when** I click Submit, **then** a unique `SBSM-YYYY-NNNN` Ticket ID is generated, `sla_due_at` is calculated from `SLARules`, and initial status is `Open`.
  - **Given** a missing required field or description < 15 characters, **when** I click Submit, **then** inline validation blocks submission and highlights the missing input.

### `US-03`: Upload Fault Photograph (`FR-03`)
**As an** Employee,  
**I want** to attach a photo of the maintenance issue during submission,  
**So that** technicians can visually assess the problem before visiting the floor.
- **Acceptance Criteria**:
  - **Given** I select a valid `.jpg`, `.jpeg`, `.png`, or `.webp` image <= 5 MB, **when** I submit the ticket, **then** the image is saved and rendered on the ticket detail modal.
  - **Given** I attempt to upload an unsupported file (e.g., `.exe` or `.pdf`) or file > 5 MB, **when** uploading, **then** the system rejects the file with a clear error message.

### `US-04`: Track My Maintenance Requests (`FR-06`)
**As an** Employee,  
**I want** to view all requests I have submitted along with their current status, assigned technician, and status history,  
**So that** I don't need to call or email the Facilities Coordinator for updates.
- **Acceptance Criteria**:
  - **Given** I am logged in as an Employee, **when** I open "My Requests", **then** I see only tickets where `requester_id` matches my account, ordered newest first.
  - **Given** I click any ticket, **when** the detail drawer/modal opens, **then** I see the chronological `StatusHistory` audit timeline and resolution notes (if resolved).

### `US-05`: View & Filter All Facilities Requests (`FR-07`, `FR-08`)
**As a** Facilities Coordinator,  
**I want** to view all maintenance requests across all buildings and filter them by status, priority, building, category, overdue status, or search text,  
**So that** I can prioritize urgent issues without hunting through spreadsheets.
- **Acceptance Criteria**:
  - **Given** I am logged in as Coordinator, **when** I apply filters (e.g., `Building = Apex Tower A`, `Priority = Critical`, `Overdue Only = Checked`), **then** the ticket table updates immediately to display matching records.
  - **Given** I type a Ticket ID or keyword in Search, **when** searching, **then** matching tickets by Ticket ID, description, or requester appear.

### `US-06`: Assign Technician with Workload Visibility (`FR-09`)
**As a** Facilities Coordinator,  
**I want** to see each technician's specialty and current open ticket count before assigning a request,  
**So that** I dispatch the right specialist without overloading anyone.
- **Acceptance Criteria**:
  - **Given** an `Open` or `Assigned` ticket, **when** I open the assignment control, **then** each active technician lists their specialty and count of currently open assigned tickets.
  - **Given** I select a technician and click Assign, **when** saved, **then** an `Assignments` record is created, `assigned_at` is set (if first assignment), status becomes `Assigned`, and `StatusHistory` + `Notifications` are logged.

### `US-07`: Calibrate Ticket Priority (`FR-10`)
**As a** Facilities Coordinator,  
**I want** to override an employee's priority selection when justified,  
**So that** genuine safety emergencies receive Critical SLA attention and minor items don't crowd the urgent queue.
- **Acceptance Criteria**:
  - **Given** an active ticket, **when** I change priority (e.g., `Low` -> `Critical`) and submit, **then** the ticket's priority updates, `sla_due_at` recalculates (`created_at + new resolution_sla_hours`), and `StatusHistory` logs the change.

### `US-08`: Identify Overdue Requests (`FR-11`)
**As a** Facilities Coordinator or Facilities Manager,  
**I want** overdue requests to be clearly flagged and filterable,  
**So that** I can escalate SLA breaches immediately.
- **Acceptance Criteria**:
  - **Given** an active ticket whose `sla_due_at` is earlier than the current timestamp, **when** displayed in queues or dashboards, **then** an `OVERDUE` badge appears and the `Overdue Only` filter includes it.

### `US-09`: View Assigned Technician Tasks (`FR-12`)
**As a** Maintenance Technician,  
**I want** to view a focused list of only the tickets assigned to me with location, photo, and SLA due time,  
**So that** I can plan my floor visits efficiently.
- **Acceptance Criteria**:
  - **Given** I am logged in as Technician, **when** I open "My Tasks", **then** only tickets currently assigned to my technician profile are listed.

### `US-10`: Update Repair Lifecycle Status (`FR-13`)
**As a** Maintenance Technician,  
**I want** to update my assigned ticket status to `In Progress` or `On Hold` with an optional note,  
**So that** the Coordinator and Employee know when work starts or why it is paused.
- **Acceptance Criteria**:
  - **Given** a ticket assigned to me in `Assigned` status, **when** I move it to `In Progress` or `On Hold`, **then** the status updates and `StatusHistory` logs the timestamp and my user ID.
  - **Given** a ticket NOT assigned to me, **when** I attempt to update it via API, **then** the server returns `403 Forbidden`.

### `US-11`: Resolve Ticket with Mandatory Resolution Notes (`FR-14`)
**As a** Maintenance Technician,  
**I want** to record resolution notes when marking a ticket `Resolved`,  
**So that** root fixes are documented and SLA completion is accurately timestamped.
- **Acceptance Criteria**:
  - **Given** I choose status `Resolved` with `resolution_notes` < 10 characters, **when** I submit, **then** validation blocks the update and prompts for detailed resolution notes.
  - **Given** valid `resolution_notes` >= 10 characters, **when** I submit `Resolved`, **then** `resolved_at` is stamped, `ResolutionRecords` is saved, `sla_met` is computed (`resolved_at <= sla_due_at`), and the requester is notified.

### `US-12`: View Immutable Audit History (`FR-15`)
**As a** Facilities Manager or Coordinator,  
**I want** to view a timestamped audit trail of every assignment, priority override, and status change on a ticket,  
**So that** accountability disputes can be resolved objectively.
- **Acceptance Criteria**:
  - **Given** any ticket with lifecycle events, **when** viewing its details, **then** all `StatusHistory` entries appear in chronological order with actor name, role, old/new status, note, and timestamp.

### `US-13`: Receive & Read In-App Notifications (`FR-16`)
**As an** Employee or Technician,  
**I want** to receive in-app notifications when my ticket is assigned, updated, or resolved,  
**So that** I stay informed automatically.
- **Acceptance Criteria**:
  - **Given** a Coordinator assigns a ticket to me (Technician) or a Technician resolves my ticket (Employee), **when** I check my notification bell, **then** the unread notification appears and can be marked as read.

### `US-14`: Monitor Executive KPIs (`FR-17`)
**As a** Facilities Manager,  
**I want** to view portfolio KPIs (Total, Open, Closed, Avg Assignment Time, Avg Resolution Time, SLA Compliance %, Overdue, Critical Backlog),  
**So that** I can evaluate operational performance at a glance.
- **Acceptance Criteria**:
  - **Given** I am logged in as Manager (or Admin), **when** I open the Management Dashboard, **then** all 8 KPI metrics compute accurately from the live SQLite database using the canonical definitions in `RULE-08`.

### `US-15`: Analyze SLA, Workload & Building/Category Trends (`FR-18`)
**As a** Facilities Manager,  
**I want** interactive charts showing SLA compliance by priority, technician workload, building volume, category volume, and monthly trends,  
**So that** I can spot recurring facility defects and balance team capacity.
- **Acceptance Criteria**:
  - **Given** the Management Dashboard loads, **when** charts render, **then** all 5 visualizations display live aggregated numbers matching the database and support building/time filtering.

### `US-16`: Administer Users & Roles (`FR-19`)
**As a** System Administrator,  
**I want** to create new users, assign roles, activate/deactivate accounts, and set technician specialties,  
**So that** staff onboarding and role changes are handled securely.
- **Acceptance Criteria**:
  - **Given** I am logged in as Admin, **when** I create a new Technician user with specialty `HVAC and Air Conditioning`, **then** the user appears in login and Coordinator's technician assignment dropdown.

### `US-17`: Administer Issue Categories (`FR-20`)
**As a** System Administrator,  
**I want** to add, rename, or deactivate maintenance issue categories,  
**So that** the service catalog reflects current building operations.
- **Acceptance Criteria**:
  - **Given** I am Admin, **when** I add or toggle an `IssueCategory`, **then** the Employee submission dropdown reflects active categories immediately.

### `US-18`: Configure Priority SLA Rules & Enforce RBAC (`FR-21`, `FR-22`)
**As a** System Administrator,  
**I want** to configure assignment and resolution SLA hour targets per priority while strictly isolating admin privileges,  
**So that** SLA policies stay aligned with management targets and unauthorized users cannot tamper with rules.
- **Acceptance Criteria**:
  - **Given** I update `Medium` resolution SLA from `24` to `18` hours, **when** a new `Medium` ticket is created, **then** its `sla_due_at` uses `18` hours.
  - **Given** a non-Admin user calls any `/api/admin/*` endpoint, **when** processed, **then** the server returns `403 Forbidden`.
