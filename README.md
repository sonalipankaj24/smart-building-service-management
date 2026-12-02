# Smart Building Service Management System (SBSM)

> **Complete End-to-End Business Analyst Portfolio Project**  
> **Fictional Organization**: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)  
> **Disclaimer**: This repository is a simulated Business Analysis and digital transformation portfolio project. All buildings, users, technicians, maintenance tickets (1,250 records), and metrics are **100% synthetic**. No real company deployment, real stakeholder interviews, or real operational improvements are claimed.

---

## 1. Project Overview
The **Smart Building Service Management System (SBSM)** centralizes commercial building maintenance operations across four hypothetical office properties (`Apex Tower A`, `Apex Tower B`, `Horizon Corporate Plaza`, `Crest Innovation Hub`) and seven maintenance categories (`Elevators & Lifts`, `HVAC & Air Conditioning`, `Electrical Systems`, `Plumbing & Water Leakage`, `Lighting`, `Access Control`, and `General Building Maintenance`).

This project demonstrates end-to-end Business Analysis execution paired with a **working full-stack web prototype**, **relational SQLite database**, **1,250-record synthetic dataset**, **12 SQL analytical queries**, **formula-driven Excel workbook**, **Power BI Star Schema & DAX specifications**, **UI/UX wireframes**, **30 executed QA test cases**, and a **15-slide presentation**.

---

## 2. Business Problem & Proposed Solution

### Business Problem (AS-IS)
Employees report maintenance complaints through phone calls, emails, and informal walk-ins while the Facilities Coordinator tracks them in a local spreadsheet. This causes:
- Missed or duplicate maintenance tickets.
- Incomplete complaint details (missing floor, category, or photo) causing callback rework.
- Manual phone tag for technician availability and uneven workloads.
- Zero status visibility for building occupants.
- No SLA compliance tracking, overdue alerts, or recurring defect analytics for management.

### Proposed Solution (TO-BE)
A role-based web portal enforcing structured intake, instant Ticket ID generation (`SBSM-YYYY-NNNN`), automatic priority-based SLA deadlines (`Critical`: 4h, `High`: 12h, `Medium`: 24h, `Low`: 72h), Coordinator dispatch with live technician workload visibility, Technician workflow updates with mandatory resolution notes, and Management KPI dashboards.

---

## 3. Tools & Technologies Used
- **Business Analysis & Design**: Markdown, Mermaid, SVG Process/ER Diagrams & Wireframes
- **Frontend Prototype**: React 18, Vite, Tailwind CSS, Recharts, Lucide Icons
- **Backend Prototype**: Python 3.10+, FastAPI, Uvicorn, PBKDF2-HMAC-SHA256 Auth, Multipart File Uploads
- **Database**: SQLite 3 (`PRAGMA foreign_keys = ON`, 11 normalized tables)
- **Data Analytics**: SQL (12 analytical queries), Microsoft Excel (`openpyxl` workbook with live `COUNTIFS`/`AVERAGEIF` formulas & charts), Power BI (Star Schema + 14 DAX measures), Python Matplotlib
- **QA & Presentation**: Python `unittest` + FastAPI `TestClient` (30 test cases), `python-pptx` (15-slide deck)

---

## 4. Key Features Implemented
- **Role-Based Authentication & Strict RBAC (`FR-01`, `FR-22`)**: Separate permissions for `Employee`, `Coordinator`, `Technician`, `Manager`, and `Admin`.
- **Employee Portal**: Cascading Building -> Floor selector, Category & Priority SLA preview, mandatory validation (`>=15` char description), optional photo upload (`.jpg`/`.png`/`.webp` <= 5 MB), unique Ticket ID, and chronological `StatusHistory` tracking.
- **Coordinator Workbench**: Multi-filter queue (`search`, `status`, `priority`, `building`, `category`, `overdue_only`), live technician workload strip, technician assignment/reassignment, and priority calibration.
- **Technician Console**: Focused assigned-tasks view, status workflow (`Assigned`, `In Progress`, `On Hold`, `Resolved`), and mandatory resolution notes (`>=10` chars) stamping `resolved_at` and `sla_met`.
- **Manager Dashboard**: Live KPI scorecard (`1,250` total, `110` open, `1,140` closed, `88.6%` SLA compliance) + 5 interactive Recharts visualizations.
- **Admin Console**: User/role provisioning, issue category CRUD, and live SLA rule configuration.

---

## 5. Repository Structure

