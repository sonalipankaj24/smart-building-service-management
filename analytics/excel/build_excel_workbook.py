"""
Excel Workbook Builder for Smart Building Service Management System (SBSM)
Generates: analytics/excel/SBSM_Analytics_Workbook.xlsx

Includes:
  - Executive_KPIs (Formula-driven KPIs vs Proposed Targets)
  - SLA_Analysis (Priority breakdown via COUNTIFS/SUMIFS/AVERAGEIFS + Bar Chart)
  - Building_Analysis (Building breakdown via formulas + Column Chart)
  - Category_Analysis (Category breakdown via formulas + Bar Chart)
  - Technician_Workload (Technician breakdown via formulas + Conditional Formatting + Chart)
  - Monthly_Trends (13-month trend table via formulas + Line Chart)
  - Cleaned_Data (1,250 standardized rows with Excel formula helper columns + Conditional Formatting)
  - Raw_Data (Original 1,250 synthetic CSV columns)
  - Documentation (Formula dictionary, RULE-08 alignment, and synthetic disclaimer)
"""

import csv
from pathlib import Path
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT_DIR = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT_DIR / "analytics" / "dataset" / "maintenance_requests_synthetic.csv"
OUT_XLSX = ROOT_DIR / "analytics" / "excel" / "SBSM_Analytics_Workbook.xlsx"

NAVY_FILL = PatternFill("solid", fgColor="0F172A")
BLUE_FILL = PatternFill("solid", fgColor="2563EB")
SUBHDR_FILL = PatternFill("solid", fgColor="EFF6FF")
ZEBRA_FILL = PatternFill("solid", fgColor="F8FAFC")
RED_FILL = PatternFill("solid", fgColor="FEE2E2")
GREEN_FILL = PatternFill("solid", fgColor="DCFCE7")
AMBER_FILL = PatternFill("solid", fgColor="FEF3C7")

HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=15, bold=True, color="0F172A")
SUB_FONT = Font(name="Calibri", size=10, italic=True, color="475569")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="0F172A")
BODY_FONT = Font(name="Calibri", size=10, color="1E293B")
THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)


def style_header_row(ws, row_idx: int, max_col: int) -> None:
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = NAVY_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.row_dimensions[row_idx].height = 24


def auto_fit_columns(ws, min_width: int = 12, max_width: int = 38) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123456.78"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_len + 3, max_width))


