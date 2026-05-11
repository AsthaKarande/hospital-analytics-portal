"""
=============================================================
  HOSPITAL ANALYTICS PORTAL — EXCEL REPORT GENERATOR
  Step 5: Generates a professional standalone Excel report

  📁 FILE LOCATION: hospital_portal/reports/generate_report.py
=============================================================
"""

import os, sqlite3, pickle
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (PatternFill, Font, Alignment,
                              Border, Side, GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.chart.series import DataPoint
from datetime import datetime

# ─────────────────────────────────────────
# DYNAMIC PATHS
# ─────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH    = os.path.join(BASE_DIR, "database", "hospital.db")
MODEL_PATH = os.path.join(BASE_DIR, "model", "model_info.pkl")
OUT_PATH   = os.path.join(BASE_DIR, "reports", "Hospital_Analytics_Report.xlsx")

# ─────────────────────────────────────────
# STYLE CONSTANTS
# ─────────────────────────────────────────
DARK_BLUE  = "1A3C5E"
MED_BLUE   = "2E86AB"
LIGHT_BLUE = "D6EAF8"
ACCENT     = "E74C3C"
GREEN      = "27AE60"
ORANGE     = "F39C12"
WHITE      = "FFFFFF"
LIGHT_GRAY = "F2F3F4"
MID_GRAY   = "BDC3C7"

def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def font(color=None, bold=False, size=11, italic=False):
    return Font(name="Arial", color=color or "000000",
                bold=bold, size=size, italic=italic)

def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

def border(style="thin"):
    s = Side(style=style, color=MID_GRAY)
    return Border(left=s, right=s, top=s, bottom=s)

def thick_bottom():
    return Border(bottom=Side(style="medium", color=DARK_BLUE))

def query(sql):
    conn = sqlite3.connect(DB_PATH)
    df   = pd.read_sql(sql, conn)
    conn.close()
    return df

def style_header_row(ws, row, col_start, col_end,
                     bg=DARK_BLUE, fg=WHITE, sz=11):
    for col in range(col_start, col_end + 1):
        c = ws.cell(row=row, column=col)
        c.fill      = fill(bg)
        c.font      = font(fg, bold=True, size=sz)
        c.alignment = align("center")
        c.border    = border()

def style_data_row(ws, row, col_start, col_end, alt=False):
    bg = LIGHT_GRAY if alt else WHITE
    for col in range(col_start, col_end + 1):
        c = ws.cell(row=row, column=col)
        c.fill      = fill(bg)
        c.font      = font(size=10)
        c.alignment = align("center")
        c.border    = border()

def set_col_widths(ws, widths):
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = w

print("=" * 55)
print("  HOSPITAL ANALYTICS — EXCEL REPORT GENERATOR")
print("=" * 55)

# ─────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────
print("\n📦 Loading data...")
with open(MODEL_PATH, "rb") as f:
    model_info = pickle.load(f)

kpi_df    = query("""
    SELECT COUNT(*) AS total_patients,
           SUM(readmitted_30days)              AS total_readmitted,
           ROUND(AVG(readmitted_30days)*100,1) AS readmission_rate,
           ROUND(AVG(length_of_stay),1)        AS avg_los,
           ROUND(AVG(treatment_cost),0)        AS avg_cost,
           SUM(treatment_cost)                 AS total_revenue,
           ROUND(AVG(emergency_admit)*100,1)   AS emergency_pct
    FROM patients
""")
dept_df   = query("""
    SELECT department,
           COUNT(*)                              AS total_patients,
           SUM(readmitted_30days)                AS readmitted,
           ROUND(AVG(readmitted_30days)*100,1)   AS readmission_rate,
           ROUND(AVG(length_of_stay),1)          AS avg_los,
           ROUND(AVG(treatment_cost),0)          AS avg_cost,
           SUM(treatment_cost)                   AS total_revenue
    FROM patients GROUP BY department ORDER BY readmission_rate DESC
""")
monthly_df = query("""
    SELECT SUBSTR(admission_date,1,7) AS month,
           COUNT(*)                   AS admissions,
           SUM(readmitted_30days)     AS readmissions
    FROM patients GROUP BY month ORDER BY month
""")
risk_df   = query("""
    SELECT risk_level, COUNT(*) AS count,
           ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM patients),1) AS pct
    FROM patients GROUP BY risk_level
""")
ins_df    = query("""
    SELECT insurance_type, COUNT(*) AS total,
           ROUND(AVG(readmitted_30days)*100,1) AS readmission_rate
    FROM patients GROUP BY insurance_type ORDER BY total DESC
""")
diag_df   = query("""
    SELECT diagnosis, COUNT(*) AS total,
           ROUND(AVG(readmitted_30days)*100,1) AS readmission_rate
    FROM patients GROUP BY diagnosis ORDER BY readmission_rate DESC LIMIT 10
""")
all_df    = query("SELECT * FROM patients ORDER BY admission_date DESC")

kpi = kpi_df.iloc[0]
wb  = Workbook()

# ══════════════════════════════════════════════════════
# SHEET 1 — COVER PAGE
# ══════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "Cover"
ws1.sheet_view.showGridLines = False

# Title block
ws1.row_dimensions[3].height = 40
ws1.row_dimensions[4].height = 30
ws1.row_dimensions[5].height = 20

ws1.merge_cells("B3:H3")
c = ws1["B3"]
c.value      = "HOSPITAL ANALYTICS PORTAL"
c.font       = font(DARK_BLUE, bold=True, size=26)
c.alignment  = align("left", "center")

ws1.merge_cells("B4:H4")
c = ws1["B4"]
c.value      = "Patient Readmission Risk Analysis & Operational Intelligence Report"
c.font       = font(MED_BLUE, size=13)
c.alignment  = align("left", "center")

ws1.merge_cells("B5:H5")
c = ws1["B5"]
c.value      = f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}"
c.font       = font("888888", size=10, italic=True)
c.alignment  = align("left", "center")

