"""
FastAPI Backend for Smart Building Service Management System (SBSM)
Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)
"""

from datetime import datetime, timedelta
from pathlib import Path
import secrets
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from auth import create_access_token, get_current_user, hash_password, require_roles, verify_password
from database import get_connection

BACKEND_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BACKEND_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
OPEN_STATUSES = ("Open", "Assigned", "In Progress", "On Hold")
CLOSED_STATUSES = ("Resolved", "Closed")

app = FastAPI(
    title="Smart Building Service Management System API",
    description="Role-based facilities maintenance portal API (Simulated Portfolio Case Study)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def compute_is_overdue(status_val: str, sla_due_at: str, sla_met: Optional[int]) -> bool:
    if status_val in OPEN_STATUSES:
        return now_str() > sla_due_at
    return sla_met == 0


# ---------- Pydantic Schemas ----------
class LoginRequest(BaseModel):
    email: str
    password: str


class AssignTechnicianRequest(BaseModel):
    technician_id: str
    note: Optional[str] = ""


class PriorityUpdateRequest(BaseModel):
    priority: str
    note: Optional[str] = ""


class StatusUpdateRequest(BaseModel):
    status: str
    note: Optional[str] = ""
    resolution_notes: Optional[str] = None
    root_cause_tag: Optional[str] = None


class CreateUserRequest(BaseModel):
    full_name: str = Field(..., min_length=2)
    email: str = Field(..., min_length=5)
    password: str = Field(..., min_length=6)
    role: str
    department: Optional[str] = ""
    phone: Optional[str] = ""
    specialty: Optional[str] = "General Building Maintenance"


class UpdateUserRequest(BaseModel):
    role: Optional[str] = None
    is_active: Optional[int] = None
    department: Optional[str] = None
    specialty: Optional[str] = None


class CreateCategoryRequest(BaseModel):
    category_name: str = Field(..., min_length=3)
    description: Optional[str] = ""


class UpdateCategoryRequest(BaseModel):
    category_name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[int] = None


class UpdateSLARuleRequest(BaseModel):
    assignment_sla_hours: int = Field(..., gt=0, le=168)
    resolution_sla_hours: int = Field(..., gt=0, le=720)
    description: Optional[str] = None


# ---------- Health & Auth ----------
@app.get("/api/health")
def health_check():
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM MaintenanceRequests").fetchone()[0]
        return {"status": "ok", "total_requests": total, "timestamp": now_str()}
    finally:
        conn.close()


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    conn = get_connection()
    try:
        user = conn.execute(
            """
            SELECT u.*, t.technician_id, t.specialty
            FROM Users u
            LEFT JOIN Technicians t ON u.user_id = t.user_id
            WHERE LOWER(u.email) = LOWER(?)
            """,
            (payload.email.strip(),),
        ).fetchone()

        if not user or not verify_password(payload.password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

        if user["is_active"] != 1:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated. Contact System Administrator.",
            )

        token_payload = {
            "user_id": user["user_id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "technician_id": user["technician_id"],
        }
        token = create_access_token(token_payload)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user["role"],
                "department": user["department"],
                "technician_id": user["technician_id"],
                "specialty": user["specialty"],
            },
        }
    finally:
        conn.close()


@app.get("/api/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user


# ---------- Metadata ----------
@app.get("/api/meta")
def get_metadata(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    try:
        buildings = [dict(r) for r in conn.execute("SELECT * FROM Buildings WHERE is_active = 1 ORDER BY building_id").fetchall()]
        floors = [dict(r) for r in conn.execute("SELECT * FROM Floors ORDER BY building_id, floor_id").fetchall()]
        categories = [dict(r) for r in conn.execute("SELECT * FROM IssueCategories WHERE is_active = 1 ORDER BY category_id").fetchall()]
        sla_rules = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM SLARules ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END"
            ).fetchall()
        ]
        return {
            "buildings": buildings,
            "floors": floors,
            "categories": categories,
            "sla_rules": sla_rules,
        }
    finally:
        conn.close()