def build_workbook() -> None:
    with CSV_PATH.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    n_rows = len(rows)
    last_data_row = n_rows + 1  # Header is row 1

    wb = openpyxl.Workbook()
    # Remove default sheet later after creating structured sheets
    ws_kpi = wb.active
    ws_kpi.title = "Executive_KPIs"
    ws_sla = wb.create_sheet("SLA_Analysis")
    ws_bld = wb.create_sheet("Building_Analysis")
    ws_cat = wb.create_sheet("Category_Analysis")
    ws_tech = wb.create_sheet("Technician_Workload")
    ws_trend = wb.create_sheet("Monthly_Trends")
    ws_clean = wb.create_sheet("Cleaned_Data")
    ws_raw = wb.create_sheet("Raw_Data")
    ws_doc = wb.create_sheet("Documentation")

    # ---------------------------------------------------------
    # 1. Raw_Data Sheet
    # ---------------------------------------------------------
    raw_headers = list(rows[0].keys())
    ws_raw.append(raw_headers)
    style_header_row(ws_raw, 1, len(raw_headers))
    for r in rows:
        out_row = []
        for h in raw_headers:
            v = r[h]
            if h in ("sla_target_hours", "sla_met_flag", "is_overdue") and v != "":
                out_row.append(int(v))
            elif h in ("assignment_time_hours", "resolution_time_hours") and v != "":
                out_row.append(float(v))
            else:
                out_row.append(v)
        ws_raw.append(out_row)
    ws_raw.freeze_panes = "A2"
    ws_raw.auto_filter.ref = f"A1:{get_column_letter(len(raw_headers))}{last_data_row}"

    # ---------------------------------------------------------
    # 2. Cleaned_Data Sheet (with Excel Formula Columns)
    # ---------------------------------------------------------
    # Columns A..X copied/cleaned from Raw_Data, plus Excel formula columns Y..AB:
    # A: ticket_id, B: submission_timestamp, C: building_id, D: building_name, E: floor_code,
    # F: category_id, G: category_name, H: priority, I: requester_name, J: assigned_technician_id,
    # K: assigned_technician, L: assignment_timestamp, M: status, N: resolution_timestamp,
    # O: sla_target_hours, P: sla_due_timestamp, Q: sla_met_flag, R: is_overdue,
    # S: assignment_time_hours, T: resolution_time_hours,
    # U (Formula): Year_Month, V (Formula): Ticket_Group (Open/Closed),
    # W (Formula): SLA_Status_Label, X (Formula): Assignment_SLA_Met
    clean_headers = [
        "ticket_id", "submission_timestamp", "building_id", "building_name", "floor_code",
        "category_id", "category_name", "priority", "requester_name", "assigned_technician_id",
        "assigned_technician", "assignment_timestamp", "status", "resolution_timestamp",
        "sla_target_hours", "sla_due_timestamp", "sla_met_flag", "is_overdue",
        "assignment_time_hours", "resolution_time_hours",
        "Year_Month", "Ticket_Group", "SLA_Status_Label", "Assigned_Flag"
    ]
    ws_clean.append(clean_headers)
    style_header_row(ws_clean, 1, len(clean_headers))

    for idx, r in enumerate(rows, start=2):
        tech_clean = r["assigned_technician"].strip() if r["assigned_technician"] else "UNASSIGNED"
        ws_clean.append([
            r["ticket_id"],
            r["submission_timestamp"],
            r["building_id"],
            r["building_name"],
            r["floor_code"],
            r["category_id"],
            r["category_name"],
            r["priority"],
            r["requester_name"],
            r["assigned_technician_id"] or "UNASSIGNED",
            tech_clean,
            r["assignment_timestamp"] or "",
            r["status"],
            r["resolution_timestamp"] or "",
            int(r["sla_target_hours"]),
            r["sla_due_timestamp"],
            int(r["sla_met_flag"]) if r["sla_met_flag"] != "" else None,
            int(r["is_overdue"]),
            float(r["assignment_time_hours"]) if r["assignment_time_hours"] != "" else None,
            float(r["resolution_time_hours"]) if r["resolution_time_hours"] != "" else None,
            f'=LEFT(B{idx},7)',
            f'=IF(OR(M{idx}="Resolved",M{idx}="Closed"),"Closed","Open")',
            f'=IF(V{idx}="Closed",IF(Q{idx}=1,"Met","Breached"),IF(R{idx}=1,"Active Overdue","Active Within SLA"))',
            f'=IF(J{idx}="UNASSIGNED",0,1)',
        ])

    ws_clean.freeze_panes = "A2"
    ws_clean.auto_filter.ref = f"A1:X{last_data_row}"
    # Conditional formatting on Cleaned_Data
    ws_clean.conditional_formatting.add(
        f"H2:H{last_data_row}",
        CellIsRule(operator="equal", formula=['"Critical"'], fill=RED_FILL, font=Font(bold=True, color="991B1B")),
    )
    ws_clean.conditional_formatting.add(
        f"W2:W{last_data_row}",
        CellIsRule(operator="equal", formula=['"Met"'], fill=GREEN_FILL, font=Font(color="166534")),
    )
    ws_clean.conditional_formatting.add(
        f"W2:W{last_data_row}",
        CellIsRule(operator="equal", formula=['"Breached"'], fill=RED_FILL, font=Font(color="991B1B")),
    )

    # ---------------------------------------------------------
    # 3. Executive_KPIs Sheet (All Formula-Driven)
    # ---------------------------------------------------------
    ws_kpi["A1"] = "Smart Building Service Management System — Executive KPI Dashboard"
    ws_kpi["A1"].font = TITLE_FONT
    ws_kpi["A2"] = "Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study | 1,250 Synthetic Records | Snapshot: 2026-12-01 23:59:00)"
    ws_kpi["A2"].font = SUB_FONT

    kpi_headers = ["KPI Metric", "Formula Value", "Proposed Target", "Status vs Target", "Excel Formula / Definition"]
    ws_kpi.append([])  # row 3
    ws_kpi.append(kpi_headers)  # row 4
    style_header_row(ws_kpi, 4, 5)

    kpi_rows = [
        ("Total Maintenance Requests", f'=COUNTA(Cleaned_Data!A2:A{last_data_row})', "100% Capture", "Baseline", "COUNTA(ticket_id)"),
        ("Open Requests (Active Backlog)", f'=COUNTIF(Cleaned_Data!V2:V{last_data_row},"Open")', "< 15% of volume", f'=IF(B6/B5<0.15,"On Target","Watch")', "Status IN (Open, Assigned, In Progress, On Hold)"),
        ("Closed Requests (Completed)", f'=COUNTIF(Cleaned_Data!V2:V{last_data_row},"Closed")', ">= 85% closure", f'=IF(B7/B5>=0.85,"On Target","Below Target")', "Status IN (Resolved, Closed)"),
        ("Overall SLA Compliance (%)", f'=COUNTIFS(Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},1)/COUNTIF(Cleaned_Data!V2:V{last_data_row},"Closed")', ">= 90.0%", f'=IF(B8>=0.9,"On Target","Improvement Needed")', "Closed with sla_met=1 / Total Closed"),
        ("Average Assignment Time (Hours)", f'=AVERAGE(Cleaned_Data!S2:S{last_data_row})', "<= 2.00 hrs", f'=IF(B9<=2,"On Target","Improvement Needed")', "AVG(assigned_at - created_at)"),
        ("Average Resolution Time (Hours)", f'=AVERAGE(Cleaned_Data!T2:T{last_data_row})', "<= 18.00 hrs", f'=IF(B10<=18,"On Target","Improvement Needed")', "AVG(resolved_at - created_at)"),
        ("Active Overdue Requests", f'=COUNTIFS(Cleaned_Data!V2:V{last_data_row},"Open",Cleaned_Data!R2:R{last_data_row},1)', "< 8% of active", f'=IF(B11/B6<0.08,"On Target","Escalation Needed")', "Open & past sla_due_at"),
        ("Critical Priority Backlog", f'=COUNTIFS(Cleaned_Data!H2:H{last_data_row},"Critical",Cleaned_Data!V2:V{last_data_row},"Open")', "0 Overdue", f'=IF(B12=0,"Clear","Action Required")', "Priority=Critical & Open"),
        ("Unassigned Requests (Missing Tech)", f'=COUNTIF(Cleaned_Data!X2:X{last_data_row},0)', "0 Pending >1h", "Monitor Queue", "assigned_technician_id = UNASSIGNED"),
    ]
    for idx, (metric, formula, target, status_f, desc) in enumerate(kpi_rows, start=5):
        ws_kpi.append([metric, formula, target, status_f, desc])
        for c in range(1, 6):
            cell = ws_kpi.cell(row=idx, column=c)
            cell.border = THIN_BORDER
            cell.font = BOLD_FONT if c in (1, 2) else BODY_FONT
        if idx == 8:
            ws_kpi.cell(row=idx, column=2).number_format = "0.0%"
        elif idx in (9, 10):
            ws_kpi.cell(row=idx, column=2).number_format = "0.00"
        else:
            ws_kpi.cell(row=idx, column=2).number_format = "#,##0"

    # ---------------------------------------------------------
    # 4. SLA_Analysis Sheet (Pivot-Style Summary + Chart)
    # ---------------------------------------------------------
    ws_sla["A1"] = "SLA Performance Analysis by Priority"
    ws_sla["A1"].font = TITLE_FONT
    ws_sla.append([])
    ws_sla.append(["Priority", "Total Requests", "Open Backlog", "Closed Requests", "SLA Met", "SLA Breached", "SLA Compliance %", "Avg Assignment (h)", "Avg Resolution (h)"])
    style_header_row(ws_sla, 3, 9)

    for idx, prio in enumerate(["Critical", "High", "Medium", "Low"], start=4):
        ws_sla.append([
            prio,
            f'=COUNTIF(Cleaned_Data!H2:H{last_data_row},A{idx})',
            f'=COUNTIFS(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Open")',
            f'=COUNTIFS(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed")',
            f'=COUNTIFS(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},1)',
            f'=COUNTIFS(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},0)',
            f'=IF(D{idx}>0,E{idx}/D{idx},0)',
            f'=AVERAGEIF(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!S2:S{last_data_row})',
            f'=AVERAGEIF(Cleaned_Data!H2:H{last_data_row},A{idx},Cleaned_Data!T2:T{last_data_row})',
        ])
        for c in range(1, 10):
            ws_sla.cell(row=idx, column=c).border = THIN_BORDER
        ws_sla.cell(row=idx, column=7).number_format = "0.0%"
        ws_sla.cell(row=idx, column=8).number_format = "0.00"
        ws_sla.cell(row=idx, column=9).number_format = "0.00"

    chart_sla = BarChart()
    chart_sla.title = "SLA Compliance % by Priority"
    chart_sla.y_axis.title = "Compliance %"
    chart_sla.y_axis.scaling.min = 0
    chart_sla.y_axis.scaling.max = 1
    data_ref = Reference(ws_sla, min_col=7, min_row=3, max_row=7)
    cats_ref = Reference(ws_sla, min_col=1, min_row=4, max_row=7)
    chart_sla.add_data(data_ref, titles_from_data=True)
    chart_sla.set_categories(cats_ref)
    chart_sla.legend = None
    ws_sla.add_chart(chart_sla, "A10")

    # ---------------------------------------------------------
    # 5. Building_Analysis Sheet
    # ---------------------------------------------------------
    ws_bld["A1"] = "Building-Wise Maintenance Volume & SLA Analysis"
    ws_bld["A1"].font = TITLE_FONT
    ws_bld.append([])
    ws_bld.append(["Building Name", "Total Requests", "Open Backlog", "Closed Requests", "SLA Compliance %", "Avg Resolution (h)"])
    style_header_row(ws_bld, 3, 6)

    buildings = ["Apex Tower A", "Apex Tower B", "Horizon Corporate Plaza", "Crest Innovation Hub"]
    for idx, b_name in enumerate(buildings, start=4):
        ws_bld.append([
            b_name,
            f'=COUNTIF(Cleaned_Data!D2:D{last_data_row},A{idx})',
            f'=COUNTIFS(Cleaned_Data!D2:D{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Open")',
            f'=COUNTIFS(Cleaned_Data!D2:D{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed")',
            f'=COUNTIFS(Cleaned_Data!D2:D{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},1)/D{idx}',
            f'=AVERAGEIF(Cleaned_Data!D2:D{last_data_row},A{idx},Cleaned_Data!T2:T{last_data_row})',
        ])
        for c in range(1, 7):
            ws_bld.cell(row=idx, column=c).border = THIN_BORDER
        ws_bld.cell(row=idx, column=5).number_format = "0.0%"
        ws_bld.cell(row=idx, column=6).number_format = "0.00"

    chart_bld = BarChart()
    chart_bld.title = "Maintenance Requests by Building"
    chart_bld.add_data(Reference(ws_bld, min_col=2, max_col=3, min_row=3, max_row=7), titles_from_data=True)
    chart_bld.set_categories(Reference(ws_bld, min_col=1, min_row=4, max_row=7))
    ws_bld.add_chart(chart_bld, "A10")

    # ---------------------------------------------------------
    # 6. Category_Analysis Sheet
    # ---------------------------------------------------------
    ws_cat["A1"] = "Issue Category Maintenance Volume & Turnaround Analysis"
    ws_cat["A1"].font = TITLE_FONT
    ws_cat.append([])
    ws_cat.append(["Issue Category", "Total Requests", "% Share", "Open Backlog", "Avg Resolution (h)"])
    style_header_row(ws_cat, 3, 5)

    categories = [
        "HVAC and Air Conditioning",
        "Lighting",
        "Electrical Systems",
        "Plumbing and Water Leakage",
        "Access Control",
        "General Building Maintenance",
        "Elevators and Lifts",
    ]
    for idx, c_name in enumerate(categories, start=4):
        ws_cat.append([
            c_name,
            f'=COUNTIF(Cleaned_Data!G2:G{last_data_row},A{idx})',
            f'=B{idx}/SUM($B$4:$B$10)',
            f'=COUNTIFS(Cleaned_Data!G2:G{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Open")',
            f'=AVERAGEIF(Cleaned_Data!G2:G{last_data_row},A{idx},Cleaned_Data!T2:T{last_data_row})',
        ])
        for c in range(1, 6):
            ws_cat.cell(row=idx, column=c).border = THIN_BORDER
        ws_cat.cell(row=idx, column=3).number_format = "0.0%"
        ws_cat.cell(row=idx, column=5).number_format = "0.00"

    chart_cat = BarChart()
    chart_cat.type = "bar"
    chart_cat.title = "Requests by Issue Category"
    chart_cat.add_data(Reference(ws_cat, min_col=2, min_row=3, max_row=10), titles_from_data=True)
    chart_cat.set_categories(Reference(ws_cat, min_col=1, min_row=4, max_row=10))
    chart_cat.legend = None
    ws_cat.add_chart(chart_cat, "A13")

    # ---------------------------------------------------------
    # 7. Technician_Workload Sheet
    # ---------------------------------------------------------
    ws_tech["A1"] = "Technician Workload & SLA Performance Analysis"
    ws_tech["A1"].font = TITLE_FONT
    ws_tech.append([])
    ws_tech.append(["Technician Name", "Total Assigned", "Active Queue", "Completed", "SLA Met", "SLA Compliance %", "Avg Resolution (h)"])
    style_header_row(ws_tech, 3, 7)

    techs = ["Ramesh Patel", "Vikram Rao", "Deepak Singh", "Karthik Menon", "Manoj Kumar", "Suresh Iyer"]
    for idx, t_name in enumerate(techs, start=4):
        ws_tech.append([
            t_name,
            f'=COUNTIF(Cleaned_Data!K2:K{last_data_row},A{idx})',
            f'=COUNTIFS(Cleaned_Data!K2:K{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Open")',
            f'=COUNTIFS(Cleaned_Data!K2:K{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed")',
            f'=COUNTIFS(Cleaned_Data!K2:K{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},1)',
            f'=E{idx}/D{idx}',
            f'=AVERAGEIF(Cleaned_Data!K2:K{last_data_row},A{idx},Cleaned_Data!T2:T{last_data_row})',
        ])
        for c in range(1, 8):
            ws_tech.cell(row=idx, column=c).border = THIN_BORDER
        ws_tech.cell(row=idx, column=6).number_format = "0.0%"
        ws_tech.cell(row=idx, column=7).number_format = "0.00"

    ws_tech.conditional_formatting.add(
        "C4:C9",
        ColorScaleRule(start_type="min", start_color="DCFCE7", end_type="max", end_color="FEE2E2"),
    )

    chart_tech = BarChart()
    chart_tech.title = "Total Tickets Handled per Technician"
    chart_tech.add_data(Reference(ws_tech, min_col=2, min_row=3, max_row=9), titles_from_data=True)
    chart_tech.set_categories(Reference(ws_tech, min_col=1, min_row=4, max_row=9))
    chart_tech.legend = None
    ws_tech.add_chart(chart_tech, "A12")

    # ---------------------------------------------------------
    # 8. Monthly_Trends Sheet
    # ---------------------------------------------------------
    ws_trend["A1"] = "Monthly Ticket Volume & SLA Trend (Dec 2025 – Dec 2026)"
    ws_trend["A1"].font = TITLE_FONT
    ws_trend.append([])
    ws_trend.append(["Year-Month", "Total Requests", "Closed Requests", "SLA Compliance %", "Avg Resolution (h)"])
    style_header_row(ws_trend, 3, 5)

    months = sorted({r["submission_timestamp"][:7] for r in rows})
    for idx, ym in enumerate(months, start=4):
        ws_trend.append([
            ym,
            f'=COUNTIF(Cleaned_Data!U2:U{last_data_row},A{idx})',
            f'=COUNTIFS(Cleaned_Data!U2:U{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed")',
            f'=IF(C{idx}>0,COUNTIFS(Cleaned_Data!U2:U{last_data_row},A{idx},Cleaned_Data!V2:V{last_data_row},"Closed",Cleaned_Data!Q2:Q{last_data_row},1)/C{idx},0)',
            f'=AVERAGEIF(Cleaned_Data!U2:U{last_data_row},A{idx},Cleaned_Data!T2:T{last_data_row})',
        ])
        for c in range(1, 6):
            ws_trend.cell(row=idx, column=c).border = THIN_BORDER
        ws_trend.cell(row=idx, column=4).number_format = "0.0%"
        ws_trend.cell(row=idx, column=5).number_format = "0.00"

    chart_tr = LineChart()
    chart_tr.title = "Monthly Maintenance Request Volume"
    chart_tr.add_data(Reference(ws_trend, min_col=2, max_col=3, min_row=3, max_row=3 + len(months)), titles_from_data=True)
    chart_tr.set_categories(Reference(ws_trend, min_col=1, min_row=4, max_row=3 + len(months)))
    ws_trend.add_chart(chart_tr, "G3")

    # ---------------------------------------------------------
    # 9. Documentation Sheet
    # ---------------------------------------------------------
    doc_rows = [
        ("SBSM Excel Analytics Workbook — Documentation & Assumptions", ""),
        ("Disclaimer", "All 1,250 records are 100% synthetic (Apex Commercial Properties Pvt. Ltd. simulated case study)."),
        ("Canonical Rule (RULE-08)", "Open Requests = status IN (Open, Assigned, In Progress, On Hold). Closed Requests = status IN (Resolved, Closed)."),
        ("SLA Clock Assumption", "24/7 calendar hours: sla_due_timestamp = submission_timestamp + sla_target_hours (Critical 4h, High 12h, Medium 24h, Low 72h)."),
        ("Evaluation Snapshot", "Overdue status for active open requests is evaluated against 2026-12-01 23:59:00."),
        ("Excel Formula Design", "All summary sheets (Executive_KPIs, SLA_Analysis, Building_Analysis, Category_Analysis, Technician_Workload, Monthly_Trends) use live Excel COUNTIFS, SUM, AVERAGEIF, and IF formulas referencing Cleaned_Data."),
        ("Note on Pivot Tables", "Summary sheets implement dynamic Pivot-equivalent aggregation tables via COUNTIFS/AVERAGEIF so metrics recalculate immediately in Excel, LibreOffice Calc, and Google Sheets without broken pivot cache dependencies."),
    ]
    for idx, (k, v) in enumerate(doc_rows, start=1):
        ws_doc.append([k, v])
        ws_doc.cell(row=idx, column=1).font = TITLE_FONT if idx == 1 else BOLD_FONT
        ws_doc.cell(row=idx, column=2).font = BODY_FONT

    for ws in [ws_kpi, ws_sla, ws_bld, ws_cat, ws_tech, ws_trend, ws_clean, ws_raw, ws_doc]:
        auto_fit_columns(ws)

    OUT_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_XLSX)
    print(f"Generated Excel workbook: {OUT_XLSX}")


if __name__ == "__main__":
    build_workbook()