# Divider
for col in range(2, 9):
    c = ws1.cell(row=6, column=col)
    c.fill   = fill(DARK_BLUE)
    c.border = Border(bottom=Side(style="medium", color=DARK_BLUE))
ws1.row_dimensions[6].height = 4

# KPI Summary on cover
ws1.row_dimensions[8].height = 20
ws1["B8"]       = "KEY METRICS AT A GLANCE"
ws1["B8"].font  = font(DARK_BLUE, bold=True, size=12)

kpi_items = [
    ("Total Patients",       str(int(kpi["total_patients"])),           MED_BLUE),
    ("Total Readmitted",     str(int(kpi["total_readmitted"])),         ACCENT),
    ("Readmission Rate",     f"{kpi['readmission_rate']}%",             ACCENT),
    ("Avg Length of Stay",   f"{kpi['avg_los']} days",                  MED_BLUE),
    ("Avg Treatment Cost",   f"₹{int(kpi['avg_cost']):,}",             GREEN),
    ("Total Revenue",        f"₹{int(kpi['total_revenue']):,}",        GREEN),
    ("Emergency Admissions", f"{kpi['emergency_pct']}%",               ORANGE),
    ("AI Model Accuracy",    f"{model_info['accuracy']*100:.1f}%",     GREEN),
]
for i, (label, value, color) in enumerate(kpi_items):
    row = 10 + i * 3
    ws1.row_dimensions[row].height   = 18
    ws1.row_dimensions[row+1].height = 22
    ws1.merge_cells(f"B{row}:D{row}")
    ws1.merge_cells(f"B{row+1}:D{row+1}")
    lc = ws1.cell(row=row,   column=2, value=label)
    vc = ws1.cell(row=row+1, column=2, value=value)
    lc.font      = font("555555", size=9)
    vc.font      = font(color,   bold=True, size=18)
    lc.alignment = align("left")
    vc.alignment = align("left")
    for col in range(2, 5):
        ws1.cell(row=row,   column=col).fill = fill(LIGHT_GRAY)
        ws1.cell(row=row+1, column=col).fill = fill(LIGHT_GRAY)
        ws1.cell(row=row+2, column=col).fill = fill(WHITE)

