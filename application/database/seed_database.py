"""
Deterministic Synthetic Dataset & SQLite Database Generator
Smart Building Service Management System (SBSM)
Organization: Apex Commercial Properties Pvt. Ltd. (Fictional / Simulated)

Creates:
  1. application/database/sbsm.db (SQLite 3 with 1,250 realistic synthetic tickets + master data)
  2. analytics/dataset/maintenance_requests_synthetic.csv (1,250 rows for Excel & Power BI)
  3. analytics/dataset/dim_*.csv (Normalized dimension tables for Power BI star schema)
"""

import csv
import hashlib
import os
import random
import secrets
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DB_DIR = ROOT_DIR / "application" / "database"
SCHEMA_PATH = DB_DIR / "schema.sql"
DB_PATH = DB_DIR / "sbsm.db"
DATASET_DIR = ROOT_DIR / "analytics" / "dataset"

# Reference snapshot date matching simulated evaluation window
REFERENCE_NOW = datetime(2026, 12, 1, 23, 59, 0)
START_DATE = datetime(2025, 12, 1, 8, 0, 0)
TOTAL_TICKETS = 1250


def hash_password(password: str, salt: str | None = None) -> str:
    """Create salted PBKDF2-HMAC-SHA256 hash stored as salt$hex."""
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${dk.hex()}"


def deterministic_password_hash(password: str, fixed_salt: str) -> str:
    return hash_password(password, salt=fixed_salt)


