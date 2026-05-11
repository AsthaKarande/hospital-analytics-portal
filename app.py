"""
=============================================================
  HOSPITAL ANALYTICS PORTAL — FLASK APPLICATION
  📁 FILE LOCATION: hospital_portal/app.py
=============================================================
"""

from flask import Flask, render_template, request, jsonify, send_file
import sqlite3, pickle, os, io
import pandas as pd
import numpy as np

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "database", "hospital.db")

with open(os.path.join(BASE_DIR, "model", "readmission_model.pkl"), "rb") as f:
    MODEL = pickle.load(f)
with open(os.path.join(BASE_DIR, "model", "encoders.pkl"), "rb") as f:
    ENCODERS = pickle.load(f)
with open(os.path.join(BASE_DIR, "model", "features.pkl"), "rb") as f:
    FEATURES = pickle.load(f)
with open(os.path.join(BASE_DIR, "model", "model_info.pkl"), "rb") as f:
    MODEL_INFO = pickle.load(f)

def query_db(sql, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur  = conn.execute(sql, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

@app.route("/")
def index():
    kpi = query_db("""
        SELECT COUNT(*) AS total_patients,
               SUM(readmitted_30days) AS total_readmitted,
               ROUND(AVG(readmitted_30days)*100,1) AS readmission_rate,
               ROUND(AVG(length_of_stay),1) AS avg_los,
               ROUND(AVG(treatment_cost),0) AS avg_cost,
               ROUND(AVG(emergency_admit)*100,1) AS emergency_pct
        FROM patients
    """)[0]
    dept_stats = query_db("""
        SELECT department, COUNT(*) AS total,
               ROUND(AVG(readmitted_30days)*100,1) AS rate
        FROM patients GROUP BY department ORDER BY rate DESC
    """)
    risk_dist = query_db("""
        SELECT risk_level, COUNT(*) AS count
        FROM patients GROUP BY risk_level
    """)
    return render_template("index.html", kpi=kpi,
                           dept_stats=dept_stats, risk_dist=risk_dist,
                           model_info=MODEL_INFO)

@app.route("/dashboard")
def dashboard():
    dept_data = query_db("""
        SELECT department, COUNT(*) AS total,
               SUM(readmitted_30days) AS readmitted,
               ROUND(AVG(readmitted_30days)*100,1) AS rate,
               ROUND(AVG(length_of_stay),1) AS avg_los,
               ROUND(AVG(treatment_cost),0) AS avg_cost
        FROM patients GROUP BY department ORDER BY rate DESC
    """)
    monthly = query_db("""
        SELECT SUBSTR(admission_date,1,7) AS month,
               COUNT(*) AS admissions,
               SUM(readmitted_30days) AS readmissions
        FROM patients GROUP BY month ORDER BY month
    """)
    age_groups = query_db("""
        SELECT CASE WHEN age<18 THEN 'Child (0-17)'
                    WHEN age<35 THEN 'Young (18-34)'
                    WHEN age<50 THEN 'Adult (35-49)'
                    WHEN age<65 THEN 'Middle (50-64)'
                    ELSE 'Senior (65+)' END AS age_group,
               COUNT(*) AS total,
               ROUND(AVG(readmitted_30days)*100,1) AS rate
        FROM patients GROUP BY age_group
    """)
    insurance = query_db("""
        SELECT insurance_type, COUNT(*) AS total,
               ROUND(AVG(readmitted_30days)*100,1) AS rate
        FROM patients GROUP BY insurance_type ORDER BY total DESC
    """)
    top_diag = query_db("""
        SELECT diagnosis, COUNT(*) AS total,
               ROUND(AVG(readmitted_30days)*100,1) AS rate
        FROM patients GROUP BY diagnosis ORDER BY rate DESC LIMIT 8
    """)
    return render_template("dashboard.html", dept_data=dept_data,
                           monthly=monthly, age_groups=age_groups,
                           insurance=insurance, top_diag=top_diag)

@app.route("/predict", methods=["GET","POST"])
def predict():
    result = None
    if request.method == "POST":
        try:
            age             = int(request.form["age"])
            gender          = request.form["gender"]
            department      = request.form["department"]
            diagnosis       = request.form["diagnosis"]
            insurance_type  = request.form["insurance_type"]
            length_of_stay  = int(request.form["length_of_stay"])
            prev_admissions = int(request.form["prev_admissions"])
            comorbidities   = int(request.form["comorbidities"])
            emergency_admit = int(request.form["emergency_admit"])
            treatment_cost  = float(request.form["treatment_cost"])

            gender_enc = ENCODERS["gender"].transform([gender])[0]
            dept_enc   = ENCODERS["department"].transform([department])[0]
            diag_enc   = ENCODERS["diagnosis"].transform([diagnosis])[0]
            ins_enc    = ENCODERS["insurance_type"].transform([insurance_type])[0]

            age_group        = (0 if age<18 else 1 if age<35 else
                                2 if age<50 else 3 if age<65 else 4)
            cost_per_day     = treatment_cost / max(length_of_stay, 1)
            high_comorbidity = 1 if comorbidities >= 2 else 0
            repeat_patient   = 1 if prev_admissions > 0 else 0

            sample = pd.DataFrame([{
                "age": age, "gender_encoded": gender_enc,
                "dept_encoded": dept_enc, "diag_encoded": diag_enc,
                "ins_encoded": ins_enc, "length_of_stay": length_of_stay,
                "prev_admissions": prev_admissions, "comorbidities": comorbidities,
                "emergency_admit": emergency_admit, "age_group": age_group,
                "cost_per_day": cost_per_day, "high_comorbidity": high_comorbidity,
                "repeat_patient": repeat_patient,
            }])

            risk_score = float(MODEL.predict_proba(sample)[0][1])
            prediction = int(MODEL.predict(sample)[0])
            risk_level = ("High" if risk_score>=0.65 else
                          "Medium" if risk_score>=0.45 else "Low")

            recs = []
            if prev_admissions >= 2: recs.append("Schedule follow-up within 7 days of discharge.")
            if comorbidities   >= 2: recs.append("Coordinate with specialist for comorbidity management.")
            if emergency_admit:      recs.append("Ensure comprehensive discharge planning & medication review.")
            if age >= 65:            recs.append("Arrange home care support post-discharge.")
            if not recs:             recs.append("Standard post-discharge monitoring recommended.")

            result = {
                "risk_score":   round(risk_score*100, 1),
                "risk_level":   risk_level,
                "prediction":   prediction,
                "recs":         recs,
                "patient_name": request.form.get("patient_name", "Patient"),
            }
        except Exception as e:
            result = {"error": str(e)}

    return render_template("predict.html", model_info=MODEL_INFO,
                           departments=MODEL_INFO["departments"],
                           diagnoses=MODEL_INFO["diagnoses"],
                           insurances=MODEL_INFO["insurances"],
                           result=result)

@app.route("/records")
def records():
    dept_filter = request.args.get("department", "All")
    risk_filter = request.args.get("risk_level",  "All")
    search      = request.args.get("search", "").strip()
    sql = "SELECT * FROM patients WHERE 1=1"
    params = []
    if dept_filter != "All": sql += " AND department=?";  params.append(dept_filter)
    if risk_filter != "All": sql += " AND risk_level=?";  params.append(risk_filter)
    if search:
        sql += " AND (full_name LIKE ? OR patient_id LIKE ?)";
        params += [f"%{search}%", f"%{search}%"]
    sql += " ORDER BY admission_date DESC LIMIT 100"
    patients = query_db(sql, params)
    total    = query_db("SELECT COUNT(*) AS c FROM patients")[0]["c"]
    return render_template("records.html", patients=patients, total=total,
                           depts=["All"]+MODEL_INFO["departments"],
                           risks=["All","High","Medium","Low"],
                           dept_filter=dept_filter,
                           risk_filter=risk_filter, search=search)

@app.route("/reports")
def reports():
    dept_kpi = query_db("""
        SELECT department, COUNT(*) AS total_patients,
               SUM(readmitted_30days) AS readmitted,
               ROUND(AVG(readmitted_30days)*100,1) AS readmission_rate,
               ROUND(AVG(length_of_stay),1) AS avg_los,
               ROUND(AVG(treatment_cost),0) AS avg_cost,
               SUM(treatment_cost) AS total_revenue
        FROM patients GROUP BY department ORDER BY total_revenue DESC
    """)
    return render_template("reports.html", dept_kpi=dept_kpi, model_info=MODEL_INFO)

@app.route("/download_report")
def download_report():
    try:
        from openpyxl import Workbook
        from openpyxl.styles import PatternFill, Font, Alignment
        from openpyxl.utils import get_column_letter
        wb  = Workbook()
        ws1 = wb.active
        ws1.title = "KPI Summary"
        hfill = PatternFill("solid", fgColor="1A3C5E")
        hfont = Font(color="FFFFFF", bold=True, size=11)
        ws1["A1"] = "HOSPITAL ANALYTICS — KPI REPORT"
        ws1["A1"].font = Font(color="1A3C5E", bold=True, size=15)
        ws1.merge_cells("A1:F1")
        ws1["A1"].alignment = Alignment(horizontal="center")
        headers = ["Department","Total Patients","Readmitted","Readmission Rate","Avg LOS","Avg Cost (₹)"]
        for col, h in enumerate(headers, 1):
            c = ws1.cell(row=3, column=col, value=h)
            c.fill = hfill; c.font = hfont
            c.alignment = Alignment(horizontal="center")
        dept_data = query_db("""
            SELECT department, COUNT(*) AS total, SUM(readmitted_30days) AS readmitted,
                   ROUND(AVG(readmitted_30days)*100,1) AS rate,
                   ROUND(AVG(length_of_stay),1) AS avg_los,
                   ROUND(AVG(treatment_cost),0) AS avg_cost
            FROM patients GROUP BY department ORDER BY rate DESC
        """)
        for i, row in enumerate(dept_data, 4):
            vals = [row["department"], row["total"], row["readmitted"],
                    f"{row['rate']}%", row["avg_los"], f"₹{row['avg_cost']:,}"]
            for col, val in enumerate(vals, 1):
                ws1.cell(row=i, column=col, value=val).alignment = Alignment(horizontal="center")
        for col in range(1,7): ws1.column_dimensions[get_column_letter(col)].width = 22
        ws2 = wb.create_sheet("All Patients")
        all_p = query_db("SELECT * FROM patients ORDER BY admission_date DESC")
        if all_p:
            cols = list(all_p[0].keys())
            for ci, h in enumerate(cols,1):
                c = ws2.cell(row=1,column=ci,value=h.replace("_"," ").title())
                c.fill=hfill; c.font=hfont
            for ri, pat in enumerate(all_p,2):
                for ci, k in enumerate(cols,1):
                    ws2.cell(row=ri,column=ci,value=pat[k])
            for col in range(1,len(cols)+1): ws2.column_dimensions[get_column_letter(col)].width=18
        buf = io.BytesIO()
        wb.save(buf); buf.seek(0)
        return send_file(buf, as_attachment=True,
                         download_name="Hospital_Analytics_Report.xlsx",
                         mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e:
        return f"Error: {e}", 500

@app.route("/api/diagnoses/<department>")
def api_diagnoses(department):
    diag_map = {
        "Cardiology":       ["Heart Failure","Myocardial Infarction","Arrhythmia","Hypertension"],
        "Orthopedics":      ["Hip Fracture","Knee Replacement","Spinal Stenosis","Osteoporosis"],
        "Neurology":        ["Stroke","Epilepsy","Parkinson's Disease","Migraine"],
        "General Medicine": ["Diabetes Type 2","Pneumonia","UTI","Anemia"],
        "Oncology":         ["Lung Cancer","Breast Cancer","Colorectal Cancer","Leukemia"],
        "Pediatrics":       ["Asthma","Typhoid","Dengue Fever","Malnutrition"],
        "Pulmonology":      ["COPD","Tuberculosis","Bronchitis","Sleep Apnea"],
    }
    return jsonify(diag_map.get(department, []))

if __name__ == "__main__":
    print("🏥 Hospital Analytics Portal starting...")
    print("🌐 Open: http://127.0.0.1:5000")
    app.run(debug=True)