# Table of contents
ws1["F8"]      = "REPORT CONTENTS"
ws1["F8"].font = font(DARK_BLUE, bold=True, size=12)
toc = [
    ("Sheet 1", "Cover Page & KPI Summary"),
    ("Sheet 2", "Department Performance"),
    ("Sheet 3", "Monthly Trends"),
    ("Sheet 4", "Risk & Insurance Analysis"),
    ("Sheet 5", "Top Diagnoses"),
    ("Sheet 6", "AI Model Performance"),
    ("Sheet 7", "All Patient Records"),
]
for i, (sheet, desc) in enumerate(toc, 10):
    r = 9 + i
    ws1.cell(row=r, column=6, value=sheet).font = font(MED_BLUE, bold=True, size=10)
    ws1.cell(row=r, column=7, value=desc).font  = font(size=10)
    ws1.row_dimensions[r].height = 18

set_col_widths(ws1, [3, 18, 18, 18, 3, 14, 32])
print("  ✅ Sheet 1: Cover Page")

# ══════════════════════════════════════════════════════
# SHEET 2 — DEPARTMENT PERFORMANCE
# ══════════════════════════════════════════════════════
ws2 = wb.create_sheet("Department Performance")
ws2.sheet_view.showGridLines = False

ws2.merge_cells("A1:G1")
c = ws2["A1"]
c.value     = "DEPARTMENT PERFORMANCE ANALYSIS"
c.font      = font(WHITE, bold=True, size=14)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws2.row_dimensions[1].height = 32

ws2.merge_cells("A2:G2")
ws2["A2"].value     = f"Data as of {datetime.now().strftime('%d %B %Y')}"
ws2["A2"].font      = font("888888", size=9, italic=True)
ws2["A2"].alignment = align("center")

headers = ["Department","Total Patients","Readmitted","Readmission Rate",
           "Avg LOS (days)","Avg Cost (₹)","Total Revenue (₹)"]
for col, h in enumerate(headers, 1):
    ws2.cell(row=4, column=col, value=h)
style_header_row(ws2, 4, 1, 7)
ws2.row_dimensions[4].height = 22

for i, row in dept_df.iterrows():
    r   = i + 5
    alt = (i % 2 == 0)
    vals = [row["department"], int(row["total_patients"]),
            int(row["readmitted"]), f"{row['readmission_rate']}%",
            row["avg_los"], f"₹{int(row['avg_cost']):,}",
            f"₹{int(row['total_revenue']):,}"]
    for col, val in enumerate(vals, 1):
        ws2.cell(row=r, column=col, value=val)
    style_data_row(ws2, r, 1, 7, alt)
    ws2.row_dimensions[r].height = 18
    # Color-code readmission rate
    rate_cell = ws2.cell(row=r, column=4)
    rate = row["readmission_rate"]
    rate_cell.font = font(ACCENT if rate > 18 else ORANGE if rate > 14 else GREEN,
                          bold=True, size=10)

# Totals row
tr = len(dept_df) + 5
ws2.cell(row=tr, column=1, value="TOTAL / AVERAGE").font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=2, value=f'=SUM(B5:B{tr-1})').font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=3, value=f'=SUM(C5:C{tr-1})').font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=4, value=f'=AVERAGE(D5:D{tr-1})').font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=5, value=f'=AVERAGE(E5:E{tr-1})').font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=6, value=f'=AVERAGE(F5:F{tr-1})').font = font(WHITE, bold=True, size=10)
ws2.cell(row=tr, column=7, value=f'=SUM(G5:G{tr-1})').font = font(WHITE, bold=True, size=10)
for col in range(1, 8):
    ws2.cell(row=tr, column=col).fill      = fill(DARK_BLUE)
    ws2.cell(row=tr, column=col).alignment = align("center")
    ws2.cell(row=tr, column=col).border    = border()
