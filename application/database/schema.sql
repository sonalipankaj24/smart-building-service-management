-- Smart Building Service Management System (SBSM)
-- Relational SQLite Schema (Normalized 3NF)
-- Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Notifications;
DROP TABLE IF EXISTS ResolutionRecords;
DROP TABLE IF EXISTS StatusHistory;
DROP TABLE IF EXISTS Assignments;
DROP TABLE IF EXISTS MaintenanceRequests;
DROP TABLE IF EXISTS Technicians;
DROP TABLE IF EXISTS SLARules;
DROP TABLE IF EXISTS IssueCategories;
DROP TABLE IF EXISTS Floors;
DROP TABLE IF EXISTS Buildings;
DROP TABLE IF EXISTS Users;

-- 1. Users: Stores all 5 RBAC roles
CREATE TABLE Users (
    user_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name      TEXT    NOT NULL,
    email          TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    role           TEXT    NOT NULL CHECK (role IN ('Employee', 'Coordinator', 'Technician', 'Manager', 'Admin')),
    department     TEXT,
    phone          TEXT,
    is_active      INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at     TEXT    NOT NULL
);

-- 2. Buildings: Commercial office buildings managed by ACP
CREATE TABLE Buildings (
    building_id    TEXT    PRIMARY KEY, -- e.g. BLD-01
    building_name  TEXT    NOT NULL UNIQUE,
    location_zone  TEXT    NOT NULL,
    total_floors   INTEGER NOT NULL CHECK (total_floors > 0),
    is_active      INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- 3. Floors: Floor directory linked to Buildings
CREATE TABLE Floors (
    floor_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    building_id    TEXT    NOT NULL,
    floor_code     TEXT    NOT NULL, -- e.g. B1, G, F01..F08
    floor_name     TEXT    NOT NULL,
    FOREIGN KEY (building_id) REFERENCES Buildings(building_id) ON DELETE CASCADE,
    UNIQUE (building_id, floor_code)
);

-- 4. IssueCategories: Standardized maintenance categories
CREATE TABLE IssueCategories (
    category_id    TEXT    PRIMARY KEY, -- e.g. CAT-01
    category_name  TEXT    NOT NULL UNIQUE,
    description    TEXT,
    is_active      INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- 5. SLARules: Configurable SLA targets by Priority
CREATE TABLE SLARules (
    priority              TEXT    PRIMARY KEY CHECK (priority IN ('Critical', 'High', 'Medium', 'Low')),
    assignment_sla_hours  INTEGER NOT NULL CHECK (assignment_sla_hours > 0),
    resolution_sla_hours  INTEGER NOT NULL CHECK (resolution_sla_hours > 0),
    description           TEXT    NOT NULL,
    updated_at            TEXT    NOT NULL
);

-- 6. Technicians: Specialist profile extending Users (role = 'Technician')
CREATE TABLE Technicians (
    technician_id  TEXT    PRIMARY KEY, -- e.g. TECH-01
    user_id        INTEGER NOT NULL UNIQUE,
    specialty      TEXT    NOT NULL,
    shift_window   TEXT    NOT NULL DEFAULT '08:00-18:00',
    is_available   INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0, 1)),
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- 7. MaintenanceRequests: Core service request entity
CREATE TABLE MaintenanceRequests (
    request_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id               TEXT    NOT NULL UNIQUE, -- e.g. SBSM-2026-0001
    requester_id            INTEGER NOT NULL,
    building_id             TEXT    NOT NULL,
    floor_id                INTEGER NOT NULL,
    category_id             TEXT    NOT NULL,
    priority                TEXT    NOT NULL CHECK (priority IN ('Critical', 'High', 'Medium', 'Low')),
    title                   TEXT    NOT NULL,
    description             TEXT    NOT NULL,
    photo_path              TEXT,
    status                  TEXT    NOT NULL CHECK (status IN ('Open', 'Assigned', 'In Progress', 'On Hold', 'Resolved', 'Closed')),
    assigned_technician_id  TEXT,
    created_at              TEXT    NOT NULL,
    assigned_at             TEXT,
    resolved_at             TEXT,
    closed_at               TEXT,
    sla_target_hours        INTEGER NOT NULL CHECK (sla_target_hours > 0),
    sla_due_at              TEXT    NOT NULL,
    sla_met                 INTEGER CHECK (sla_met IN (0, 1) OR sla_met IS NULL),
    updated_at              TEXT    NOT NULL,
    FOREIGN KEY (requester_id)           REFERENCES Users(user_id),
    FOREIGN KEY (building_id)            REFERENCES Buildings(building_id),
    FOREIGN KEY (floor_id)               REFERENCES Floors(floor_id),
    FOREIGN KEY (category_id)            REFERENCES IssueCategories(category_id),
    FOREIGN KEY (priority)               REFERENCES SLARules(priority),
    FOREIGN KEY (assigned_technician_id) REFERENCES Technicians(technician_id)
);

-- 8. Assignments: Tracks every technician assignment & reassignment
CREATE TABLE Assignments (
    assignment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id      INTEGER NOT NULL,
    technician_id   TEXT    NOT NULL,
    assigned_by     INTEGER NOT NULL,
    assigned_at     TEXT    NOT NULL,
    assignment_note TEXT,
    is_current      INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    FOREIGN KEY (request_id)    REFERENCES MaintenanceRequests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (technician_id) REFERENCES Technicians(technician_id),
    FOREIGN KEY (assigned_by)   REFERENCES Users(user_id)
);

-- 9. StatusHistory: Immutable lifecycle & priority audit log
CREATE TABLE StatusHistory (
    history_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id   INTEGER NOT NULL,
    old_status   TEXT,
    new_status   TEXT    NOT NULL,
    changed_by   INTEGER NOT NULL,
    changed_at   TEXT    NOT NULL,
    note         TEXT,
    FOREIGN KEY (request_id) REFERENCES MaintenanceRequests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (changed_by) REFERENCES Users(user_id)
);

-- 10. ResolutionRecords: Formal completion notes & verification timestamp
CREATE TABLE ResolutionRecords (
    resolution_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id        INTEGER NOT NULL UNIQUE,
    technician_id     TEXT    NOT NULL,
    resolution_notes  TEXT    NOT NULL,
    root_cause_tag    TEXT,
    resolved_at       TEXT    NOT NULL,
    FOREIGN KEY (request_id)    REFERENCES MaintenanceRequests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (technician_id) REFERENCES Technicians(technician_id)
);

-- 11. Notifications: In-app event notifications
CREATE TABLE Notifications (
    notification_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL,
    request_id       INTEGER,
    title            TEXT    NOT NULL,
    message          TEXT    NOT NULL,
    is_read          INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1)),
    created_at       TEXT    NOT NULL,
    FOREIGN KEY (user_id)    REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES MaintenanceRequests(request_id) ON DELETE CASCADE
);

-- Performance Indexes for Analytics & Queue Filtering
CREATE INDEX idx_req_status      ON MaintenanceRequests(status);
CREATE INDEX idx_req_priority    ON MaintenanceRequests(priority);
CREATE INDEX idx_req_building    ON MaintenanceRequests(building_id);
CREATE INDEX idx_req_category    ON MaintenanceRequests(category_id);
CREATE INDEX idx_req_tech        ON MaintenanceRequests(assigned_technician_id);
CREATE INDEX idx_req_created     ON MaintenanceRequests(created_at);
CREATE INDEX idx_req_sla_due     ON MaintenanceRequests(sla_due_at);
CREATE INDEX idx_hist_request    ON StatusHistory(request_id);
CREATE INDEX idx_notif_user_read ON Notifications(user_id, is_read);