def main() -> None:
    rng = random.Random(20261201)
    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    cur = conn.cursor()

    # 1. Seed Users (Password for all demo accounts: Demo@123)
    demo_pw = deterministic_password_hash("Demo@123", "sbsm_fixed_salt_01")
    users_seed = [
        # Employees (user_id 1..5)
        ("Priya Nair", "employee@apexprop.sim", demo_pw, "Employee", "Finance & Operations", "ext-2101", 1, "2025-11-15 09:00:00"),
        ("Rahul Verma", "rahul.verma@apexprop.sim", demo_pw, "Employee", "Software Engineering", "ext-2102", 1, "2025-11-15 09:05:00"),
        ("Sneha Kapoor", "sneha.kapoor@apexprop.sim", demo_pw, "Employee", "People & Culture", "ext-2103", 1, "2025-11-15 09:10:00"),
        ("Amit Joshi", "amit.joshi@apexprop.sim", demo_pw, "Employee", "Client Advisory", "ext-2104", 1, "2025-11-15 09:15:00"),
        ("Neha Kulkarni", "neha.kulkarni@apexprop.sim", demo_pw, "Employee", "Legal & Compliance", "ext-2105", 1, "2025-11-15 09:20:00"),
        # Coordinator (user_id 6)
        ("Ananya Sharma", "coordinator@apexprop.sim", demo_pw, "Coordinator", "Facilities Desk", "ext-1001", 1, "2025-11-15 08:30:00"),
        # Technicians (user_id 7..12)
        ("Vikram Rao", "tech.vikram@apexprop.sim", demo_pw, "Technician", "MEP Engineering", "ext-3001", 1, "2025-11-15 08:35:00"),
        ("Ramesh Patel", "tech.ramesh@apexprop.sim", demo_pw, "Technician", "Electrical Ops", "ext-3002", 1, "2025-11-15 08:40:00"),
        ("Suresh Iyer", "tech.suresh@apexprop.sim", demo_pw, "Technician", "Vertical Transport", "ext-3003", 1, "2025-11-15 08:45:00"),
        ("Deepak Singh", "tech.deepak@apexprop.sim", demo_pw, "Technician", "Plumbing & Water", "ext-3004", 1, "2025-11-15 08:50:00"),
        ("Karthik Menon", "tech.karthik@apexprop.sim", demo_pw, "Technician", "Security Systems", "ext-3005", 1, "2025-11-15 08:55:00"),
        ("Manoj Kumar", "tech.manoj@apexprop.sim", demo_pw, "Technician", "Civil & General", "ext-3006", 1, "2025-11-15 08:58:00"),
        # Manager (user_id 13)
        ("Meera Deshmukh", "manager@apexprop.sim", demo_pw, "Manager", "Facilities Management", "ext-1000", 1, "2025-11-15 08:00:00"),
        # Admin (user_id 14)
        ("Arjun Mehta", "admin@apexprop.sim", demo_pw, "Admin", "IT Administration", "ext-4000", 1, "2025-11-15 08:00:00"),
    ]
    cur.executemany(
        "INSERT INTO Users (full_name, email, password_hash, role, department, phone, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        users_seed,
    )

    # 2. Seed Buildings & Floors
    buildings_seed = [
        ("BLD-01", "Apex Tower A", "North Block", 10, 1),
        ("BLD-02", "Apex Tower B", "North Block", 10, 1),
        ("BLD-03", "Horizon Corporate Plaza", "Central Plaza", 7, 1),
        ("BLD-04", "Crest Innovation Hub", "East Wing", 6, 1),
    ]
    cur.executemany(
        "INSERT INTO Buildings (building_id, building_name, location_zone, total_floors, is_active) VALUES (?, ?, ?, ?, ?)",
        buildings_seed,
    )

    building_floor_codes = {
        "BLD-01": ["B1", "G"] + [f"F{i:02d}" for i in range(1, 9)],
        "BLD-02": ["B1", "G"] + [f"F{i:02d}" for i in range(1, 9)],
        "BLD-03": ["G"] + [f"F{i:02d}" for i in range(1, 7)],
        "BLD-04": ["G"] + [f"F{i:02d}" for i in range(1, 6)],
    }

    floors_map: dict[str, list[tuple[int, str]]] = {}
    for bld_id, codes in building_floor_codes.items():
        floors_map[bld_id] = []
        for code in codes:
            fname = "Basement 1" if code == "B1" else ("Ground Floor" if code == "G" else f"Floor {int(code[1:])}")
            cur.execute(
                "INSERT INTO Floors (building_id, floor_code, floor_name) VALUES (?, ?, ?)",
                (bld_id, code, fname),
            )
            floors_map[bld_id].append((cur.lastrowid, code))

    # 3. Seed IssueCategories
    categories_seed = [
        ("CAT-01", "Elevators and Lifts", "Lift cabin faults, leveling issues, door sensors, intercoms", 1),
        ("CAT-02", "HVAC and Air Conditioning", "Chillers, AHUs, thermostats, ductwork, airflow", 1),
        ("CAT-03", "Electrical Systems", "Circuit breakers, UPS, power sockets, distribution panels", 1),
        ("CAT-04", "Plumbing and Water Leakage", "Pipelines, restrooms, drainage blockages, ceiling seepage", 1),
        ("CAT-05", "Lighting", "Corridor fixtures, LED panels, emergency exit signage", 1),
        ("CAT-06", "Access Control", "RFID card readers, turnstiles, magnetic locks, visitor gates", 1),
        ("CAT-07", "General Building Maintenance", "Doors, hinges, ceiling tiles, flooring, workstation fixtures", 1),
    ]
    cur.executemany(
        "INSERT INTO IssueCategories (category_id, category_name, description, is_active) VALUES (?, ?, ?, ?)",
        categories_seed,
    )

    # 4. Seed SLARules
    sla_rules = {
        "Critical": (1, 4, "Immediate safety hazard, trapped elevator, main power/water outage"),
        "High": (2, 12, "Floor-level HVAC outage, active pipe leak, localized power trip"),
        "Medium": (4, 24, "Single-room cooling issue, zone lights, faulty internal badge reader"),
        "Low": (8, 72, "Minor fixture repair, single bulb replacement, cosmetic touch-up"),
    }
    for prio, (a_hrs, r_hrs, desc) in sla_rules.items():
        cur.execute(
            "INSERT INTO SLARules (priority, assignment_sla_hours, resolution_sla_hours, description, updated_at) VALUES (?, ?, ?, ?, ?)",
            (prio, a_hrs, r_hrs, desc, "2025-12-01 00:00:00"),
        )

    # 5. Seed Technicians
    technicians_seed = [
        ("TECH-01", 7, "HVAC and Air Conditioning", "08:00-18:00", 1),
        ("TECH-02", 8, "Electrical Systems", "08:00-18:00", 1),
        ("TECH-03", 9, "Elevators and Lifts", "07:00-17:00", 1),
        ("TECH-04", 10, "Plumbing and Water Leakage", "08:00-18:00", 1),
        ("TECH-05", 11, "Access Control", "09:00-19:00", 1),
        ("TECH-06", 12, "General Building Maintenance", "08:00-18:00", 1),
    ]
    cur.executemany(
        "INSERT INTO Technicians (technician_id, user_id, specialty, shift_window, is_available) VALUES (?, ?, ?, ?, ?)",
        technicians_seed,
    )

    # Helpers for realistic synthetic text & distributions
    building_weights = [("BLD-01", 0.34), ("BLD-02", 0.28), ("BLD-03", 0.22), ("BLD-04", 0.16)]
    category_weights = [
        ("CAT-02", 0.24),  # HVAC
        ("CAT-03", 0.16),  # Electrical
        ("CAT-05", 0.16),  # Lighting
        ("CAT-04", 0.15),  # Plumbing
        ("CAT-06", 0.11),  # Access Control
        ("CAT-07", 0.10),  # General
        ("CAT-01", 0.08),  # Elevators
    ]
    category_to_primary_tech = {
        "CAT-01": "TECH-03",
        "CAT-02": "TECH-01",
        "CAT-03": "TECH-02",
        "CAT-04": "TECH-04",
        "CAT-05": "TECH-02",
        "CAT-06": "TECH-05",
        "CAT-07": "TECH-06",
    }
    all_tech_ids = ["TECH-01", "TECH-02", "TECH-03", "TECH-04", "TECH-05", "TECH-06"]
    tech_names = {
        "TECH-01": "Vikram Rao",
        "TECH-02": "Ramesh Patel",
        "TECH-03": "Suresh Iyer",
        "TECH-04": "Deepak Singh",
        "TECH-05": "Karthik Menon",
        "TECH-06": "Manoj Kumar",
    }
    building_names = dict((b[0], b[1]) for b in buildings_seed)
    category_names = dict((c[0], c[1]) for c in categories_seed)
    employee_ids = [1, 2, 3, 4, 5]
    employee_names = {1: "Priya Nair", 2: "Rahul Verma", 3: "Sneha Kapoor", 4: "Amit Joshi", 5: "Neha Kulkarni"}
    coordinator_id = 6

    templates = {
        "CAT-01": [
            ("Lift cabin door sensor delaying closure", "Passenger lift #2 door photo-sensor triggers repeated reopen cycles during peak morning arrival.", "High", "Cleaned optical door edge sensor and recalibrated door dwell timer."),
            ("Elevator emergency alarm test / cabin halt", "Elevator #1 stopped between floors for 3 minutes with occupants inside before resetting.", "Critical", "Inspected relay board, replaced faulty floor leveling switch, and verified safety interlock."),
            ("Abnormal vibration in lift shaft", "Noticeable shudder when lift decelerates approaching upper landing.", "Medium", "Lubricated guide rails and adjusted counterweight roller tension."),
        ],
        "CAT-02": [
            ("Conference room air conditioning not cooling", "Room temperature remains at 28C despite thermostat set to 21C for past two hours.", "High", "Cleared clogged AHU condensate drain and reset chilled water actuator valve."),
            ("Entire floor HVAC blower tripped", "Supply air stopped across open office bay; air feels stagnant and warm.", "Critical", "Reset tripped VFD overload relay, inspected belt tension, and restored airflow."),
            ("Thermostat display unresponsive", "Wall-mounted digital zone controller blank and unable to adjust fan speed.", "Medium", "Replaced low-voltage control fuse and verified BMS thermostat communication."),
            ("Mild draft noise from ceiling diffuser", "Whistling sound coming from supply diffuser above workstation cluster B.", "Low", "Balanced damper blade angle and secured loose diffuser baffle."),
        ],
        "CAT-03": [
            ("Power socket sparking near pantry counter", "Visible spark and burnt odor when coffee kettle plugged into wall outlet.", "Critical", "Isolated branch circuit MCB, replaced charred 16A socket module, and tested earthing."),
            ("Workstation cluster power circuit tripped", "Row C desks lost power simultaneously; breaker refuses to stay latched.", "High", "Identified faulty surge strip causing ground fault, isolated device, and restored circuit."),
            ("UPS battery fault beep in server closet", "Local floor UPS unit emitting intermittent warning beep on backup battery bank.", "Medium", "Replaced degraded battery cell module and ran 15-minute load transfer check."),
        ],
        "CAT-04": [
            ("Ceiling water seepage near restroom corridor", "Water dripping steadily from false ceiling tile outside west wing washroom.", "Critical", "Shut off isolation valve, tightened leaking chilled-water union joint, and dried area."),
            ("Restroom washbasin tap leaking continuously", "Sensor faucet fails to shut off automatically after handwash, wasting water.", "Medium", "Replaced solenoid diaphragm cartridge and flushed inlet strainer."),
            ("Blocked pantry sink drain", "Greywater backing up slowly in break-room sink during lunch hours.", "High", "Cleared grease trap and hydro-snaked branch drain line; tested full flow."),
            ("Loose toilet flush plate", "Wall-mounted dual flush button sticking on half-flush.", "Low", "Re-seated pneumatic actuator rod and tested flush cycle."),
        ],
        "CAT-05": [
            ("Main lobby corridor lighting bank out", "Six recessed LED troffers along main elevator lobby failed simultaneously.", "High", "Replaced failed LED driver relay in lighting DB and restored corridor illumination."),
            ("Emergency exit sign light extinguished", "Stairwell B exit sign not illuminated during routine floor walk.", "Medium", "Replaced internal NiCd backup battery and LED strip in exit fixture."),
            ("Single overhead LED panel flickering", "Light fixture above bay 14 flickers intermittently causing eye strain.", "Low", "Replaced failing 36W LED driver and secured ceiling grid clip."),
        ],
        "CAT-06": [
            ("Main lobby turnstile gate jammed", "Entry lane #2 RFID turnstile arm locked shut causing morning entry queue.", "Critical", "Cleared jammed optical cam sensor, reset access controller, and verified badge reads."),
            ("Floor entry RFID card reader offline", "Access reader at server/operations door shows red LED and rejects valid badges.", "High", "Re-terminated loose RS-485 data wire and rebooted PoE door controller."),
            ("Magnetic door lock slow to release", "Exit push-button requires multiple presses before mag-lock disengages.", "Medium", "Replaced worn exit release micro-switch and checked fail-safe delay timer."),
        ],
        "CAT-07": [
            ("Hydraulic door closer leaking oil", "Main glass conference door slams shut rapidly due to failed closer seal.", "Medium", "Installed replacement overhead hydraulic door closer and adjusted sweep speed."),
            ("Damaged acoustic ceiling tile", "One ceiling tile sagging near window bay following earlier duct inspection.", "Low", "Replaced 600x600mm mineral fiber tile and leveled T-grid runner."),
            ("Broken workstation drawer lock", "Pedestal cabinet lock cylinder jammed with key stuck inside.", "Low", "Extracted jammed cylinder and installed replacement cam lock set."),
        ],
    }

    priority_by_cat = {
        "CAT-01": [("Critical", 0.25), ("High", 0.35), ("Medium", 0.30), ("Low", 0.10)],
        "CAT-02": [("Critical", 0.10), ("High", 0.32), ("Medium", 0.42), ("Low", 0.16)],
        "CAT-03": [("Critical", 0.18), ("High", 0.34), ("Medium", 0.34), ("Low", 0.14)],
        "CAT-04": [("Critical", 0.14), ("High", 0.30), ("Medium", 0.38), ("Low", 0.18)],
        "CAT-05": [("Critical", 0.04), ("High", 0.18), ("Medium", 0.48), ("Low", 0.30)],
        "CAT-06": [("Critical", 0.15), ("High", 0.35), ("Medium", 0.38), ("Low", 0.12)],
        "CAT-07": [("Critical", 0.02), ("High", 0.10), ("Medium", 0.43), ("Low", 0.45)],
    }

    def weighted_choice(items):
        vals, weights = zip(*items)
        return rng.choices(vals, weights=weights, k=1)[0]

    # Allocate 1,250 tickets across 366 days (Dec 1 2025 .. Dec 1 2026)
    # Last 10 days carry active open backlog (~112 active tickets) + recent resolutions;
    # Earlier months carry historical Resolved/Closed tickets.
    csv_rows = []
    total_days = (REFERENCE_NOW.date() - START_DATE.date()).days  # 365 days

    # Generate creation timestamps sorted chronologically for clean sequential ticket_ids
    creation_times: list[datetime] = []
    for i in range(TOTAL_TICKETS):
        if i < 1120:
            # Spread across Dec 1, 2025 .. Nov 22, 2026 with slight summer bump (Apr-Aug)
            day_offset = rng.randint(0, total_days - 9)
            cand_date = START_DATE + timedelta(days=day_offset)
            # Small seasonal nudge: re-roll 15% of winter dates into Apr-Aug
            if cand_date.month in (12, 1, 2) and rng.random() < 0.18:
                day_offset = rng.randint(121, 270)
                cand_date = START_DATE + timedelta(days=day_offset)
        else:
            # Recent 9-day active window (Nov 23 .. Dec 1, 2026)
            day_offset = rng.randint(total_days - 8, total_days)
            cand_date = START_DATE + timedelta(days=day_offset)

        hour = rng.choices(range(7, 21), weights=[2, 5, 9, 10, 9, 7, 6, 8, 9, 8, 6, 4, 3, 2], k=1)[0]
        minute = rng.randint(0, 59)
        second = rng.randint(0, 59)
        dt = datetime(cand_date.year, cand_date.month, cand_date.day, hour, minute, second)
        if dt > REFERENCE_NOW - timedelta(minutes=30):
            dt = REFERENCE_NOW - timedelta(minutes=rng.randint(35, 240))
        creation_times.append(dt)

    creation_times.sort()

    # Determine status mix in recent window vs historical window
    # Target ~110 open active tickets (Open ~28, Assigned ~26, In Progress ~34, On Hold ~22)
    # and ~1,140 Resolved/Closed tickets
    open_candidate_indices = [idx for idx, dt in enumerate(creation_times) if dt >= datetime(2026, 11, 23, 0, 0, 0)]
    rng.shuffle(open_candidate_indices)
    chosen_open_set = set(open_candidate_indices[:110])

    for idx, created_at in enumerate(creation_times, start=1):
        ticket_id = f"SBSM-{created_at.year}-{idx:04d}"
        bld_id = weighted_choice(building_weights)
        floor_id, floor_code = rng.choice(floors_map[bld_id])
        cat_id = weighted_choice(category_weights)
        tpl_title, tpl_desc, _, tpl_res = rng.choice(templates[cat_id])
        priority = weighted_choice(priority_by_cat[cat_id])
        requester_id = rng.choice(employee_ids)

        a_sla_hrs, r_sla_hrs, _ = sla_rules[priority]
        sla_due_at = created_at + timedelta(hours=r_sla_hrs)

        title = f"{tpl_title} ({floor_code})"
        description = f"{tpl_desc} Reported at {building_names[bld_id]}, {floor_code}."

        # Pick technician (80% specialty match, 20% cross-assigned)
        primary_tech = category_to_primary_tech[cat_id]
        tech_id = primary_tech if rng.random() < 0.80 else rng.choice(all_tech_ids)

        is_active_open = (idx - 1) in chosen_open_set

        if is_active_open:
            # Split across Open (~25%), Assigned (~24%), In Progress (~31%), On Hold (~20%)
            status = rng.choices(
                ["Open", "Assigned", "In Progress", "On Hold"],
                weights=[0.25, 0.24, 0.31, 0.20],
                k=1,
            )[0]
            if status == "Open":
                assigned_tech = None
                assigned_at = None
                updated_at = created_at
            else:
                assigned_tech = tech_id
                assign_delay_mins = rng.randint(15, int(a_sla_hrs * 60 * 1.4))
                assigned_at = min(created_at + timedelta(minutes=assign_delay_mins), REFERENCE_NOW - timedelta(minutes=5))
                if status == "Assigned":
                    updated_at = assigned_at
                else:
                    prog_delay = rng.randint(10, 120)
                    updated_at = min(assigned_at + timedelta(minutes=prog_delay), REFERENCE_NOW - timedelta(minutes=2))

            resolved_at = None
            closed_at = None
            sla_met = None
            resolution_notes = None
        else:
            # Completed ticket: Resolved (~30%) or Closed (~70%)
            status = "Closed" if (created_at < datetime(2026, 11, 20, 0, 0, 0) and rng.random() < 0.78) else "Resolved"
            assigned_tech = tech_id

            # Assignment delay: mostly within assignment SLA, occasionally slower
            if rng.random() < 0.87:
                assign_mins = rng.randint(10, a_sla_hrs * 60)
            else:
                assign_mins = rng.randint(a_sla_hrs * 60 + 5, int(a_sla_hrs * 60 * 2.2))
            assigned_at = created_at + timedelta(minutes=assign_mins)

            # Resolution duration: calibrate realistic SLA compliance (~82% Critical, ~86% High, ~90% Med, ~93% Low)
            target_pass_prob = {"Critical": 0.82, "High": 0.86, "Medium": 0.90, "Low": 0.93}[priority]
            total_sla_mins = r_sla_hrs * 60

            if rng.random() < target_pass_prob and (assigned_at - created_at).total_seconds() / 60 < total_sla_mins - 20:
                max_work_mins = max(20, int(total_sla_mins - (assigned_at - created_at).total_seconds() / 60))
                min_work_mins = min(25, max_work_mins)
                work_mins = rng.randint(min_work_mins, max_work_mins)
            else:
                min_breach = max(30, int(total_sla_mins - (assigned_at - created_at).total_seconds() / 60) + 15)
                max_breach = min_breach + int(total_sla_mins * 0.65)
                work_mins = rng.randint(min_breach, max_breach)

            resolved_at = assigned_at + timedelta(minutes=work_mins)
            if resolved_at > REFERENCE_NOW:
                resolved_at = REFERENCE_NOW - timedelta(minutes=rng.randint(5, 60))
                if resolved_at < assigned_at:
                    assigned_at = created_at + timedelta(minutes=10)
                    resolved_at = assigned_at + timedelta(minutes=15)

            sla_met = 1 if resolved_at <= sla_due_at else 0
            resolution_notes = f"{tpl_res} Verified operational status on {floor_code}."
            if status == "Closed":
                closed_at = min(resolved_at + timedelta(minutes=rng.randint(30, 360)), REFERENCE_NOW)
                updated_at = closed_at
            else:
                closed_at = None
                updated_at = resolved_at

        created_str = created_at.strftime("%Y-%m-%d %H:%M:%S")
        assigned_str = assigned_at.strftime("%Y-%m-%d %H:%M:%S") if assigned_at else None
        resolved_str = resolved_at.strftime("%Y-%m-%d %H:%M:%S") if resolved_at else None
        closed_str = closed_at.strftime("%Y-%m-%d %H:%M:%S") if closed_at else None
        sla_due_str = sla_due_at.strftime("%Y-%m-%d %H:%M:%S")
        updated_str = updated_at.strftime("%Y-%m-%d %H:%M:%S")

        cur.execute(
            """
            INSERT INTO MaintenanceRequests (
                ticket_id, requester_id, building_id, floor_id, category_id, priority,
                title, description, photo_path, status, assigned_technician_id,
                created_at, assigned_at, resolved_at, closed_at,
                sla_target_hours, sla_due_at, sla_met, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_id, requester_id, bld_id, floor_id, cat_id, priority,
                title, description, status, assigned_tech,
                created_str, assigned_str, resolved_str, closed_str,
                r_sla_hrs, sla_due_str, sla_met, updated_str,
            ),
        )
        req_id = cur.lastrowid

        # StatusHistory: Creation event
        cur.execute(
            "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, NULL, 'Open', ?, ?, ?)",
            (req_id, requester_id, created_str, "Request submitted via SBSM portal."),
        )

        # Assignments + StatusHistory for assigned/progressed/resolved tickets
        if assigned_tech and assigned_at:
            cur.execute(
                "INSERT INTO Assignments (request_id, technician_id, assigned_by, assigned_at, assignment_note, is_current) VALUES (?, ?, ?, ?, ?, 1)",
                (req_id, assigned_tech, coordinator_id, assigned_str, f"Dispatched to {tech_names[assigned_tech]}"),
            )
            cur.execute(
                "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, 'Open', 'Assigned', ?, ?, ?)",
                (req_id, coordinator_id, assigned_str, f"Assigned to {tech_names[assigned_tech]}."),
            )
            tech_user_id = 6 + int(assigned_tech.split("-")[1])

            if status in ("In Progress", "On Hold", "Resolved", "Closed"):
                prog_at = assigned_at + timedelta(minutes=10)
                if resolved_at and prog_at >= resolved_at:
                    prog_at = assigned_at + timedelta(minutes=1)
                if prog_at > REFERENCE_NOW:
                    prog_at = updated_at
                cur.execute(
                    "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, 'Assigned', 'In Progress', ?, ?, ?)",
                    (req_id, tech_user_id, prog_at.strftime("%Y-%m-%d %H:%M:%S"), "Technician arrived on site and began inspection."),
                )

            if status == "On Hold":
                cur.execute(
                    "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, 'In Progress', 'On Hold', ?, ?, ?)",
                    (req_id, tech_user_id, updated_str, "Awaiting replacement component from facility store."),
                )

            if status in ("Resolved", "Closed") and resolved_at and resolution_notes:
                cur.execute(
                    "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, 'In Progress', 'Resolved', ?, ?, ?)",
                    (req_id, tech_user_id, resolved_str, resolution_notes),
                )
                cur.execute(
                    "INSERT INTO ResolutionRecords (request_id, technician_id, resolution_notes, root_cause_tag, resolved_at) VALUES (?, ?, ?, ?, ?)",
                    (req_id, assigned_tech, resolution_notes, category_names[cat_id], resolved_str),
                )

            if status == "Closed" and closed_at:
                cur.execute(
                    "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, 'Resolved', 'Closed', ?, ?, ?)",
                    (req_id, coordinator_id, closed_str, "Resolution verified and ticket closed."),
                )

        # Sample Notifications for active recent tickets
        if is_active_open:
            cur.execute(
                "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                (coordinator_id, req_id, f"New {priority} Ticket {ticket_id}", f"{building_names[bld_id]} ({floor_code}): {tpl_title}", created_str),
            )
            if assigned_tech:
                tech_user_id = 6 + int(assigned_tech.split("-")[1])
                cur.execute(
                    "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                    (tech_user_id, req_id, f"Assigned {ticket_id}", f"Please inspect {building_names[bld_id]} {floor_code}: {tpl_title}", assigned_str),
                )

        # Compute analytics helper fields for CSV
        assign_hrs = round((assigned_at - created_at).total_seconds() / 3600, 2) if assigned_at else ""
        res_hrs = round((resolved_at - created_at).total_seconds() / 3600, 2) if resolved_at else ""
        if status in ("Open", "Assigned", "In Progress", "On Hold"):
            is_overdue = 1 if REFERENCE_NOW > sla_due_at else 0
            ticket_group = "Open"
            sla_label = "Breached (Active)" if is_overdue else "Active Within SLA"
        else:
            is_overdue = 1 if (sla_met == 0) else 0
            ticket_group = "Closed"
            sla_label = "Met" if sla_met == 1 else "Breached"

        csv_rows.append({
            "ticket_id": ticket_id,
            "submission_timestamp": created_str,
            "building_id": bld_id,
            "building_name": building_names[bld_id],
            "floor_code": floor_code,
            "category_id": cat_id,
            "category_name": category_names[cat_id],
            "description": description,
            "priority": priority,
            "requester_name": employee_names[requester_id],
            "assigned_technician_id": assigned_tech or "",
            "assigned_technician": tech_names[assigned_tech] if assigned_tech else "",
            "assignment_timestamp": assigned_str or "",
            "status": status,
            "ticket_group": ticket_group,
            "resolution_timestamp": resolved_str or "",
            "sla_target_hours": r_sla_hrs,
            "sla_due_timestamp": sla_due_str,
            "sla_compliance": sla_label,
            "sla_met_flag": sla_met if sla_met is not None else "",
            "is_overdue": is_overdue,
            "assignment_time_hours": assign_hrs,
            "resolution_time_hours": res_hrs,
            "resolution_notes": resolution_notes or "",
        })

    conn.commit()

    # Export main synthetic CSV
    main_csv_path = DATASET_DIR / "maintenance_requests_synthetic.csv"
    with main_csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)

    # Export Dimension CSVs for Power BI Star Schema
    dim_exports = [
        ("dim_buildings.csv", ["building_id", "building_name", "location_zone", "total_floors", "is_active"],
         cur.execute("SELECT building_id, building_name, location_zone, total_floors, is_active FROM Buildings").fetchall()),
        ("dim_categories.csv", ["category_id", "category_name", "description", "is_active"],
         cur.execute("SELECT category_id, category_name, description, is_active FROM IssueCategories").fetchall()),
        ("dim_technicians.csv", ["technician_id", "full_name", "specialty", "shift_window", "is_available"],
         cur.execute("SELECT t.technician_id, u.full_name, t.specialty, t.shift_window, t.is_available FROM Technicians t JOIN Users u ON t.user_id = u.user_id").fetchall()),
        ("dim_sla_rules.csv", ["priority", "assignment_sla_hours", "resolution_sla_hours", "description"],
         cur.execute("SELECT priority, assignment_sla_hours, resolution_sla_hours, description FROM SLARules").fetchall()),
    ]
    for fname, cols, rows in dim_exports:
        with (DATASET_DIR / fname).open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)

    # Print quick summary for verification
    total = cur.execute("SELECT COUNT(*) FROM MaintenanceRequests").fetchone()[0]
    open_cnt = cur.execute("SELECT COUNT(*) FROM MaintenanceRequests WHERE status IN ('Open','Assigned','In Progress','On Hold')").fetchone()[0]
    closed_cnt = cur.execute("SELECT COUNT(*) FROM MaintenanceRequests WHERE status IN ('Resolved','Closed')").fetchone()[0]
    sla_pct = cur.execute("SELECT ROUND(100.0 * SUM(sla_met) / COUNT(*), 2) FROM MaintenanceRequests WHERE sla_met IS NOT NULL").fetchone()[0]
    conn.close()

    print(f"Database created: {DB_PATH}")
    print(f"CSV dataset exported: {main_csv_path}")
    print(f"Summary -> Total: {total} | Open: {open_cnt} | Closed: {closed_cnt} | Closed SLA Compliance: {sla_pct}%")


if __name__ == "__main__":
    main()
