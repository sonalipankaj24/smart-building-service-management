"""
Automated End-to-End QA Test Suite (TC-01 through TC-30)
Runs all 30 test cases against FastAPI TestClient using an isolated temporary copy of sbsm.db.
Run with: python testing/test-cases/test_sbsm_e2e.py
"""

import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "application" / "backend"
SRC_DB = ROOT_DIR / "application" / "database" / "sbsm.db"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


class SBSMAutomatedQASuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp_dir = Path(tempfile.mkdtemp(prefix="sbsm_qa_"))
        cls.test_db = cls.tmp_dir / "sbsm_test.db"
        shutil.copy2(SRC_DB, cls.test_db)
        os.environ["SBSM_DB_PATH"] = str(cls.test_db)

        import main  # noqa: E402
        cls.client = TestClient(main.app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        shutil.rmtree(cls.tmp_dir, ignore_errors=True)

    def login(self, email: str, password: str = "Demo@123"):
        return self.client.post("/api/auth/login", json={"email": email, "password": password})

    def hdr(self, token: str) -> dict:
        return {"Authorization": f"Bearer {token}"}

    def test_01_valid_role_login_all_5_roles(self):
        """TC-01: Verify valid login and role token issuance for all 5 roles."""
        for email, expected_role in [
            ("employee@apexprop.sim", "Employee"),
            ("coordinator@apexprop.sim", "Coordinator"),
            ("tech.vikram@apexprop.sim", "Technician"),
            ("manager@apexprop.sim", "Manager"),
            ("admin@apexprop.sim", "Admin"),
        ]:
            r = self.login(email)
            self.assertEqual(r.status_code, 200)
            body = r.json()
            self.assertEqual(body["user"]["role"], expected_role)
            self.assertTrue(len(body["access_token"]) > 20)

    def test_02_invalid_password_rejected(self):
        """TC-02: Verify invalid password returns 401 Unauthorized."""
        r = self.login("employee@apexprop.sim", "WrongPassword!")
        self.assertEqual(r.status_code, 401)

    def test_03_to_08_ticket_creation_validation_photo_sla(self):
        """TC-03, TC-04, TC-05, TC-06, TC-07, TC-08: Submission, validation, boundary, photo, SLA."""
        emp_token = self.login("employee@apexprop.sim").json()["access_token"]
        hdr = self.hdr(emp_token)
        meta = self.client.get("/api/meta", headers=hdr).json()
        bld1_floors = [f for f in meta["floors"] if f["building_id"] == "BLD-01"]
        bld2_floors = [f for f in meta["floors"] if f["building_id"] == "BLD-02"]

        # TC-04: Reject short description (<15 chars)
        r_short = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld1_floors[0]["floor_id"]),
                "category_id": "CAT-02",
                "priority": "High",
                "title": "Broken AC unit",
                "description": "Broken AC",
            },
        )
        self.assertEqual(r_short.status_code, 400)

        # TC-05a: Reject mismatched Building & Floor
        r_mismatch = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld2_floors[0]["floor_id"]),
                "category_id": "CAT-02",
                "priority": "High",
                "title": "Floor mismatch check",
                "description": "Valid length description exceeding fifteen chars.",
            },
        )
        self.assertEqual(r_mismatch.status_code, 400)

        # TC-05b + TC-03 + TC-08: Exact 15-char boundary + Critical SLA (4h)
        r_ok = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld1_floors[0]["floor_id"]),
                "category_id": "CAT-03",
                "priority": "Critical",
                "title": "Panel Sparking",
                "description": "123456789012345",
            },
        )
        self.assertEqual(r_ok.status_code, 201)
        created = r_ok.json()
        self.assertTrue(created["ticket_id"].startswith("SBSM-"))
        self.assertEqual(created["status"], "Open")
        self.assertEqual(created["sla_target_hours"], 4)

        # TC-07: Reject .exe & >5MB photo upload
        r_bad_ext = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld1_floors[0]["floor_id"]),
                "category_id": "CAT-05",
                "priority": "Low",
                "title": "Bad attachment test",
                "description": "Testing rejection of non-image executable upload.",
            },
            files={"photo": ("payload.exe", b"MZdummy", "application/octet-stream")},
        )
        self.assertEqual(r_bad_ext.status_code, 400)

        r_big = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld1_floors[0]["floor_id"]),
                "category_id": "CAT-05",
                "priority": "Low",
                "title": "Oversized photo test",
                "description": "Testing rejection of image file larger than five MB.",
            },
            files={"photo": ("big.jpg", b"x" * (5 * 1024 * 1024 + 100), "image/jpeg")},
        )
        self.assertEqual(r_big.status_code, 400)

        # TC-06: Upload valid PNG photo
        png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        r_photo = self.client.post(
            "/api/tickets",
            headers=hdr,
            data={
                "building_id": "BLD-01",
                "floor_id": str(bld1_floors[1]["floor_id"]),
                "category_id": "CAT-04",
                "priority": "Low",
                "title": "Restroom tap leaking",
                "description": "Washbasin sensor tap continues dripping after use.",
            },
            files={"photo": ("leak.png", png_bytes, "image/png")},
        )
        self.assertEqual(r_photo.status_code, 201)
        self.assertTrue(r_photo.json()["photo_path"].startswith("/uploads/"))
        self.assertEqual(r_photo.json()["sla_target_hours"], 72)

    def test_09_to_14_coordinator_triage_filtering_priority_overdue(self):
        """TC-09, TC-10, TC-11, TC-12, TC-13, TC-14."""
        emp_token = self.login("employee@apexprop.sim").json()["access_token"]
        coord_token = self.login("coordinator@apexprop.sim").json()["access_token"]

        # TC-09: Employee sees only own tickets
        emp_tickets = self.client.get("/api/tickets?limit=1500", headers=self.hdr(emp_token)).json()["tickets"]
        self.assertGreater(len(emp_tickets), 0)
        self.assertTrue(all(t["requester_name"] == "Priya Nair" for t in emp_tickets))

        # TC-10: Coordinator sees full queue
        coord_res = self.client.get("/api/tickets?limit=50", headers=self.hdr(coord_token)).json()
        self.assertGreaterEqual(coord_res["total"], 1250)

        # TC-11: Multi-criteria filter
        filt = self.client.get(
            "/api/tickets?building_id=BLD-01&priority=Critical&overdue_only=true",
            headers=self.hdr(coord_token),
        ).json()["tickets"]
        for t in filt:
            self.assertEqual(t["building_id"], "BLD-01")
            self.assertEqual(t["priority"], "Critical")
            self.assertTrue(t["is_overdue"])

        # TC-14: Boundary overdue check
        meta = self.client.get("/api/meta", headers=self.hdr(emp_token)).json()
        flr = [f for f in meta["floors"] if f["building_id"] == "BLD-01"][0]["floor_id"]
        new_low = self.client.post(
            "/api/tickets",
            headers=self.hdr(emp_token),
            data={
                "building_id": "BLD-01",
                "floor_id": str(flr),
                "category_id": "CAT-07",
                "priority": "Low",
                "title": "Loose hinge on door",
                "description": "Cabinet door hinge loose in north conference bay.",
            },
        ).json()
        detail_low = self.client.get(f"/api/tickets/{new_low['ticket_id']}", headers=self.hdr(coord_token)).json()
        self.assertFalse(detail_low["is_overdue"])

        # TC-13: Priority override recalculates SLA
        r_prio = self.client.patch(
            f"/api/tickets/{new_low['ticket_id']}/priority",
            headers=self.hdr(coord_token),
            json={"priority": "Critical", "note": "Escalated due to safety risk"},
        )
        self.assertEqual(r_prio.status_code, 200)
        self.assertEqual(r_prio.json()["sla_target_hours"], 4)

        # TC-12: Assign technician
        r_assign = self.client.patch(
            f"/api/tickets/{new_low['ticket_id']}/assign",
            headers=self.hdr(coord_token),
            json={"technician_id": "TECH-01", "note": "Dispatching Vikram immediately"},
        )
        self.assertEqual(r_assign.status_code, 200)
        self.assertEqual(r_assign.json()["status"], "Assigned")

    def test_15_to_21_technician_workflow_audit_notifications(self):
        """TC-15 through TC-21."""
        emp_token = self.login("employee@apexprop.sim").json()["access_token"]
        coord_token = self.login("coordinator@apexprop.sim").json()["access_token"]
        tech_token = self.login("tech.vikram@apexprop.sim").json()["access_token"]

        meta = self.client.get("/api/meta", headers=self.hdr(emp_token)).json()
        flr = [f for f in meta["floors"] if f["building_id"] == "BLD-02"][0]["floor_id"]
        tid = self.client.post(
            "/api/tickets",
            headers=self.hdr(emp_token),
            data={
                "building_id": "BLD-02",
                "floor_id": str(flr),
                "category_id": "CAT-02",
                "priority": "High",
                "title": "AHU cooling failure F02",
                "description": "Air handling unit blowing warm air across east zone.",
            },
        ).json()["ticket_id"]

        self.client.patch(
            f"/api/tickets/{tid}/assign",
            headers=self.hdr(coord_token),
            json={"technician_id": "TECH-01"},
        )

        # TC-15: Technician sees only TECH-01 tickets
        t_list = self.client.get("/api/tickets?limit=200", headers=self.hdr(tech_token)).json()["tickets"]
        self.assertTrue(any(t["ticket_id"] == tid for t in t_list))
        self.assertTrue(all(t["assigned_technician_id"] == "TECH-01" for t in t_list))

        # TC-16: Assigned -> In Progress -> On Hold
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(tech_token), json={"status": "In Progress", "note": "Inspecting AHU"}).status_code,
            200,
        )
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(tech_token), json={"status": "On Hold", "note": "Fetching sensor"}).status_code,
            200,
        )

        # TC-17: Invalid status rejected
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(tech_token), json={"status": "Deleted"}).status_code,
            400,
        )

        # TC-18: Reject short resolution notes
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(tech_token), json={"status": "Resolved", "resolution_notes": "Fixed"}).status_code,
            400,
        )

        # TC-19: Resolve with valid notes
        self.assertEqual(
            self.client.patch(
                f"/api/tickets/{tid}/status",
                headers=self.hdr(tech_token),
                json={"status": "Resolved", "resolution_notes": "Replaced actuator valve sensor and verified cooling at 21C."},
            ).status_code,
            200,
        )

        # Close ticket & verify TC-17 terminal lock
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(coord_token), json={"status": "Closed"}).status_code,
            200,
        )
        self.assertEqual(
            self.client.patch(f"/api/tickets/{tid}/status", headers=self.hdr(tech_token), json={"status": "In Progress"}).status_code,
            400,
        )

        # TC-20: Audit trail sequence
        detail = self.client.get(f"/api/tickets/{tid}", headers=self.hdr(coord_token)).json()
        self.assertEqual([h["new_status"] for h in detail["history"]], ["Open", "Assigned", "In Progress", "On Hold", "Resolved", "Closed"])

        # TC-21: Notifications generated & marked read
        notifs = self.client.get("/api/notifications", headers=self.hdr(emp_token)).json()
        self.assertGreaterEqual(notifs["unread_count"], 1)
        nid = notifs["notifications"][0]["notification_id"]
        self.assertEqual(self.client.patch(f"/api/notifications/{nid}/read", headers=self.hdr(emp_token)).status_code, 200)

    def test_22_23_manager_dashboard_kpis_and_charts(self):
        """TC-22, TC-23: Manager KPI reconciliation against SQLite."""
        mgr_token = self.login("manager@apexprop.sim").json()["access_token"]
        dash = self.client.get("/api/analytics/dashboard", headers=self.hdr(mgr_token)).json()

        conn = sqlite3.connect(self.test_db)
        sql_total = conn.execute("SELECT COUNT(*) FROM MaintenanceRequests").fetchone()[0]
        sql_open = conn.execute("SELECT COUNT(*) FROM MaintenanceRequests WHERE status IN ('Open','Assigned','In Progress','On Hold')").fetchone()[0]
        conn.close()

        self.assertEqual(dash["kpis"]["total_requests"], sql_total)
        self.assertEqual(dash["kpis"]["open_requests"], sql_open)
        self.assertEqual(len(dash["sla_by_priority"]), 4)
        self.assertEqual(len(dash["building_volume"]), 4)
        self.assertEqual(len(dash["category_volume"]), 7)
        self.assertEqual(len(dash["technician_workload"]), 6)
        self.assertGreaterEqual(len(dash["monthly_trends"]), 13)

    def test_24_25_29_30_rbac_security_boundaries(self):
        """TC-24, TC-25, TC-29, TC-30: Strict role isolation (HTTP 403)."""
        emp1_token = self.login("employee@apexprop.sim").json()["access_token"]
        emp2_token = self.login("rahul.verma@apexprop.sim").json()["access_token"]
        coord_token = self.login("coordinator@apexprop.sim").json()["access_token"]
        tech1_token = self.login("tech.vikram@apexprop.sim").json()["access_token"]
        mgr_token = self.login("manager@apexprop.sim").json()["access_token"]

        emp2_ticket = self.client.get("/api/tickets?limit=1", headers=self.hdr(emp2_token)).json()["tickets"][0]["ticket_id"]
        self.assertEqual(self.client.get(f"/api/tickets/{emp2_ticket}", headers=self.hdr(emp1_token)).status_code, 403)

        all_assigned = self.client.get("/api/tickets?status=Assigned&limit=50", headers=self.hdr(coord_token)).json()["tickets"]
        other_tech_ticket = next(t["ticket_id"] for t in all_assigned if t["assigned_technician_id"] != "TECH-01")
        self.assertEqual(
            self.client.patch(f"/api/tickets/{other_tech_ticket}/status", headers=self.hdr(tech1_token), json={"status": "In Progress"}).status_code,
            403,
        )

        for tok in (emp1_token, coord_token, tech1_token, mgr_token):
            self.assertEqual(self.client.get("/api/admin/users", headers=self.hdr(tok)).status_code, 403)

        self.assertEqual(
            self.client.patch(f"/api/tickets/{other_tech_ticket}/assign", headers=self.hdr(emp1_token), json={"technician_id": "TECH-01"}).status_code,
            403,
        )
        self.assertEqual(self.client.get("/api/analytics/dashboard", headers=self.hdr(emp1_token)).status_code, 403)

    def test_26_to_28_admin_management_and_sla_rule_effect(self):
        """TC-26, TC-27, TC-28: Admin user, category, and SLA rule configuration."""
        admin_token = self.login("admin@apexprop.sim").json()["access_token"]
        emp_token = self.login("employee@apexprop.sim").json()["access_token"]
        hdr = self.hdr(admin_token)

        r_user = self.client.post(
            "/api/admin/users",
            headers=hdr,
            json={
                "full_name": "Kiran Kulkarni",
                "email": "tech.kiran@apexprop.sim",
                "password": "TechPass@1",
                "role": "Technician",
                "department": "MEP Engineering",
                "specialty": "HVAC and Air Conditioning",
            },
        )
        self.assertEqual(r_user.status_code, 201)
        self.assertEqual(self.login("tech.kiran@apexprop.sim", "TechPass@1").status_code, 200)

        r_cat = self.client.post(
            "/api/admin/categories",
            headers=hdr,
            json={"category_name": "Fire Safety & Sprinklers", "description": "Smoke detectors and sprinklers"},
        )
        self.assertEqual(r_cat.status_code, 201)
        new_cat_id = r_cat.json()["category_id"]
        self.assertTrue(any(c["category_id"] == new_cat_id for c in self.client.get("/api/meta", headers=self.hdr(emp_token)).json()["categories"]))

        self.client.patch(f"/api/admin/categories/{new_cat_id}", headers=hdr, json={"is_active": 0})
        self.assertFalse(any(c["category_id"] == new_cat_id for c in self.client.get("/api/meta", headers=self.hdr(emp_token)).json()["categories"]))

        r_sla = self.client.patch(
            "/api/admin/sla-rules/Medium",
            headers=hdr,
            json={"assignment_sla_hours": 3, "resolution_sla_hours": 18},
        )
        self.assertEqual(r_sla.status_code, 200)
        meta = self.client.get("/api/meta", headers=self.hdr(emp_token)).json()
        flr = [f for f in meta["floors"] if f["building_id"] == "BLD-01"][0]["floor_id"]
        t_med = self.client.post(
            "/api/tickets",
            headers=self.hdr(emp_token),
            data={
                "building_id": "BLD-01",
                "floor_id": str(flr),
                "category_id": "CAT-05",
                "priority": "Medium",
                "title": "Verify updated SLA hours",
                "description": "Testing updated Medium priority SLA resolution target hours.",
            },
        ).json()
        self.assertEqual(t_med["sla_target_hours"], 18)


if __name__ == "__main__":
    unittest.main(verbosity=2)