ws2.row_dimensions[tr].height = 20

# Bar chart — readmission rates
chart2 = BarChart()
chart2.type   = "col"
chart2.title  = "Readmission Rate by Department (%)"
chart2.y_axis.title = "Rate (%)"
chart2.x_axis.title = "Department"
chart2.style  = 10
chart2.width  = 18
chart2.height = 12
data2  = Reference(ws2, min_col=4, min_row=4, max_row=4+len(dept_df))
cats2  = Reference(ws2, min_col=1, min_row=5, max_row=4+len(dept_df))
chart2.add_data(data2, titles_from_data=True)
chart2.set_categories(cats2)
chart2.series[0].graphicalProperties.solidFill = MED_BLUE
ws2.add_chart(chart2, f"A{tr+3}")

set_col_widths(ws2, [20, 15, 13, 17, 14, 18, 20])
print("  ✅ Sheet 2: Department Performance")

# ══════════════════════════════════════════════════════
# SHEET 3 — MONTHLY TRENDS
# ══════════════════════════════════════════════════════
ws3 = wb.create_sheet("Monthly Trends")
ws3.sheet_view.showGridLines = False

ws3.merge_cells("A1:D1")
c = ws3["A1"]
c.value     = "MONTHLY ADMISSION & READMISSION TRENDS"
c.font      = font(WHITE, bold=True, size=14)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws3.row_dimensions[1].height = 32

headers3 = ["Month", "Total Admissions", "Readmissions", "Readmission Rate (%)"]
for col, h in enumerate(headers3, 1):
    ws3.cell(row=3, column=col, value=h)
style_header_row(ws3, 3, 1, 4)
ws3.row_dimensions[3].height = 22

for i, row in monthly_df.iterrows():
    r   = i + 4
    alt = (i % 2 == 0)
    rate_formula = f"=IF(B{r}>0,C{r}/B{r}*100,0)"
    vals = [row["month"], int(row["admissions"]), int(row["readmissions"]), rate_formula]
    for col, val in enumerate(vals, 1):
        ws3.cell(row=r, column=col, value=val)
    style_data_row(ws3, r, 1, 4, alt)
    ws3.row_dimensions[r].height = 16
    ws3.cell(row=r, column=4).number_format = "0.0"

# Line chart
last_r = len(monthly_df) + 3
chart3  = LineChart()
chart3.title       = "Monthly Admissions vs Readmissions"
chart3.y_axis.title= "Number of Patients"
chart3.x_axis.title= "Month"
chart3.style       = 10
chart3.width       = 22
chart3.height      = 13
data3a = Reference(ws3, min_col=2, min_row=3, max_row=last_r)
data3b = Reference(ws3, min_col=3, min_row=3, max_row=last_r)
cats3  = Reference(ws3, min_col=1, min_row=4, max_row=last_r)
chart3.add_data(data3a, titles_from_data=True)
chart3.add_data(data3b, titles_from_data=True)
chart3.set_categories(cats3)
chart3.series[0].graphicalProperties.line.solidFill = MED_BLUE
chart3.series[1].graphicalProperties.line.solidFill = ACCENT
ws3.add_chart(chart3, f"A{last_r+3}")

set_col_widths(ws3, [12, 18, 14, 20])
print("  ✅ Sheet 3: Monthly Trends")

# ══════════════════════════════════════════════════════
# SHEET 4 — RISK & INSURANCE
# ══════════════════════════════════════════════════════
ws4 = wb.create_sheet("Risk & Insurance")
ws4.sheet_view.showGridLines = False

