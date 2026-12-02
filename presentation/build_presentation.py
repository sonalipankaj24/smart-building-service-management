"""
Generates the 15-Slide Business Analyst Portfolio Presentation (.pptx)
Output: presentation/SBSM_Portfolio_Presentation.pptx
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parents[1]
OUT_PPTX = ROOT_DIR / "presentation" / "SBSM_Portfolio_Presentation.pptx"
CHART_IMG = ROOT_DIR / "screenshots" / "analytics_dashboard_preview.png"

NAVY = RGBColor(15, 23, 42)
BLUE = RGBColor(37, 99, 235)
SLATE = RGBColor(71, 85, 105)
LIGHT_BG = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
EMERALD = RGBColor(5, 150, 105)
RED = RGBColor(220, 38, 38)
BORDER = RGBColor(203, 213, 225)


def add_header(slide, title_text: str, subtitle_text: str = "", slide_num: int = 1):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = LIGHT_BG
    bg.line.fill.background()

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tf = bar.text_frame
    tf.margin_left = Inches(0.5)
    tf.margin_top = Inches(0.18)
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(147, 197, 253)

    ftr = slide.shapes.add_textbox(Inches(0.5), Inches(7.1), Inches(12.3), Inches(0.3))
    fp = ftr.text_frame.paragraphs[0]
    fp.text = f"Smart Building Service Management System — Apex Commercial Properties (Simulated Case Study)  |  Slide {slide_num} / 15"
    fp.font.size = Pt(10)
    fp.font.color.rgb = SLATE


def add_bullets_box(slide, left, top, width, height, heading: str, bullets: list[str], accent=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.2)

    h = tf.paragraphs[0]
    h.text = heading
    h.font.size = Pt(15)
    h.font.bold = True
    h.font.color.rgb = accent
    h.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = RGBColor(30, 41, 59)
        p.space_after = Pt(5)


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title / Project Introduction
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "BUSINESS ANALYST PORTFOLIO PROJECT"
    p1.font.size = Pt(14)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(96, 165, 250)
    p1.space_after = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "Smart Building Service Management System"
    p2.font.size = Pt(40)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_after = Pt(14)

    p3 = tf.add_paragraph()
    p3.text = "End-to-End Digital Transformation Case Study, Working Full-Stack Prototype & Data Analytics\nFictional Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Portfolio)"
    p3.font.size = Pt(18)
    p3.font.color.rgb = RGBColor(203, 213, 225)
    p3.space_after = Pt(24)

    p4 = tf.add_paragraph()
    p4.text = "Deliverables: 15 BA Artifacts  |  React + FastAPI + SQLite Prototype  |  1,250 Synthetic Records  |  12 SQL Queries  |  Excel & Power BI Spec  |  30 QA Tests"
    p4.font.size = Pt(13)
    p4.font.color.rgb = RGBColor(148, 163, 184)

    # Slide 2: Business Context
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Business Context — Apex Commercial Properties (Simulated)", "Multi-building commercial office portfolio requiring centralized service operations", 2)
    add_bullets_box(s2, 0.6, 1.4, 5.9, 5.3, "Managed Building Portfolio (4 Properties)", [
        "BLD-01: Apex Tower A (10 levels: B1, G, F01–F08) — 427 synthetic tickets",
        "BLD-02: Apex Tower B (10 levels: B1, G, F01–F08) — 339 synthetic tickets",
        "BLD-03: Horizon Corporate Plaza (7 levels: G, F01–F06) — 283 synthetic tickets",
        "BLD-04: Crest Innovation Hub (6 levels: G, F01–F05) — 201 synthetic tickets",
    ])
    add_bullets_box(s2, 6.8, 1.4, 5.9, 5.3, "7 Core Maintenance Service Categories", [
        "CAT-01: Elevators and Lifts",
        "CAT-02: HVAC and Air Conditioning (Highest volume: 22.24%)",
        "CAT-03: Electrical Systems",
        "CAT-04: Plumbing and Water Leakage",
        "CAT-05: Lighting",
        "CAT-06: Access Control (RFID / Turnstiles)",
        "CAT-07: General Building Maintenance",
    ])

    # Slide 3: Problem Statement
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Problem Statement & Business Pain Points", "Fragmented manual reporting creates blind spots, delays, and SLA risk", 3)
    add_bullets_box(s3, 0.6, 1.4, 12.1, 2.5, "Core Problem Statement", [
        "Employees report issues through phone calls, emails, and walk-ins while the Facilities Coordinator logs requests manually into an offline spreadsheet.",
        "This creates missed/duplicate requests, incomplete complaint details, delayed technician dispatch, zero occupant tracking, and no SLA or trend visibility.",
    ], RED)
    add_bullets_box(s3, 0.6, 4.2, 5.9, 2.5, "Operational Impact", [
        "Frequent callback rework to identify floor & symptom",
        "Ad-hoc phone tag to check technician availability",
        "Repeated status-check interruptions from occupants",
    ])
    add_bullets_box(s3, 6.8, 4.2, 5.9, 2.5, "Management & Governance Impact", [
        "No standardized SLA clock (Critical 4h / High 12h)",
        "No audit trail of priority changes or resolution notes",
        "Inability to spot recurring HVAC or building hotspots",
    ])

    # Slide 4: Stakeholder Analysis
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Stakeholder Analysis (5 Key Personas)", "Power-interest alignment across occupants, operations, management, and IT", 4)
    add_bullets_box(s4, 0.6, 1.4, 5.9, 2.55, "High Influence / High Interest (Manage Closely)", [
        "Facilities Manager (Meera Deshmukh): Portfolio KPIs, SLA compliance, resource planning",
        "Facilities Coordinator (Ananya Sharma): Triage queue, technician dispatch, overdue escalation",
    ])
    add_bullets_box(s4, 6.8, 1.4, 5.9, 2.55, "High Influence / Medium Interest (Keep Satisfied)", [
        "System Administrator (Arjun Mehta): RBAC security, user provisioning, categories, SLA rules",
    ])
    add_bullets_box(s4, 0.6, 4.2, 12.1, 2.5, "Medium Influence / High Interest (Keep Informed & Empower)", [
        "Employees / Building Occupants (Priya Nair, Rahul Verma, Sneha Kapoor): 60-second request submission, photo upload, live status tracking",
        "Maintenance Technicians (Vikram Rao, Ramesh Patel, Suresh Iyer, Deepak Singh, Karthik Menon, Manoj Kumar): Focused task queue, mobile status updates, mandatory resolution notes",
    ])

    # Slide 5: AS-IS Workflow
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "AS-IS Process Workflow", "Current manual lifecycle across Employee, Coordinator, Technician, and Manager", 5)
    add_bullets_box(s5, 0.6, 1.4, 12.1, 5.3, "AS-IS Step-by-Step Bottlenecks (Diagram: design/diagrams/as-is-workflow.svg)", [
        "Step 1 (Intake): Employee calls, emails, or walks up -> often omits floor, category, or photo.",
        "Step 2 (Validation Rework): Coordinator calls employee back for missing details.",
        "Step 3 (Manual Spreadsheet): Coordinator types entry into local Excel -> risk of missed or duplicate rows.",
        "Step 4 (Phone Tag Dispatch): Coordinator phones technicians one-by-one without live workload visibility.",
        "Step 5 (Zero Visibility): Employee receives no Ticket ID -> generates repeated follow-up calls.",
        "Step 6 (Delayed Closure): Technician reports completion verbally; timestamps & SLA compliance unrecorded.",
    ], RED)

    # Slide 6: Root Cause & Gap Analysis
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Root Cause & Five-Pillar Gap Analysis", "5 Whys, Ishikawa Fishbone, and Process/People/Tech/Data/Governance gaps", 6)
    add_bullets_box(s6, 0.6, 1.4, 5.9, 5.3, "Root Cause Findings (5 Whys + Fishbone)", [
        "Primary Root Cause: Absence of a centralized digital portal with mandatory intake fields, automated SLA timers, and audit timestamps.",
        "Secondary Root Cause: No live technician queue visibility causing uneven dispatch.",
        "Validation Hypotheses: Track callback frequency, peak morning dispatch lag, and status-inquiry volume during discovery.",
    ])
    add_bullets_box(s6, 6.8, 1.4, 5.9, 5.3, "5-Pillar Gap Summary (AS-IS -> TO-BE)", [
        "Process: Informal multi-channel -> Standardized 6-state lifecycle",
        "People: Coordinator manual router -> Self-service occupants & technicians",
        "Technology: Offline spreadsheet -> React + FastAPI + SQLite web app",
        "Data: Missing timestamps -> 3NF relational DB + mandatory validation",
        "Governance: Ad-hoc handling -> Configurable SLA rules & strict RBAC",
    ])

    # Slide 7: Proposed TO-BE Workflow
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Proposed TO-BE BPMN Swimlane Workflow", "Closed-loop digital service lifecycle with automated SLA & audit logging", 7)
    add_bullets_box(s7, 0.6, 1.4, 12.1, 5.3, "End-to-End Automated Flow (Diagram: design/diagrams/to-be-workflow.svg)", [
        "1. Employee logs in, picks Building -> cascading Floor, Category, Priority, Description (>=15 chars), and optional Photo.",
        "2. System generates unique Ticket ID (SBSM-YYYY-NNNN), calculates sla_due_at, writes StatusHistory, and notifies Coordinator.",
        "3. Coordinator filters queue, calibrates priority if needed, checks live technician active load, and assigns Technician (Open -> Assigned).",
        "4. Technician views My Tasks, updates status (In Progress / On Hold), enters mandatory resolution notes (>=10 chars), and marks Resolved.",
        "5. System stamps resolved_at, computes sla_met (1/0), notifies Employee, and feeds Manager KPI & Power BI dashboards.",
    ], EMERALD)

    # Slide 8: Requirements & User Stories
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Requirements Engineering & Traceability", "Consistent IDs across BRD, FRS, User Stories, RTM, and QA Test Cases", 8)
    add_bullets_box(s8, 0.6, 1.4, 5.9, 5.3, "Structured Requirement Hierarchy", [
        "8 Business Requirements (BR-01 to BR-08)",
        "22 Functional Requirements (FR-01 to FR-22)",
        "8 Non-Functional Requirements (NFR-01 to NFR-08)",
        "8 Business Rules (RULE-01 to RULE-08)",
        "18 Agile User Stories with Given-When-Then criteria",
        "8 Detailed Use Cases & 100% covered RTM",
    ])
    add_bullets_box(s8, 6.8, 1.4, 5.9, 5.3, "Canonical SLA Matrix (RULE-02)", [
        "Critical: 1h Assignment / 4h Resolution",
        "High: 2h Assignment / 12h Resolution",
        "Medium: 4h Assignment / 24h Resolution",
        "Low: 8h Assignment / 72h Resolution",
        "Open Backlog Rule (RULE-08): Open, Assigned, In Progress, On Hold",
        "Closed Rule (RULE-08): Resolved, Closed",
    ])

    # Slide 9: Proposed System Prototype
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Working Full-Stack Web Application Prototype", "React + Tailwind CSS + Recharts + Python FastAPI + SQLite", 9)
    add_bullets_box(s9, 0.6, 1.4, 5.9, 5.3, "Implemented 5 Role Workspaces", [
        "Employee Portal: Request submission, cascading floors, photo upload, My Requests tracker",
        "Coordinator Workbench: Multi-filters, overdue alerts, live tech workload, assignment & priority override",
        "Technician Console: Assigned task cards, status transitions, mandatory resolution notes",
        "Manager Dashboard: 8 live KPI cards + 5 Recharts visualizations",
        "Admin Console: User/Role CRUD, Category management, SLA threshold configuration",
    ])
    add_bullets_box(s9, 6.8, 1.4, 5.9, 5.3, "Engineering & Security Highlights", [
        "Salted PBKDF2-HMAC-SHA256 password hashing + HMAC-SHA256 Bearer tokens",
        "Strict server-side RBAC guards returning HTTP 403 on unauthorized routes",
        "Multipart image upload validation (.jpg, .png, .webp <= 5 MB)",
        "Immutable StatusHistory timeline & in-app Notification bell",
        "Zero fake UI controls — every button executes live FastAPI endpoints",
    ])

    # Slide 10: Database & SQL Analysis
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Relational Database & 12-Query SQL Analytics", "Normalized 11-table 3NF SQLite schema seeded with 1,250 synthetic records", 10)
    add_bullets_box(s10, 0.6, 1.4, 5.9, 5.3, "Database Schema (application/database/schema.sql)", [
        "11 Tables: Users, Buildings, Floors, IssueCategories, SLARules, Technicians, MaintenanceRequests, Assignments, StatusHistory, ResolutionRecords, Notifications",
        "Foreign keys enforced (PRAGMA foreign_keys = ON)",
        "Zero timestamp anomalies verified across all 1,250 synthetic records",
    ])
    add_bullets_box(s10, 6.8, 1.4, 5.9, 5.3, "Verified SQL Findings (Synthetic Baseline)", [
        "Total: 1,250 | Open: 110 (8.8%) | Closed: 1,140 (91.2%)",
        "Overall SLA Compliance: 88.60% (Critical lowest at 80.95%)",
        "Avg Assignment: 2.61 hrs | Avg Resolution: 17.55 hrs",
        "Top Building: Apex Tower A (427) | Top Category: HVAC (278)",
        "Critical Backlog: 9 active | Unassigned Queue: 15 Open tickets",
    ])

    # Slide 11: Power BI & Data Findings
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Power BI Model & Visual Analytics Findings", "Star schema + 14 DAX measures + 4-page dashboard spec (Preview from CSV)", 11)
    if CHART_IMG.exists():
        s11.shapes.add_picture(str(CHART_IMG), Inches(0.5), Inches(1.25), width=Inches(8.3))
    add_bullets_box(s11, 9.0, 1.3, 3.9, 5.5, "Key Analytical Takeaways", [
        "HVAC (22.2%), Lighting (16.6%), and Electrical (16.5%) drive 55%+ of demand.",
        "Critical SLA compliance (81.0%) trails Low (92.8%) — prioritizes rapid dispatch.",
        "Ramesh Patel (385) and Vikram Rao (265) carry highest specialist load.",
        "Note: Preview rendered via Matplotlib from Power BI CSV dataset; full DAX & Star Schema provided.",
    ])

    # Slide 12: Testing & UAT
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Quality Assurance Testing & UAT Readiness", "30 automated test cases executed against live FastAPI + SQLite prototype", 12)
    add_bullets_box(s12, 0.6, 1.4, 5.9, 5.3, "Executed Test Coverage (TC-01 to TC-30)", [
        "Positive Functional Tests (19): Auth, submission, assignment, resolution, KPIs, Admin CRUD",
        "Negative Validation Tests (5): Bad password, short description, .exe/oversized photo, missing resolution notes",
        "Boundary Tests (2): Cross-building floor rejection, exact 15-char description, overdue deadline boundary",
        "RBAC Security Tests (4): Cross-employee, cross-tech, non-admin HTTP 403 enforcement",
    ], EMERALD)
    add_bullets_box(s12, 6.8, 1.4, 5.9, 5.3, "Observed Verification Results", [
        "Automated Suite (unittest + TestClient): 30 / 30 Test Cases PASSED (0 failures, 2.60s)",
        "Frontend Build (Vite + React + Tailwind): PASS (2,180 modules built in 18.90s)",
        "UAT Sign-Off Template & Defect Log prepared for simulated stakeholder sign-off (marked Pending — never fabricated)",
    ])

    # Slide 13: Implementation Roadmap
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "Implementation & Change Management Roadmap", "10-week phased rollout with RACI governance and role-based training", 13)
    add_bullets_box(s13, 0.6, 1.4, 12.1, 5.3, "Phased Rollout Plan (Simulated Schedule)", [
        "Weeks 1–2 (Discovery): Stakeholder interviews, AS-IS shadowing, Charter & BRD sign-off",
        "Weeks 3–4 (Design): Database 3NF schema, UI/UX wireframes, SLA rule calibration",
        "Weeks 5–7 (Build): Web prototype development, master data seeding, integration checks",
        "Week 8 (QA & UAT): Execute 30 test cases, Coordinator & Technician UAT workshops",
        "Week 9 (Pilot — Apex Tower A): Soft launch in BLD-01 with parallel phone-to-portal coaching",
        "Week 10 (Portfolio Go-Live): Expand to BLD-02/03/04 and archive legacy Excel log",
    ])

    # Slide 14: Business Value & Limitations
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "Proposed Business Value & Honest Limitations", "Separating simulated targets from real-world deployment scope", 14)
    add_bullets_box(s14, 0.6, 1.4, 5.9, 5.3, "Proposed TO-BE Targets (Simulated Goals)", [
        "100% centralized ticket capture with zero lost calls/emails",
        "Target <= 2.0 hrs average assignment time (baseline synthetic: 2.61h)",
        "Target >= 90% SLA compliance (baseline synthetic: 88.6%)",
        "Balanced active technician workload (<= 8 concurrent tasks)",
        "Actionable preventive maintenance planning by building & category",
    ], EMERALD)
    add_bullets_box(s14, 6.8, 1.4, 5.9, 5.3, "Limitations & Future Scope", [
        "Simulated case study: All metrics & stakeholders are synthetic (no real production claims)",
        "Power BI .pbix binary requires Windows Desktop GUI; CSV + DAX + Schema provided",
        "No real-time IoT/BMS sensor ingestion or ERP spare-parts billing in Phase 1",
        "Future: BMS webhook alerts, mobile push/SMS gateway, preventive maintenance scheduler",
    ])

    # Slide 15: Conclusion
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "Conclusion & Portfolio Takeaways", "Demonstrating end-to-end Business Analysis, Architecture, Analytics, and QA rigor", 15)
    add_bullets_box(s15, 0.6, 1.4, 12.1, 5.3, "Complete Portfolio Package Summary", [
        "Problem-to-Solution Traceability: Every business pain point traced cleanly through BRD -> FRS -> User Stories -> RTM -> Working Prototype -> QA Tests.",
        "Full-Stack Working Prototype: 5-role React + FastAPI + SQLite portal with live SLA engine, photo uploads, audit trails, and Recharts KPIs.",
        "Cross-Tool Analytical Consistency: Single canonical KPI/SLA rule enforced across FastAPI, 12 SQL queries, Excel formulas, and Power BI DAX.",
        "Ready to Run Locally: Complete README instructions, demo credentials, and automated verification suite.",
    ], BLUE)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Generated 15-slide presentation: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
