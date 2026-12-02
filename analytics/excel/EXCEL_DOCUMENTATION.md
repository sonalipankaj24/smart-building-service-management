# Excel Analysis Documentation — `SBSM_Analytics_Workbook.xlsx`

> **Workbook Location**: [SBSM_Analytics_Workbook.xlsx](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/analytics/excel/SBSM_Analytics_Workbook.xlsx)  
> **Generator Script**: [build_excel_workbook.py](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/analytics/excel/build_excel_workbook.py)

---

## Workbook Structure (9 Tabs)
1. **`Executive_KPIs`**: Live formula-driven KPI scorecard comparing synthetic baseline metrics against proposed TO-BE targets.
2. **`SLA_Analysis`**: Priority-tier breakdown (`Critical`, `High`, `Medium`, `Low`) with SLA Met, Breached, Compliance %, Avg Assignment/Resolution Hours, and embedded Column Chart.
3. **`Building_Analysis`**: Building-wise total volume, open backlog, closed count, SLA compliance %, and Column Chart.
4. **`Category_Analysis`**: Category-wise ticket distribution, % share, open backlog, average resolution hours, and Horizontal Bar Chart.
5. **`Technician_Workload`**: Technician-wise assignment load, active queue heatmap (Green-to-Red Conditional Formatting), SLA %, and Chart.
6. **`Monthly_Trends`**: 13-month (`2025-12` to `2026-12`) trend table + Line Chart.
7. **`Cleaned_Data`**: Standardized 1,250-row analytical table with calculated formula columns (`Year_Month`, `Ticket_Group`, `SLA_Status_Label`, `Assigned_Flag`) and conditional formatting on Critical tickets & SLA status.
8. **`Raw_Data`**: Unmodified synthetic export matching `maintenance_requests_synthetic.csv`.
9. **`Documentation`**: Formula dictionary, `RULE-08` alignment, and simulation disclaimer.

## Key Excel Formulas Used
- **Year-Month Extraction**: `=LEFT(B2,7)`
- **Open/Closed Grouping (`RULE-08`)**: `=IF(OR(M2="Resolved",M2="Closed"),"Closed","Open")`
- **SLA Status Label**: `=IF(V2="Closed",IF(Q2=1,"Met","Breached"),IF(R2=1,"Active Overdue","Active Within SLA"))`
- **Multi-Criteria Aggregation (Pivot-Equivalent)**: `COUNTIFS(...)`, `AVERAGEIF(...)`, `COUNTIF(...)` referencing `Cleaned_Data` ranges so numbers update automatically across Excel, LibreOffice, and Google Sheets.