@app.get("/api/technicians")
def list_technicians(current_user: dict = Depends(require_roles("Coordinator", "Manager", "Admin"))):
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                t.technician_id,
                t.user_id,
                u.full_name,
                u.email,
                t.specialty,
                t.shift_window,
                t.is_available,
                SUM(CASE WHEN mr.status IN ('Assigned', 'In Progress', 'On Hold') THEN 1 ELSE 0 END) AS active_ticket_count,
                SUM(CASE WHEN mr.status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved_ticket_count
            FROM Technicians t
            JOIN Users u ON t.user_id = u.user_id
            LEFT JOIN MaintenanceRequests mr ON t.technician_id = mr.assigned_technician_id
            WHERE u.is_active = 1
            GROUP BY t.technician_id
            ORDER BY active_ticket_count ASC, u.full_name ASC
            """
        ).fetchall()
        return {"technicians": [dict(r) for r in rows]}
    finally:
        conn.close()


# ---------- Tickets ----------
@app.post("/api/tickets", status_code=status.HTTP_201_CREATED)
async def create_ticket(
    building_id: str = Form(...),
    floor_id: int = Form(...),
    category_id: str = Form(...),
    priority: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    photo: Optional[UploadFile] = File(None),
    current_user: dict = Depends(require_roles("Employee", "Coordinator", "Admin")),
):
    title_clean = title.strip()
    desc_clean = description.strip()

    if len(title_clean) < 5:
        raise HTTPException(status_code=400, detail="Issue title must be at least 5 characters.")
    if len(desc_clean) < 15:
        raise HTTPException(status_code=400, detail="Complaint description must be at least 15 characters.")
    if priority not in ("Critical", "High", "Medium", "Low"):
        raise HTTPException(status_code=400, detail="Invalid priority. Must be Critical, High, Medium, or Low.")

    saved_photo_rel: Optional[str] = None
    if photo and photo.filename:
        ext = Path(photo.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported image format. Allowed formats: .jpg, .jpeg, .png, .webp.",
            )
        content = await photo.read()
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=400, detail="Photo file exceeds maximum 5 MB limit.")
        safe_name = f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secrets.token_hex(4)}{ext}"
        (UPLOAD_DIR / safe_name).write_bytes(content)
        saved_photo_rel = f"/uploads/{safe_name}"

    conn = get_connection()
    try:
        bld = conn.execute("SELECT * FROM Buildings WHERE building_id = ? AND is_active = 1", (building_id,)).fetchone()
        if not bld:
            raise HTTPException(status_code=400, detail="Invalid or inactive building selected.")

        flr = conn.execute("SELECT * FROM Floors WHERE floor_id = ? AND building_id = ?", (floor_id, building_id)).fetchone()
        if not flr:
            raise HTTPException(status_code=400, detail="Selected floor does not belong to the chosen building.")

        cat = conn.execute("SELECT * FROM IssueCategories WHERE category_id = ? AND is_active = 1", (category_id,)).fetchone()
        if not cat:
            raise HTTPException(status_code=400, detail="Invalid or inactive issue category selected.")

        sla_rule = conn.execute("SELECT * FROM SLARules WHERE priority = ?", (priority,)).fetchone()
        if not sla_rule:
            raise HTTPException(status_code=400, detail="SLA rule missing for selected priority.")

        created_dt = datetime.now()
        created_str = created_dt.strftime("%Y-%m-%d %H:%M:%S")
        sla_hours = int(sla_rule["resolution_sla_hours"])
        sla_due_str = (created_dt + timedelta(hours=sla_hours)).strftime("%Y-%m-%d %H:%M:%S")

        max_id = conn.execute("SELECT COALESCE(MAX(request_id), 0) FROM MaintenanceRequests").fetchone()[0]
        next_seq = max_id + 1
        ticket_id = f"SBSM-{created_dt.year}-{next_seq:04d}"

        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO MaintenanceRequests (
                ticket_id, requester_id, building_id, floor_id, category_id, priority,
                title, description, photo_path, status, assigned_technician_id,
                created_at, assigned_at, resolved_at, closed_at,
                sla_target_hours, sla_due_at, sla_met, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Open', NULL, ?, NULL, NULL, NULL, ?, ?, NULL, ?)
            """,
            (
                ticket_id,
                current_user["user_id"],
                building_id,
                floor_id,
                category_id,
                priority,
                title_clean,
                desc_clean,
                saved_photo_rel,
                created_str,
                sla_hours,
                sla_due_str,
                created_str,
            ),
        )
        req_id = cur.lastrowid

        cur.execute(
            "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, NULL, 'Open', ?, ?, ?)",
            (req_id, current_user["user_id"], created_str, "Request submitted via SBSM portal."),
        )

        # Notify active coordinators
        coords = cur.execute("SELECT user_id FROM Users WHERE role = 'Coordinator' AND is_active = 1").fetchall()
        for c in coords:
            cur.execute(
                "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                (
                    c["user_id"],
                    req_id,
                    f"New {priority} Request {ticket_id}",
                    f"{bld['building_name']} ({flr['floor_code']}): {title_clean}",
                    created_str,
                ),
            )

        conn.commit()
        return {
            "message": "Maintenance request submitted successfully.",
            "ticket_id": ticket_id,
            "request_id": req_id,
            "status": "Open",
            "sla_target_hours": sla_hours,
            "sla_due_at": sla_due_str,
            "photo_path": saved_photo_rel,
        }
    finally:
        conn.close()