ws4.merge_cells("A1:E1")
c = ws4["A1"]
c.value     = "RISK LEVEL & INSURANCE TYPE ANALYSIS"
c.font      = font(WHITE, bold=True, size=14)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws4.row_dimensions[1].height = 32

# Risk table
ws4["A3"]      = "RISK LEVEL DISTRIBUTION"
ws4["A3"].font = font(DARK_BLUE, bold=True, size=12)
for col, h in enumerate(["Risk Level","Patient Count","Percentage (%)"], 1):
    ws4.cell(row=4, column=col, value=h)
style_header_row(ws4, 4, 1, 3, bg=MED_BLUE)

risk_colors = {"High": ACCENT, "Medium": ORANGE, "Low": GREEN}
for i, row in risk_df.iterrows():
    r = i + 5
    ws4.cell(row=r, column=1, value=row["risk_level"])
    ws4.cell(row=r, column=2, value=int(row["count"]))
    ws4.cell(row=r, column=3, value=float(row["pct"]))
    style_data_row(ws4, r, 1, 3, i % 2 == 0)
    ws4.cell(row=r, column=1).font = font(risk_colors.get(row["risk_level"], "000000"), bold=True, size=10)
    ws4.cell(row=r, column=3).number_format = "0.0%"
    ws4.row_dimensions[r].height = 18

# Pie chart for risk
chart4p = PieChart()
chart4p.title  = "Patient Risk Distribution"
chart4p.style  = 10
chart4p.width  = 14
chart4p.height = 12
data4p = Reference(ws4, min_col=2, min_row=4, max_row=4+len(risk_df))
cats4p = Reference(ws4, min_col=1, min_row=5, max_row=4+len(risk_df))
chart4p.add_data(data4p, titles_from_data=True)
chart4p.set_categories(cats4p)
ws4.add_chart(chart4p, "E3")

# Insurance table
ins_start = len(risk_df) + 8
ws4.cell(row=ins_start, column=1, value="INSURANCE TYPE ANALYSIS").font = font(DARK_BLUE, bold=True, size=12)
for col, h in enumerate(["Insurance Type","Total Patients","Readmission Rate (%)"], 1):
    ws4.cell(row=ins_start+1, column=col, value=h)
style_header_row(ws4, ins_start+1, 1, 3, bg=MED_BLUE)

for i, row in ins_df.iterrows():
    r = ins_start + 2 + i
    ws4.cell(row=r, column=1, value=row["insurance_type"])
    ws4.cell(row=r, column=2, value=int(row["total"]))
    ws4.cell(row=r, column=3, value=float(row["readmission_rate"]))
    style_data_row(ws4, r, 1, 3, i % 2 == 0)
    ws4.cell(row=r, column=3).number_format = "0.0"
    ws4.row_dimensions[r].height = 18

set_col_widths(ws4, [22, 16, 20, 5, 5])
print("  ✅ Sheet 4: Risk & Insurance")

# ══════════════════════════════════════════════════════
# SHEET 5 — TOP DIAGNOSES
# ══════════════════════════════════════════════════════
ws5 = wb.create_sheet("Top Diagnoses")
ws5.sheet_view.showGridLines = False

ws5.merge_cells("A1:C1")
c = ws5["A1"]
c.value     = "TOP 10 DIAGNOSES BY READMISSION RATE"
c.font      = font(WHITE, bold=True, size=14)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws5.row_dimensions[1].height = 32

for col, h in enumerate(["Diagnosis","Total Cases","Readmission Rate (%)"], 1):
    ws5.cell(row=3, column=col, value=h)
style_header_row(ws5, 3, 1, 3)
ws5.row_dimensions[3].height = 22

