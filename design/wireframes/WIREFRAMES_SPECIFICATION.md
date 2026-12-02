# UI/UX Wireframes & Design System Specification

> **Design Alignment**: Every wireframe below directly matches the implemented React + Tailwind CSS prototype (`application/frontend/src/components/`).

---

## 1. Visual Design System
- **Color Palette**:
  - Top Navigation: Deep Slate `#0F172A`
  - Primary Action / Brand Blue: `#2563EB`
  - Surface Cards: `#FFFFFF` on `#F8FAFC` canvas with `#CBD5E1` 1px borders
  - Priority Pills: Critical (`#FFE4E6`/`#9F1239`), High (`#FFEDD5`/`#9A3412`), Medium (`#FEF3C7`/`#92400E`), Low (`#F1F5F9`/`#334155`)
  - Overdue Alert Pill: `#DC2626` solid red badge
- **Typography**: `Inter, Segoe UI, system-ui` with clear size hierarchy (`20px` page titles, `14px` card titles, `12px–14px` body/inputs, `monospace` for Ticket IDs).
- **Spacing & Components**: Consistent `16px` (`rounded-2xl`) card corners, `24px` section gaps, uniform button heights, and single-click modal inspection.

---

## 2. Screen Catalog & Business Purpose

1. **[01-employee-submission.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/wireframes/01-employee-submission.svg) — Employee Request Submission**
   - **Business Purpose**: Standardize complaint intake in under 60 seconds by enforcing Building, cascading Floor, Category, Priority (with SLA hours preview), mandatory description (`>=15 chars`), and optional photo upload, eliminating callback delays.
2. **[02-employee-tracking.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/wireframes/02-employee-tracking.svg) — Employee Ticket Tracking**
   - **Business Purpose**: Give occupants 24/7 self-service visibility into ticket status, assigned technician, SLA deadline, and chronological `StatusHistory` timeline, eliminating repeat follow-up phone calls.
3. **[03-coordinator-management.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/wireframes/03-coordinator-management.svg) — Coordinator Request Management**
   - **Business Purpose**: Replace offline spreadsheets with a unified triage queue featuring multi-criteria filters, overdue highlighting, live technician active workload cards, and priority calibration.
4. **[04-technician-tasks.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/wireframes/04-technician-tasks.svg) — Technician Task Management**
   - **Business Purpose**: Provide a distraction-free, mobile-friendly card layout of only the technician's assigned jobs with one-tap status updates (`In Progress`, `On Hold`, `Resolved`) and mandatory resolution notes.
5. **[05-manager-dashboard.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/wireframes/05-manager-dashboard.svg) — Facilities Manager Dashboard**
   - **Business Purpose**: Deliver portfolio-level visibility into Total/Open/Closed counts, SLA Compliance %, Average Turnaround Times, Overdue/Critical Backlog, and Technician Workload distribution.