@app.get("/api/tickets")
def list_tickets(
    search: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    priority: Optional[str] = Query(None),
    building_id: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    overdue_only: bool = Query(False),
    limit: int = Query(100, ge=1, le=1500),
    offset: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user),
):
    conn = get_connection()
    try:
        where_clauses = ["1=1"]
        params: list = []

        role = current_user["role"]
        if role == "Employee":
            where_clauses.append("mr.requester_id = ?")
            params.append(current_user["user_id"])
        elif role == "Technician":
            where_clauses.append("mr.assigned_technician_id = ?")
            params.append(current_user.get("technician_id") or "")

        if search and search.strip():
            q = f"%{search.strip()}%"
            where_clauses.append("(mr.ticket_id LIKE ? OR mr.title LIKE ? OR mr.description LIKE ? OR req_u.full_name LIKE ?)")
            params.extend([q, q, q, q])

        if status_filter and status_filter != "ALL":
            if status_filter == "OPEN_GROUP":
                where_clauses.append("mr.status IN ('Open', 'Assigned', 'In Progress', 'On Hold')")
            elif status_filter == "CLOSED_GROUP":
                where_clauses.append("mr.status IN ('Resolved', 'Closed')")
            else:
                where_clauses.append("mr.status = ?")
                params.append(status_filter)

        if priority and priority != "ALL":
            where_clauses.append("mr.priority = ?")
            params.append(priority)

        if building_id and building_id != "ALL":
            where_clauses.append("mr.building_id = ?")
            params.append(building_id)

        if category_id and category_id != "ALL":
            where_clauses.append("mr.category_id = ?")
            params.append(category_id)

        if overdue_only:
            cur_time = now_str()
            where_clauses.append(
                "((mr.status IN ('Open','Assigned','In Progress','On Hold') AND ? > mr.sla_due_at) OR (mr.sla_met = 0))"
            )
            params.append(cur_time)

        where_sql = " AND ".join(where_clauses)

        total_count = conn.execute(
            f"""
            SELECT COUNT(*)
            FROM MaintenanceRequests mr
            JOIN Users req_u ON mr.requester_id = req_u.user_id
            WHERE {where_sql}
            """,
            params,
        ).fetchone()[0]

        rows = conn.execute(
            f"""
            SELECT
                mr.*,
                b.building_name,
                f.floor_code,
                f.floor_name,
                c.category_name,
                req_u.full_name AS requester_name,
                req_u.email AS requester_email,
                tech_u.full_name AS technician_name,
                t.specialty AS technician_specialty,
                rr.resolution_notes
            FROM MaintenanceRequests mr
            JOIN Buildings b ON mr.building_id = b.building_id
            JOIN Floors f ON mr.floor_id = f.floor_id
            JOIN IssueCategories c ON mr.category_id = c.category_id
            JOIN Users req_u ON mr.requester_id = req_u.user_id
            LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
            LEFT JOIN Users tech_u ON t.user_id = tech_u.user_id
            LEFT JOIN ResolutionRecords rr ON mr.request_id = rr.request_id
            WHERE {where_sql}
            ORDER BY mr.created_at DESC, mr.request_id DESC
            LIMIT ? OFFSET ?
            """,
            params + [limit, offset],
        ).fetchall()

        tickets = []
        for r in rows:
            d = dict(r)
            d["is_overdue"] = compute_is_overdue(d["status"], d["sla_due_at"], d["sla_met"])
            tickets.append(d)

        return {"total": total_count, "tickets": tickets}
    finally:
        conn.close()