for i, row in diag_df.iterrows():
    r   = i + 4
    alt = (i % 2 == 0)
    ws5.cell(row=r, column=1, value=row["diagnosis"])
    ws5.cell(row=r, column=2, value=int(row["total"]))
    ws5.cell(row=r, column=3, value=float(row["readmission_rate"]))
    style_data_row(ws5, r, 1, 3, alt)
    ws5.row_dimensions[r].height = 18
    rate = row["readmission_rate"]
    ws5.cell(row=r, column=3).font = font(ACCENT if rate>20 else ORANGE if rate>15 else GREEN, bold=True, size=10)
    ws5.cell(row=r, column=3).number_format = "0.0"

# Bar chart
last5  = len(diag_df) + 3
chart5 = BarChart()
chart5.type        = "col"
chart5.title       = "Readmission Rate by Diagnosis (%)"
chart5.y_axis.title= "Rate (%)"
chart5.style       = 10
chart5.width       = 20
chart5.height      = 14
data5  = Reference(ws5, min_col=3, min_row=3, max_row=last5)
cats5  = Reference(ws5, min_col=1, min_row=4, max_row=last5)
chart5.add_data(data5, titles_from_data=True)
chart5.set_categories(cats5)
chart5.series[0].graphicalProperties.solidFill = ACCENT
ws5.add_chart(chart5, f"E3")

set_col_widths(ws5, [26, 14, 20])
print("  ✅ Sheet 5: Top Diagnoses")

# ══════════════════════════════════════════════════════
# SHEET 6 — AI MODEL PERFORMANCE
# ══════════════════════════════════════════════════════
ws6 = wb.create_sheet("AI Model Performance")
ws6.sheet_view.showGridLines = False

ws6.merge_cells("A1:D1")
c = ws6["A1"]
c.value     = "AI MODEL PERFORMANCE REPORT"
c.font      = font(WHITE, bold=True, size=14)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws6.row_dimensions[1].height = 32

metrics = [
    ("Model Name",           model_info["model_name"],                   MED_BLUE),
    ("Accuracy",             f"{model_info['accuracy']*100:.1f}%",       GREEN),
    ("AUC-ROC Score",        f"{model_info['auc_roc']:.3f}",            GREEN),
    ("F1 Score",             f"{model_info['f1_score']:.3f}",           ORANGE),
    ("Precision",            f"{model_info['precision']*100:.1f}%",      MED_BLUE),
    ("Recall",               f"{model_info['recall']*100:.1f}%",         MED_BLUE),
    ("Cross-Val Mean AUC",   f"{model_info['cv_mean_auc']:.3f}",        GREEN),
    ("Training Features",    str(len(model_info["features"])),           MED_BLUE),
]
ws6["A3"]      = "MODEL METRICS"
ws6["A3"].font = font(DARK_BLUE, bold=True, size=12)
for col, h in enumerate(["Metric","Value"], 1):
    ws6.cell(row=4, column=col, value=h)
style_header_row(ws6, 4, 1, 2, bg=MED_BLUE)

for i, (label, value, color) in enumerate(metrics):
    r = i + 5
    ws6.cell(row=r, column=1, value=label)
    ws6.cell(row=r, column=2, value=value)
    style_data_row(ws6, r, 1, 2, i % 2 == 0)
    ws6.cell(row=r, column=1).alignment = align("left")
    ws6.cell(row=r, column=2).font      = font(color, bold=True, size=11)
    ws6.cell(row=r, column=2).alignment = align("center")
    ws6.row_dimensions[r].height        = 20

feat_start = len(metrics) + 7
ws6.cell(row=feat_start, column=1, value="FEATURES USED BY MODEL").font = font(DARK_BLUE, bold=True, size=12)
for col, h in enumerate(["#","Feature Name","Description"], 1):
    ws6.cell(row=feat_start+1, column=col, value=h)
style_header_row(ws6, feat_start+1, 1, 3, bg=MED_BLUE)