```text
Smart-Building-Service-Management/
├── README.md
├── LICENSE
├── docs/
│   ├── phase1-baseline-scope-kpis-architecture.md
│   ├── project-charter/project-charter.md
│   ├── business-case/business-case.md
│   ├── stakeholder-analysis/stakeholder-register.md
│   ├── elicitation/requirements-elicitation-plan.md
│   ├── process-models/ (as-is & to-be process analysis)
│   ├── gap-analysis/ (root-cause-analysis.md & gap-analysis.md)
│   ├── BRD/business-requirements-document.md
│   ├── requirements/functional-requirements-specification.md
│   ├── user-stories/user-stories.md
│   ├── RTM/requirements-traceability-matrix.md
│   ├── use-cases/use-case-specifications.md
│   ├── solution-design/solution-design-specification.md
│   └── implementation-plan/implementation-and-change-management-plan.md
├── application/
│   ├── backend/ (main.py, auth.py, database.py, requirements.txt)
│   ├── frontend/ (React + Vite + Tailwind + Recharts)
│   └── database/ (schema.sql, sample_inserts.sql, seed_database.py, sbsm.db, ER & Data Dictionary)
├── analytics/
│   ├── dataset/ (maintenance_requests_synthetic.csv + dim_*.csv)
│   ├── sql/ (sbsm_analytics_queries.sql, run_sql_queries.py, sql_analysis_report.md)
│   ├── excel/ (SBSM_Analytics_Workbook.xlsx, build_excel_workbook.py, EXCEL_DOCUMENTATION.md)
│   └── powerbi/ (powerbi_data_model_and_setup.md, dax_measures.dax, dashboard_design_specification.md)
├── design/
│   ├── wireframes/ (01..05 SVG wireframes + specification)
│   └── diagrams/ (as-is-workflow.svg, to-be-workflow.svg, fishbone-rca.svg, er-diagram.svg)
├── testing/
│   ├── test-plan/test-plan.md
│   ├── test-cases/ (test-cases.md, test_sbsm_e2e.py, test-execution-report.md)
│   ├── UAT/uat-sign-off-template.md
│   └── defect-log/defect-log.md
├── presentation/
│   ├── SBSM_Portfolio_Presentation.pptx
│   ├── build_presentation.py
│   └── presentation_outline_and_notes.md
└── screenshots/
    └── analytics_dashboard_preview.png
```

---

## 6. How to Run Locally

### Prerequisites
- Python `3.10+`
- Node.js `18+` and `npm`

### Step 1: Seed Database & Install Backend Dependencies
```bash
pip install -r application/backend/requirements.txt
python application/database/seed_database.py
```

### Step 2: Start FastAPI Backend (Port 8000)
```bash
cd application/backend
uvicorn main:app --reload --port 8000
```
API docs available at `http://127.0.0.1:8000/docs`.

### Step 3: Start React Frontend (Port 5173)
Open a second terminal:
```bash
cd application/frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 7. Sample Demo Credentials (All Use Password `Demo@123`)

| Role | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| **Employee** | Priya Nair | `employee@apexprop.sim` | `Demo@123` |
| **Facilities Coordinator** | Ananya Sharma | `coordinator@apexprop.sim` | `Demo@123` |
| **Maintenance Technician** | Vikram Rao (HVAC) | `tech.vikram@apexprop.sim` | `Demo@123` |
| **Facilities Manager** | Meera Deshmukh | `manager@apexprop.sim` | `Demo@123` |
| **System Administrator** | Arjun Mehta | `admin@apexprop.sim` | `Demo@123` |

*(The login screen also includes 1-click Quick-Fill buttons for all 5 roles.)*

---

## 8. Synthetic Dataset & SQL / Excel / Power BI Execution

- **Dataset**: `analytics/dataset/maintenance_requests_synthetic.csv` contains **1,250** synthetic records spanning `2025-12-01` to `2026-12-01` (`110` Open, `1,140` Closed, `88.6%` SLA Compliance).
- **Run SQL Analysis**:
  ```bash
  python analytics/sql/run_sql_queries.py
  ```
- **Regenerate Excel Workbook**:
  ```bash
  python analytics/excel/build_excel_workbook.py
  ```
- **Power BI Setup**: Follow [powerbi_data_model_and_setup.md](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/analytics/powerbi/powerbi_data_model_and_setup.md) and paste DAX measures from [dax_measures.dax](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/analytics/powerbi/dax_measures.dax). *(Note: A binary `.pbix` file is not included because `.pbix` generation requires Windows Power BI Desktop GUI.)*
- **Run Automated QA Tests (30 Cases)**:
  ```bash
  python testing/test-cases/test_sbsm_e2e.py
  ```

---

## 9. Visual Previews & Wireframes
- **Analytics Charts Preview (Matplotlib from Synthetic CSV)**: [analytics_dashboard_preview.png](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/screenshots/analytics_dashboard_preview.png)
- **Process & ER Diagrams**: [as-is-workflow.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/as-is-workflow.svg), [to-be-workflow.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/to-be-workflow.svg), [fishbone-rca.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/fishbone-rca.svg), [er-diagram.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/er-diagram.svg)
- **UI/UX Wireframes**: `design/wireframes/01-employee-submission.svg` through `05-manager-dashboard.svg`

---

## 10. Limitations & Future Enhancements
### Limitations
- Fictional simulated case study; proposed target KPIs are design goals rather than measured production gains.
- Power BI deliverables consist of CSV exports, Star Schema relationships, DAX scripts, and visual specifications rather than a compiled `.pbix` binary.
- SLA calculations use 24/7 calendar hours rather than building-specific business-hour calendars.

### Future Enhancements
- Real-time BMS / IoT sensor webhooks to auto-create `Critical` HVAC/Lift alerts.
- Email/SMS/WhatsApp notification worker integration.
- Preventive maintenance recurring work-order scheduler and spare-parts inventory tracking.