@app.get("/api/tickets/{ticket_id}")
def get_ticket_detail(ticket_id: str, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT
                mr.*,
                b.building_name,
                f.floor_code,
                f.floor_name,
                c.category_name,
                req_u.full_name AS requester_name,
                req_u.email AS requester_email,
                tech_u.full_name AS technician_name,
                t.specialty AS technician_specialty,
                rr.resolution_notes,
                rr.root_cause_tag
            FROM MaintenanceRequests mr
            JOIN Buildings b ON mr.building_id = b.building_id
            JOIN Floors f ON mr.floor_id = f.floor_id
            JOIN IssueCategories c ON mr.category_id = c.category_id
            JOIN Users req_u ON mr.requester_id = req_u.user_id
            LEFT JOIN Technicians t ON mr.assigned_technician_id = t.technician_id
            LEFT JOIN Users tech_u ON t.user_id = tech_u.user_id
            LEFT JOIN ResolutionRecords rr ON mr.request_id = rr.request_id
            WHERE mr.ticket_id = ?
            """,
            (ticket_id,),
        ).fetchone()

        if not row:
            raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found.")

        role = current_user["role"]
        if role == "Employee" and row["requester_id"] != current_user["user_id"]:
            raise HTTPException(status_code=403, detail="Employees can only view their own requests.")
        if role == "Technician" and row["assigned_technician_id"] != current_user.get("technician_id"):
            raise HTTPException(status_code=403, detail="Technicians can only view requests assigned to them.")

        history = [
            dict(h)
            for h in conn.execute(
                """
                SELECT sh.*, u.full_name AS changed_by_name, u.role AS changed_by_role
                FROM StatusHistory sh
                JOIN Users u ON sh.changed_by = u.user_id
                WHERE sh.request_id = ?
                ORDER BY sh.changed_at ASC, sh.history_id ASC
                """,
                (row["request_id"],),
            ).fetchall()
        ]

        ticket = dict(row)
        ticket["is_overdue"] = compute_is_overdue(ticket["status"], ticket["sla_due_at"], ticket["sla_met"])
        ticket["history"] = history
        return ticket
    finally:
        conn.close()


@app.patch("/api/tickets/{ticket_id}/assign")
def assign_technician(
    ticket_id: str,
    payload: AssignTechnicianRequest,
    current_user: dict = Depends(require_roles("Coordinator", "Admin")),
):
    conn = get_connection()
    try:
        req = conn.execute("SELECT * FROM MaintenanceRequests WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not req:
            raise HTTPException(status_code=404, detail="Ticket not found.")
        if req["status"] in CLOSED_STATUSES:
            raise HTTPException(status_code=400, detail="Cannot assign a Resolved or Closed ticket.")

        tech = conn.execute(
            """
            SELECT t.*, u.full_name, u.is_active
            FROM Technicians t
            JOIN Users u ON t.user_id = u.user_id
            WHERE t.technician_id = ?
            """,
            (payload.technician_id,),
        ).fetchone()
        if not tech or tech["is_active"] != 1:
            raise HTTPException(status_code=400, detail="Selected technician is invalid or inactive.")

        ts = now_str()
        old_status = req["status"]
        new_status = "Assigned" if old_status == "Open" else old_status
        assigned_at = req["assigned_at"] or ts
        note = (payload.note or "").strip() or f"Assigned to {tech['full_name']} ({tech['specialty']})."

        cur = conn.cursor()
        cur.execute("UPDATE Assignments SET is_current = 0 WHERE request_id = ?", (req["request_id"],))
        cur.execute(
            "INSERT INTO Assignments (request_id, technician_id, assigned_by, assigned_at, assignment_note, is_current) VALUES (?, ?, ?, ?, ?, 1)",
            (req["request_id"], payload.technician_id, current_user["user_id"], ts, note),
        )
        cur.execute(
            """
            UPDATE MaintenanceRequests
            SET assigned_technician_id = ?, assigned_at = ?, status = ?, updated_at = ?
            WHERE request_id = ?
            """,
            (payload.technician_id, assigned_at, new_status, ts, req["request_id"]),
        )
        cur.execute(
            "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, ?, ?, ?, ?, ?)",
            (req["request_id"], old_status, new_status, current_user["user_id"], ts, note),
        )

        # Notify Technician & Requester
        cur.execute(
            "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
            (tech["user_id"], req["request_id"], f"New Task {ticket_id}", f"{req['title']} assigned to you.", ts),
        )
        cur.execute(
            "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
            (req["requester_id"], req["request_id"], f"Technician Assigned ({ticket_id})", f"{tech['full_name']} has been assigned to your request.", ts),
        )
        conn.commit()
        return {"message": f"Ticket {ticket_id} assigned to {tech['full_name']}.", "status": new_status, "assigned_at": assigned_at}
    finally:
        conn.close()


@app.patch("/api/tickets/{ticket_id}/priority")
def update_priority(
    ticket_id: str,
    payload: PriorityUpdateRequest,
    current_user: dict = Depends(require_roles("Coordinator", "Admin")),
):
    if payload.priority not in ("Critical", "High", "Medium", "Low"):
        raise HTTPException(status_code=400, detail="Invalid priority value.")
    conn = get_connection()
    try:
        req = conn.execute("SELECT * FROM MaintenanceRequests WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not req:
            raise HTTPException(status_code=404, detail="Ticket not found.")
        if req["status"] in CLOSED_STATUSES:
            raise HTTPException(status_code=400, detail="Cannot change priority on a Resolved or Closed ticket.")

        rule = conn.execute("SELECT * FROM SLARules WHERE priority = ?", (payload.priority,)).fetchone()
        created_dt = datetime.strptime(req["created_at"], "%Y-%m-%d %H:%M:%S")
        new_sla_hours = int(rule["resolution_sla_hours"])
        new_sla_due = (created_dt + timedelta(hours=new_sla_hours)).strftime("%Y-%m-%d %H:%M:%S")
        ts = now_str()
        old_prio = req["priority"]
        note = (payload.note or "").strip() or f"Priority calibrated from {old_prio} to {payload.priority}."

        cur = conn.cursor()
        cur.execute(
            """
            UPDATE MaintenanceRequests
            SET priority = ?, sla_target_hours = ?, sla_due_at = ?, updated_at = ?
            WHERE request_id = ?
            """,
            (payload.priority, new_sla_hours, new_sla_due, ts, req["request_id"]),
        )
        cur.execute(
            "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, ?, ?, ?, ?, ?)",
            (req["request_id"], req["status"], req["status"], current_user["user_id"], ts, note),
        )
        conn.commit()
        return {"message": f"Priority updated to {payload.priority}.", "sla_due_at": new_sla_due, "sla_target_hours": new_sla_hours}
    finally:
        conn.close()


@app.patch("/api/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: str,
    payload: StatusUpdateRequest,
    current_user: dict = Depends(require_roles("Technician", "Coordinator", "Manager", "Admin")),
):
    valid_statuses = ("Assigned", "In Progress", "On Hold", "Resolved", "Closed")
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid target status '{payload.status}'.")

    conn = get_connection()
    try:
        req = conn.execute("SELECT * FROM MaintenanceRequests WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not req:
            raise HTTPException(status_code=404, detail="Ticket not found.")

        role = current_user["role"]
        old_status = req["status"]
        new_status = payload.status

        if old_status == "Closed":
            raise HTTPException(status_code=400, detail="Closed tickets cannot be modified.")

        if role == "Technician":
            if req["assigned_technician_id"] != current_user.get("technician_id"):
                raise HTTPException(status_code=403, detail="You can only update tickets assigned to you.")
            if new_status not in ("Assigned", "In Progress", "On Hold", "Resolved"):
                raise HTTPException(status_code=403, detail="Technicians can update status to Assigned, In Progress, On Hold, or Resolved.")
            if old_status == "Resolved":
                raise HTTPException(status_code=400, detail="Ticket is already Resolved.")
        else:
            # Coordinator / Manager / Admin can close a Resolved ticket
            if new_status != "Closed" or old_status != "Resolved":
                raise HTTPException(status_code=403, detail="Only assigned Technicians update field work statuses; Coordinators/Managers close Resolved tickets.")

        ts = now_str()
        cur = conn.cursor()

        if new_status == "Resolved":
            res_notes = (payload.resolution_notes or payload.note or "").strip()
            if len(res_notes) < 10:
                raise HTTPException(status_code=400, detail="Resolution notes must be at least 10 characters when resolving a ticket.")
            sla_met = 1 if ts <= req["sla_due_at"] else 0
            cur.execute(
                """
                UPDATE MaintenanceRequests
                SET status = 'Resolved', resolved_at = ?, sla_met = ?, updated_at = ?
                WHERE request_id = ?
                """,
                (ts, sla_met, ts, req["request_id"]),
            )
            tech_id = req["assigned_technician_id"] or current_user.get("technician_id")
            cur.execute(
                """
                INSERT OR REPLACE INTO ResolutionRecords (request_id, technician_id, resolution_notes, root_cause_tag, resolved_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (req["request_id"], tech_id, res_notes, payload.root_cause_tag or "Verified Fix", ts),
            )
            cur.execute(
                "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, ?, 'Resolved', ?, ?, ?)",
                (req["request_id"], old_status, current_user["user_id"], ts, res_notes),
            )
            cur.execute(
                "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                (req["requester_id"], req["request_id"], f"Ticket Resolved ({ticket_id})", res_notes, ts),
            )
        elif new_status == "Closed":
            note_txt = (payload.note or "").strip() or "Resolution verified and ticket closed."
            cur.execute(
                "UPDATE MaintenanceRequests SET status = 'Closed', closed_at = ?, updated_at = ? WHERE request_id = ?",
                (ts, ts, req["request_id"]),
            )
            cur.execute(
                "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, ?, 'Closed', ?, ?, ?)",
                (req["request_id"], old_status, current_user["user_id"], ts, note_txt),
            )
        else:
            note_txt = (payload.note or "").strip() or f"Status updated from {old_status} to {new_status}."
            cur.execute(
                "UPDATE MaintenanceRequests SET status = ?, updated_at = ? WHERE request_id = ?",
                (new_status, ts, req["request_id"]),
            )
            cur.execute(
                "INSERT INTO StatusHistory (request_id, old_status, new_status, changed_by, changed_at, note) VALUES (?, ?, ?, ?, ?, ?)",
                (req["request_id"], old_status, new_status, current_user["user_id"], ts, note_txt),
            )
            cur.execute(
                "INSERT INTO Notifications (user_id, request_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                (req["requester_id"], req["request_id"], f"Status Update ({ticket_id})", f"Status is now '{new_status}'.", ts),
            )

        conn.commit()
        return {"message": f"Ticket {ticket_id} updated to {new_status}.", "status": new_status, "updated_at": ts}
    finally:
        conn.close()


# ---------- Notifications ----------
@app.get("/api/notifications")
def get_notifications(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT n.*, mr.ticket_id
            FROM Notifications n
            LEFT JOIN MaintenanceRequests mr ON n.request_id = mr.request_id
            WHERE n.user_id = ?
            ORDER BY n.created_at DESC, n.notification_id DESC
            LIMIT 25
            """,
            (current_user["user_id"],),
        ).fetchall()
        unread = sum(1 for r in rows if r["is_read"] == 0)
        return {"unread_count": unread, "notifications": [dict(r) for r in rows]}
    finally:
        conn.close()


@app.patch("/api/notifications/{notification_id}/read")
def mark_notification_read(notification_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE Notifications SET is_read = 1 WHERE notification_id = ? AND user_id = ?",
            (notification_id, current_user["user_id"]),
        )
        conn.commit()
        return {"message": "Notification marked as read."}
    finally:
        conn.close()


# ---------- Analytics Dashboard ----------
@app.get("/api/analytics/dashboard")
def get_analytics_dashboard(
    building_id: Optional[str] = Query(None),
    current_user: dict = Depends(require_roles("Manager", "Coordinator", "Admin")),
):
    conn = get_connection()
    try:
        b_filter = ""
        params: list = []
        if building_id and building_id != "ALL":
            b_filter = "WHERE mr.building_id = ?"
            params = [building_id]

        cur_time = now_str()

        kpi_row = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_requests,
                SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS open_requests,
                SUM(CASE WHEN mr.status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS closed_requests,
                ROUND(AVG(CASE WHEN mr.assigned_at IS NOT NULL THEN (julianday(mr.assigned_at) - julianday(mr.created_at)) * 24.0 END), 2) AS avg_assignment_hours,
                ROUND(AVG(CASE WHEN mr.resolved_at IS NOT NULL THEN (julianday(mr.resolved_at) - julianday(mr.created_at)) * 24.0 END), 2) AS avg_resolution_hours,
                ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct,
                SUM(CASE WHEN (mr.status IN ('Open','Assigned','In Progress','On Hold') AND ? > mr.sla_due_at) OR mr.sla_met = 0 THEN 1 ELSE 0 END) AS overdue_requests,
                SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') AND ? > mr.sla_due_at THEN 1 ELSE 0 END) AS active_overdue_requests,
                SUM(CASE WHEN mr.priority = 'Critical' AND mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS critical_backlog
            FROM MaintenanceRequests mr
            {b_filter}
            """,
            [cur_time, cur_time] + params,
        ).fetchone()

        sla_by_priority = [
            dict(r)
            for r in conn.execute(
                f"""
                SELECT
                    mr.priority,
                    COUNT(*) AS total_tickets,
                    SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) AS sla_met_count,
                    SUM(CASE WHEN mr.sla_met = 0 THEN 1 ELSE 0 END) AS sla_breached_count,
                    ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
                FROM MaintenanceRequests mr
                {b_filter}
                GROUP BY mr.priority
                ORDER BY CASE mr.priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END
                """,
                params,
            ).fetchall()
        ]

        building_volume = [
            dict(r)
            for r in conn.execute(
                """
                SELECT
                    b.building_id,
                    b.building_name,
                    COUNT(mr.request_id) AS total_requests,
                    SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS open_requests,
                    ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
                FROM Buildings b
                LEFT JOIN MaintenanceRequests mr ON b.building_id = mr.building_id
                GROUP BY b.building_id
                ORDER BY total_requests DESC
                """
            ).fetchall()
        ]

        category_volume = [
            dict(r)
            for r in conn.execute(
                f"""
                SELECT
                    c.category_id,
                    c.category_name,
                    COUNT(mr.request_id) AS total_requests,
                    SUM(CASE WHEN mr.status IN ('Open','Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS open_requests
                FROM IssueCategories c
                LEFT JOIN MaintenanceRequests mr ON c.category_id = mr.category_id {"AND mr.building_id = ?" if params else ""}
                GROUP BY c.category_id
                ORDER BY total_requests DESC
                """,
                params,
            ).fetchall()
        ]

        technician_workload = [
            dict(r)
            for r in conn.execute(
                f"""
                SELECT
                    t.technician_id,
                    u.full_name AS technician_name,
                    t.specialty,
                    SUM(CASE WHEN mr.status IN ('Assigned','In Progress','On Hold') THEN 1 ELSE 0 END) AS active_assigned,
                    SUM(CASE WHEN mr.status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS completed_tickets,
                    COUNT(mr.request_id) AS total_assigned,
                    ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
                FROM Technicians t
                JOIN Users u ON t.user_id = u.user_id
                LEFT JOIN MaintenanceRequests mr ON t.technician_id = mr.assigned_technician_id {"AND mr.building_id = ?" if params else ""}
                GROUP BY t.technician_id
                ORDER BY total_assigned DESC
                """,
                params,
            ).fetchall()
        ]

        monthly_trends = [
            dict(r)
            for r in conn.execute(
                f"""
                SELECT
                    strftime('%Y-%m', mr.created_at) AS month,
                    COUNT(*) AS total_requests,
                    SUM(CASE WHEN mr.status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS closed_requests,
                    ROUND(100.0 * SUM(CASE WHEN mr.sla_met = 1 THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN mr.sla_met IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct,
                    ROUND(AVG(CASE WHEN mr.resolved_at IS NOT NULL THEN (julianday(mr.resolved_at) - julianday(mr.created_at)) * 24.0 END), 2) AS avg_resolution_hours
                FROM MaintenanceRequests mr
                {b_filter}
                GROUP BY strftime('%Y-%m', mr.created_at)
                ORDER BY month ASC
                """,
                params,
            ).fetchall()
        ]

        status_breakdown = [
            dict(r)
            for r in conn.execute(
                f"""
                SELECT mr.status, COUNT(*) AS count
                FROM MaintenanceRequests mr
                {b_filter}
                GROUP BY mr.status
                """,
                params,
            ).fetchall()
        ]

        return {
            "kpis": dict(kpi_row),
            "sla_by_priority": sla_by_priority,
            "building_volume": building_volume,
            "category_volume": category_volume,
            "technician_workload": technician_workload,
            "monthly_trends": monthly_trends,
            "status_breakdown": status_breakdown,
        }
    finally:
        conn.close()


# ---------- Admin Management (Admin Only) ----------
@app.get("/api/admin/users")
def admin_list_users(current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT u.user_id, u.full_name, u.email, u.role, u.department, u.phone, u.is_active, u.created_at,
                   t.technician_id, t.specialty
            FROM Users u
            LEFT JOIN Technicians t ON u.user_id = t.user_id
            ORDER BY u.user_id ASC
            """
        ).fetchall()
        return {"users": [dict(r) for r in rows]}
    finally:
        conn.close()


@app.post("/api/admin/users", status_code=status.HTTP_201_CREATED)
def admin_create_user(payload: CreateUserRequest, current_user: dict = Depends(require_roles("Admin"))):
    if payload.role not in ("Employee", "Coordinator", "Technician", "Manager", "Admin"):
        raise HTTPException(status_code=400, detail="Invalid role specified.")
    conn = get_connection()
    try:
        existing = conn.execute("SELECT user_id FROM Users WHERE LOWER(email) = LOWER(?)", (payload.email.strip(),)).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="A user with this email already exists.")
        ts = now_str()
        pw_hash = hash_password(payload.password)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Users (full_name, email, password_hash, role, department, phone, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
            (payload.full_name.strip(), payload.email.strip(), pw_hash, payload.role, payload.department, payload.phone, ts),
        )
        new_uid = cur.lastrowid
        tech_id = None
        if payload.role == "Technician":
            tech_count = cur.execute("SELECT COUNT(*) FROM Technicians").fetchone()[0]
            tech_id = f"TECH-{tech_count + 1:02d}"
            cur.execute(
                "INSERT INTO Technicians (technician_id, user_id, specialty, shift_window, is_available) VALUES (?, ?, ?, '08:00-18:00', 1)",
                (tech_id, new_uid, payload.specialty or "General Building Maintenance"),
            )
        conn.commit()
        return {"message": "User created successfully.", "user_id": new_uid, "technician_id": tech_id}
    finally:
        conn.close()


@app.patch("/api/admin/users/{user_id}")
def admin_update_user(user_id: int, payload: UpdateUserRequest, current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        target = conn.execute("SELECT * FROM Users WHERE user_id = ?", (user_id,)).fetchone()
        if not target:
            raise HTTPException(status_code=404, detail="User not found.")
        if user_id == current_user["user_id"] and payload.is_active == 0:
            raise HTTPException(status_code=400, detail="Administrators cannot deactivate their own active account.")

        new_role = payload.role if payload.role is not None else target["role"]
        if new_role not in ("Employee", "Coordinator", "Technician", "Manager", "Admin"):
            raise HTTPException(status_code=400, detail="Invalid role specified.")
        new_active = payload.is_active if payload.is_active is not None else target["is_active"]
        new_dept = payload.department if payload.department is not None else target["department"]

        cur = conn.cursor()
        cur.execute(
            "UPDATE Users SET role = ?, is_active = ?, department = ? WHERE user_id = ?",
            (new_role, new_active, new_dept, user_id),
        )
        if new_role == "Technician":
            has_tech = cur.execute("SELECT technician_id FROM Technicians WHERE user_id = ?", (user_id,)).fetchone()
            if not has_tech:
                tech_count = cur.execute("SELECT COUNT(*) FROM Technicians").fetchone()[0]
                cur.execute(
                    "INSERT INTO Technicians (technician_id, user_id, specialty, shift_window, is_available) VALUES (?, ?, ?, '08:00-18:00', 1)",
                    (f"TECH-{tech_count + 1:02d}", user_id, payload.specialty or "General Building Maintenance"),
                )
            elif payload.specialty:
                cur.execute("UPDATE Technicians SET specialty = ? WHERE user_id = ?", (payload.specialty, user_id))
        conn.commit()
        return {"message": "User updated successfully."}
    finally:
        conn.close()


@app.get("/api/admin/categories")
def admin_list_categories(current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM IssueCategories ORDER BY category_id ASC").fetchall()
        return {"categories": [dict(r) for r in rows]}
    finally:
        conn.close()


@app.post("/api/admin/categories", status_code=status.HTTP_201_CREATED)
def admin_create_category(payload: CreateCategoryRequest, current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        cnt = conn.execute("SELECT COUNT(*) FROM IssueCategories").fetchone()[0]
        cat_id = f"CAT-{cnt + 1:02d}"
        conn.execute(
            "INSERT INTO IssueCategories (category_id, category_name, description, is_active) VALUES (?, ?, ?, 1)",
            (cat_id, payload.category_name.strip(), payload.description or ""),
        )
        conn.commit()
        return {"message": "Category created.", "category_id": cat_id}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not create category: {exc}")
    finally:
        conn.close()


@app.patch("/api/admin/categories/{category_id}")
def admin_update_category(category_id: str, payload: UpdateCategoryRequest, current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        cat = conn.execute("SELECT * FROM IssueCategories WHERE category_id = ?", (category_id,)).fetchone()
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found.")
        name = payload.category_name.strip() if payload.category_name else cat["category_name"]
        desc = payload.description if payload.description is not None else cat["description"]
        active = payload.is_active if payload.is_active is not None else cat["is_active"]
        conn.execute(
            "UPDATE IssueCategories SET category_name = ?, description = ?, is_active = ? WHERE category_id = ?",
            (name, desc, active, category_id),
        )
        conn.commit()
        return {"message": "Category updated."}
    finally:
        conn.close()


@app.get("/api/admin/sla-rules")
def admin_get_sla_rules(current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM SLARules ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END"
        ).fetchall()
        return {"sla_rules": [dict(r) for r in rows]}
    finally:
        conn.close()


@app.patch("/api/admin/sla-rules/{priority}")
def admin_update_sla_rule(priority: str, payload: UpdateSLARuleRequest, current_user: dict = Depends(require_roles("Admin"))):
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM SLARules WHERE priority = ?", (priority,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Priority rule not found.")
        conn.execute(
            "UPDATE SLARules SET assignment_sla_hours = ?, resolution_sla_hours = ?, description = ?, updated_at = ? WHERE priority = ?",
            (
                payload.assignment_sla_hours,
                payload.resolution_sla_hours,
                payload.description if payload.description is not None else existing["description"],
                now_str(),
                priority,
            ),
        )
        conn.commit()
        return {"message": f"SLA rules for {priority} updated."}
    finally:
        conn.close()
