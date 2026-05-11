# 🏥 Hospital Analytics Portal

A full-stack data analytics web application for predicting patient readmission risk and monitoring hospital operational KPIs.

---

## 📌 Project Overview

| Item | Detail |
|------|--------|
| **Domain** | Healthcare / Operations |
| **Type** | Full-Stack Data Analytics Web App |
| **Dataset** | 500 Indian patients, 19 features |
| **ML Model** | XGBoost — 93% Accuracy, 0.981 AUC-ROC |
| **Stack** | Python, Flask, SQLite, Chart.js, Excel |

---

## 🚀 Features

- **Home Dashboard** — KPI cards with live stats from database
- **Analytics Dashboard** — 5 interactive Chart.js charts
- **Risk Predictor** — Enter patient data → AI predicts readmission risk
- **Patient Records** — Searchable & filterable table of all 500 patients
- **Reports Page** — Department KPIs + downloadable Excel report
- **Excel Report** — 7 professional sheets with embedded charts

---

## 📁 Project Structure

```
hospital_portal/
│
├── app.py                        ← Flask web application (Step 4)
├── requirements.txt              ← Python dependencies
├── README.md                     ← This file
│
├── database/
│   ├── create_dataset.py         ← Dataset + SQLite generator (Step 1)
│   ├── queries.sql               ← All SQL analytical queries (Step 1)
│   └── hospital.db               ← SQLite database (auto-created)
│
├── data/
│   └── patients.csv              ← Raw dataset backup (auto-created)
│
├── notebooks/
│   ├── eda_analysis.py           ← Exploratory Data Analysis (Step 2)
│   └── charts/                   ← 10 EDA charts (auto-created)
│
├── model/
│   ├── train_model.py            ← ML model training script (Step 3)
│   ├── readmission_model.pkl     ← Trained XGBoost model (auto-created)
│   ├── encoders.pkl              ← Label encoders (auto-created)
│   ├── features.pkl              ← Feature list (auto-created)
│   ├── model_info.pkl            ← Model metadata (auto-created)
│   └── charts/                   ← 4 ML evaluation charts (auto-created)
│
├── templates/
│   ├── base.html                 ← Base layout with sidebar
│   ├── index.html                ← Home / Overview page
│   ├── dashboard.html            ← Analytics dashboard
│   ├── predict.html              ← Risk prediction form
│   ├── records.html              ← Patient records table
│   └── reports.html              ← KPI reports page
│
├── static/
│   ├── css/                      ← Custom styles (if any)
│   └── js/                       ← Custom scripts (if any)
│
└── reports/
    ├── generate_report.py        ← Standalone Excel generator (Step 5)
    └── Hospital_Analytics_Report.xlsx ← Output report (auto-created)
```

---

## ⚙️ Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate dataset & database
```bash
python database/create_dataset.py
```

### 3. Run EDA (optional)
```bash
python notebooks/eda_analysis.py
```

### 4. Train ML model
```bash
python model/train_model.py
```

### 5. Generate standalone Excel report (optional)
```bash
python reports/generate_report.py
```

### 6. Start the web app
```bash
python app.py
```

### 7. Open in browser
```
http://127.0.0.1:5000
```

---

## 📊 ML Model Results

| Model | Accuracy | AUC-ROC | F1 Score |
|-------|----------|---------|----------|
| Logistic Regression | 92.0% | 0.969 | 0.712 |
| Random Forest | 92.0% | 0.971 | 0.724 |
| **XGBoost ✅** | **93.0%** | **0.981** | **0.759** |

**Top Predictive Features:**
1. Previous admissions
2. Comorbidities count
3. Emergency admission flag
4. Age
5. Length of stay

---

## 🔍 Key Findings

- **Neurology** has the highest readmission rate at **20.3%**
- **Emergency patients** are **2.7x** more likely to be readmitted
- Patients with **3+ comorbidities** have **56.4%** readmission rate
- **Oncology** is the costliest department at avg ₹14.7 Lakh/patient

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Web Framework | Flask |
| Database | SQLite |
| ML Library | XGBoost, Scikit-learn |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Chart.js |
| Excel Reports | OpenPyXL |
| Frontend | HTML, CSS, JavaScript |

---

*Built as a professional data analytics portfolio project.*