feat_desc = {
    "age":             "Patient's age in years",
    "gender_encoded":  "Gender (encoded: Female=0, Male=1)",
    "dept_encoded":    "Hospital department (label encoded)",
    "diag_encoded":    "Primary diagnosis (label encoded)",
    "ins_encoded":     "Insurance type (label encoded)",
    "length_of_stay":  "Number of days admitted",
    "prev_admissions": "Prior hospital visits in last 12 months",
    "comorbidities":   "Number of concurrent diseases",
    "emergency_admit": "Emergency (1) or Planned (0) admission",
    "age_group":       "Age bracket (0=Child to 4=Senior)",
    "cost_per_day":    "Treatment cost divided by length of stay",
    "high_comorbidity":"Flag: 1 if 2+ comorbidities",
    "repeat_patient":  "Flag: 1 if has prior admissions",
}
for i, feat in enumerate(model_info["features"]):
    r = feat_start + 2 + i
    ws6.cell(row=r, column=1, value=i+1)
    ws6.cell(row=r, column=2, value=feat)
    ws6.cell(row=r, column=3, value=feat_desc.get(feat, ""))
    style_data_row(ws6, r, 1, 3, i%2==0)
    ws6.row_dimensions[r].height = 17

set_col_widths(ws6, [28, 22, 42])
print("  ✅ Sheet 6: AI Model Performance")

# ══════════════════════════════════════════════════════
# SHEET 7 — ALL PATIENT RECORDS
# ══════════════════════════════════════════════════════
ws7 = wb.create_sheet("All Patient Records")
ws7.sheet_view.showGridLines = False

ws7.merge_cells("A1:S1")
c = ws7["A1"]
c.value     = f"ALL PATIENT RECORDS  ({len(all_df)} patients)"
c.font      = font(WHITE, bold=True, size=13)
c.fill      = fill(DARK_BLUE)
c.alignment = align("center")
ws7.row_dimensions[1].height = 28

display_cols = ["patient_id","full_name","age","gender","blood_group","city",
                "department","diagnosis","admission_date","discharge_date",
                "length_of_stay","insurance_type","prev_admissions",
                "comorbidities","emergency_admit","treatment_cost",
                "risk_level","readmitted_30days"]
col_labels   = ["Patient ID","Full Name","Age","Gender","Blood Group","City",
                "Department","Diagnosis","Admission","Discharge",
                "LOS (days)","Insurance","Prev Admits","Comorbidities",
                "Emergency","Cost (₹)","Risk Level","Readmitted (30d)"]

for col, label in enumerate(col_labels, 1):
    ws7.cell(row=2, column=col, value=label)
style_header_row(ws7, 2, 1, len(col_labels))
ws7.row_dimensions[2].height = 20

for ri, (_, row) in enumerate(all_df[display_cols].iterrows()):
    r   = ri + 3
    alt = (ri % 2 == 0)
    for ci, col in enumerate(display_cols, 1):
        val = row[col]
        if pd.isna(val): val = ""
        ws7.cell(row=r, column=ci, value=val)
    style_data_row(ws7, r, 1, len(display_cols), alt)
    ws7.row_dimensions[r].height = 15

    # Colour-code risk column
    risk_col  = display_cols.index("risk_level") + 1
    risk_val  = row["risk_level"]
    rc = ws7.cell(row=r, column=risk_col)
    rc.font = font(
        ACCENT if risk_val=="High" else ORANGE if risk_val=="Medium" else GREEN,
        bold=True, size=9
    )

col_widths7 = [10,20,5,7,10,12,16,18,11,11,9,20,10,12,9,14,10,12]
set_col_widths(ws7, col_widths7)
ws7.freeze_panes = "A3"
print("  ✅ Sheet 7: All Patient Records")

# ─────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
wb.save(OUT_PATH)
print(f"\n{'='*55}")
print(f"  ✅ REPORT SAVED → reports/Hospital_Analytics_Report.xlsx")
print(f"  📊 7 sheets | {len(all_df)} patient records | Charts included")
print(f"{'='*55}")
