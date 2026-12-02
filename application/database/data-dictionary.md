# Data Dictionary — Smart Building Service Management System

> **Database**: SQLite (`application/database/sbsm.db`) | **Schema**: `application/database/schema.sql`

---

## 1. `Users`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | `INTEGER` | `PK, AUTOINCREMENT` | Unique internal user identifier |
| `full_name` | `TEXT` | `NOT NULL` | Display name of staff/occupant |
| `email` | `TEXT` | `NOT NULL, UNIQUE` | Login email address |
| `password_hash` | `TEXT` | `NOT NULL` | Salted PBKDF2-HMAC-SHA256 hash (`salt$hash`) |
| `role` | `TEXT` | `NOT NULL, CHECK(...)` | One of `Employee`, `Coordinator`, `Technician`, `Manager`, `Admin` |
| `department` | `TEXT` | Nullable | Organizational department |
| `phone` | `TEXT` | Nullable | Simulated contact extension/number |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | `1` = Active, `0` = Deactivated |
| `created_at` | `TEXT` | `NOT NULL` | ISO-8601 creation timestamp |

## 2. `Buildings` & 3. `Floors`
- **`Buildings`**: `building_id` (`TEXT PK`, e.g. `BLD-01`), `building_name` (`TEXT UNIQUE`), `location_zone` (`TEXT`), `total_floors` (`INTEGER`), `is_active` (`INTEGER`).
- **`Floors`**: `floor_id` (`INTEGER PK`), `building_id` (`TEXT FK -> Buildings`), `floor_code` (`TEXT`, e.g. `B1`, `G`, `F01`), `floor_name` (`TEXT`). Unique `(building_id, floor_code)`.

## 4. `IssueCategories` & 5. `SLARules`
- **`IssueCategories`**: `category_id` (`TEXT PK`, `CAT-01`..`CAT-07`), `category_name` (`TEXT UNIQUE`), `description` (`TEXT`), `is_active` (`INTEGER`).
- **`SLARules`**: `priority` (`TEXT PK`: `Critical`, `High`, `Medium`, `Low`), `assignment_sla_hours` (`INTEGER`), `resolution_sla_hours` (`INTEGER`), `description` (`TEXT`), `updated_at` (`TEXT`).

## 6. `Technicians`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `technician_id` | `TEXT` | `PK` | Business technician ID (`TECH-01`..`TECH-06`) |
| `user_id` | `INTEGER` | `FK -> Users(user_id), UNIQUE` | Links technician profile to login account |
| `specialty` | `TEXT` | `NOT NULL` | Primary maintenance trade |
| `shift_window` | `TEXT` | `NOT NULL` | Working shift window |
| `is_available` | `INTEGER` | `NOT NULL, DEFAULT 1` | Active dispatch availability flag |

## 7. `MaintenanceRequests` (Core Fact Entity)
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `request_id` | `INTEGER` | `PK, AUTOINCREMENT` | Surrogate integer key |
| `ticket_id` | `TEXT` | `NOT NULL, UNIQUE` | Public Ticket ID (`SBSM-YYYY-NNNN`) |
| `requester_id` | `INTEGER` | `FK -> Users(user_id)` | Employee who submitted request |
| `building_id` | `TEXT` | `FK -> Buildings` | Target building |
| `floor_id` | `INTEGER` | `FK -> Floors` | Target floor within building |
| `category_id` | `TEXT` | `FK -> IssueCategories` | Maintenance category (`CAT-01`..`CAT-07`) |
| `priority` | `TEXT` | `FK -> SLARules` | `Critical`, `High`, `Medium`, `Low` |
| `title` | `TEXT` | `NOT NULL` | Concise issue summary |
| `description` | `TEXT` | `NOT NULL` | Detailed complaint (>= 15 chars in app) |
| `photo_path` | `TEXT` | Nullable | Relative path to uploaded image |
| `status` | `TEXT` | `CHECK(...)` | `Open`, `Assigned`, `In Progress`, `On Hold`, `Resolved`, `Closed` |
| `assigned_technician_id` | `TEXT` | `FK -> Technicians` (Nullable) | Currently assigned technician |
| `created_at` | `TEXT` | `NOT NULL` | Submission timestamp (`YYYY-MM-DD HH:MM:SS`) |
| `assigned_at` | `TEXT` | Nullable | First technician assignment timestamp |
| `resolved_at` | `TEXT` | Nullable | Completion timestamp (`Resolved`) |
| `closed_at` | `TEXT` | Nullable | Final closure timestamp (`Closed`) |
| `sla_target_hours` | `INTEGER` | `NOT NULL` | Resolution SLA hours applied |
| `sla_due_at` | `TEXT` | `NOT NULL` | Computed SLA deadline (`created_at + sla_target_hours`) |
| `sla_met` | `INTEGER` | `0`, `1`, or `NULL` | `1` if `resolved_at <= sla_due_at`, `0` if breached, `NULL` while open |
| `updated_at` | `TEXT` | `NOT NULL` | Last modification timestamp |

## 8. `Assignments`, 9. `StatusHistory`, 10. `ResolutionRecords`, 11. `Notifications`
- **`Assignments`**: Tracks every assignment/reassignment (`assignment_id`, `request_id`, `technician_id`, `assigned_by`, `assigned_at`, `assignment_note`, `is_current`).
- **`StatusHistory`**: Immutable audit trail (`history_id`, `request_id`, `old_status`, `new_status`, `changed_by`, `changed_at`, `note`).
- **`ResolutionRecords`**: Resolution detail record (`resolution_id`, `request_id UNIQUE`, `technician_id`, `resolution_notes`, `root_cause_tag`, `resolved_at`).
- **`Notifications`**: User notification feed (`notification_id`, `user_id`, `request_id`, `title`, `message`, `is_read`, `created_at`).
