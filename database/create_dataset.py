"""
=============================================================
  DATASET GENERATOR
  Step 1: Creates realistic Indian patient dataset
  and stores it in SQLite database
=============================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import random
from datetime import datetime, timedelta

# ─────────────────────────────────────────
# SEED — ensures same data every time
# ─────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ─────────────────────────────────────────
# INDIAN NAMES POOL
# ─────────────────────────────────────────
first_names_male = [
    "Aarav", "Arjun", "Rohit", "Vikram", "Suresh", "Ramesh", "Mahesh",
    "Rajesh", "Amit", "Sanjay", "Deepak", "Nikhil", "Kunal", "Vivek",
    "Pranav", "Karan", "Rahul", "Mohit", "Gaurav", "Aditya", "Yash",
    "Harsh", "Ankit", "Sumit", "Ravi", "Dinesh", "Manish", "Sachin",
    "Vishal", "Ajay", "Vijay", "Shyam", "Gopal", "Pankaj", "Naveen",
    "Tushar", "Ashish", "Sandeep", "Pratik", "Omkar", "Akash", "Shreyash",
    "Devendra", "Manoj", "Hemant", "Kishor", "Pravin", "Sunil", "Anil", "Rajiv"
]

first_names_female = [
    "Priya", "Pooja", "Sneha", "Anjali", "Kavya", "Riya", "Neha",
    "Divya", "Sunita", "Rekha", "Meena", "Sushma", "Anita", "Geeta",
    "Sarita", "Kavita", "Shweta", "Pallavi", "Madhuri", "Radha",
    "Nisha", "Seema", "Usha", "Lata", "Archana", "Swati", "Minal",
    "Vrushali", "Ashwini", "Yogita", "Pradnya", "Vaishali", "Rupali",
    "Smita", "Namrata", "Shruti", "Deepa", "Manisha", "Aarti", "Shital",
    "Komal", "Sonali", "Aparna", "Chhaya", "Savita", "Bhavna", "Jyoti",
    "Reena", "Sapna", "Sangita"
]

last_names = [
    "Patil", "Sharma", "Verma", "Gupta", "Singh", "Joshi", "Desai",
    "Mehta", "Shah", "Patel", "Kulkarni", "Shinde", "Jadhav", "More",
    "Pawar", "Yadav", "Mishra", "Tiwari", "Pandey", "Dubey", "Chavan",
    "Gaikwad", "Kale", "Sawant", "Mane", "Bhor", "Thorat", "Salunkhe",
    "Deshpande", "Naik", "Nair", "Iyer", "Reddy", "Rao", "Pillai",
    "Kumar", "Malhotra", "Kapoor", "Bose", "Chatterjee", "Mukherjee",
    "Banerjee", "Das", "Ghosh", "Sen", "Saxena", "Agarwal", "Bajaj",
    "Khanna", "Srivastava"
]

# ─────────────────────────────────────────
# HOSPITAL REFERENCE DATA
# ─────────────────────────────────────────
departments = ["Cardiology", "Orthopedics", "Neurology",
               "General Medicine", "Oncology", "Pediatrics", "Pulmonology"]

diagnoses = {
    "Cardiology":       ["Heart Failure", "Myocardial Infarction", "Arrhythmia", "Hypertension"],
    "Orthopedics":      ["Hip Fracture", "Knee Replacement", "Spinal Stenosis", "Osteoporosis"],
    "Neurology":        ["Stroke", "Epilepsy", "Parkinson's Disease", "Migraine"],
    "General Medicine": ["Diabetes Type 2", "Pneumonia", "UTI", "Anemia"],
    "Oncology":         ["Lung Cancer", "Breast Cancer", "Colorectal Cancer", "Leukemia"],
    "Pediatrics":       ["Asthma", "Typhoid", "Dengue Fever", "Malnutrition"],
    "Pulmonology":      ["COPD", "Tuberculosis", "Bronchitis", "Sleep Apnea"]
}

insurance_types = ["Government (Ayushman)", "Private", "Corporate", "Self-Pay"]

cities = ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad",
          "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata"]

blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

# ─────────────────────────────────────────
# GENERATE 500 PATIENT RECORDS
# ─────────────────────────────────────────
NUM_PATIENTS = 500
records = []

for i in range(NUM_PATIENTS):
    # Gender & Name
    gender = random.choice(["Male", "Female"])
    if gender == "Male":
        first_name = random.choice(first_names_male)
    else:
        first_name = random.choice(first_names_female)
    last_name = random.choice(last_names)
    full_name = f"{first_name} {last_name}"

    # Age — weighted toward elderly (more hospital visits)
    age = int(np.random.choice(
        range(5, 90),
        p=np.array([0.5 if 50 <= x <= 80 else
                    0.3 if 30 <= x < 50 else
                    0.2 for x in range(5, 90)]) / sum(
            [0.5 if 50 <= x <= 80 else
             0.3 if 30 <= x < 50 else
             0.2 for x in range(5, 90)])
    ))

    # Department & Diagnosis
    dept = random.choice(departments)
    diagnosis = random.choice(diagnoses[dept])

    # Admission Date (last 2 years)
    admission_date = datetime(2023, 1, 1) + timedelta(
        days=random.randint(0, 730)
    )

    # Length of Stay (days) — depends on dept & diagnosis
    if dept in ["Oncology", "Neurology"]:
        los = random.randint(5, 30)
    elif dept in ["Cardiology", "Pulmonology"]:
        los = random.randint(3, 15)
    else:
        los = random.randint(1, 10)

    discharge_date = admission_date + timedelta(days=los)

    # Insurance
    insurance = random.choice(insurance_types)

    # Blood Group
    blood_group = random.choice(blood_groups)

    # City
    city = random.choice(cities)

    # Previous Admissions (last 12 months)
    prev_admissions = random.choices([0, 1, 2, 3, 4], weights=[40, 30, 15, 10, 5])[0]

    # Comorbidities count (other diseases)
    comorbidities = random.choices([0, 1, 2, 3], weights=[30, 35, 25, 10])[0]

    # Emergency Admission
    emergency = random.choice([0, 1])  # 1 = Emergency, 0 = Planned

    # Treatment Cost (INR)
    base_cost = {"Oncology": 80000, "Cardiology": 60000, "Neurology": 55000,
                 "Orthopedics": 50000, "Pulmonology": 40000,
                 "General Medicine": 25000, "Pediatrics": 20000}
    cost = int(base_cost[dept] * los * random.uniform(0.8, 1.4))

    # ─────────────────────────────────────
    # READMISSION LOGIC (realistic rules)
    # Higher chance if: elderly, high comorbidities,
    # prev admissions, emergency, longer stay
    # ─────────────────────────────────────
    readmission_score = (
        (age / 90) * 0.25 +
        (prev_admissions / 4) * 0.30 +
        (comorbidities / 3) * 0.25 +
        emergency * 0.10 +
        (los / 30) * 0.10
    )
    readmission_prob = min(readmission_score + random.uniform(-0.05, 0.05), 1.0)
    readmitted = 1 if readmission_prob > 0.55 else 0

    # Risk Label
    if readmission_prob >= 0.65:
        risk_level = "High"
    elif readmission_prob >= 0.45:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    records.append({
        "patient_id":        f"PAT{1000 + i}",
        "full_name":         full_name,
        "age":               age,
        "gender":            gender,
        "blood_group":       blood_group,
        "city":              city,
        "department":        dept,
        "diagnosis":         diagnosis,
        "admission_date":    admission_date.strftime("%Y-%m-%d"),
        "discharge_date":    discharge_date.strftime("%Y-%m-%d"),
        "length_of_stay":    los,
        "insurance_type":    insurance,
        "prev_admissions":   prev_admissions,
        "comorbidities":     comorbidities,
        "emergency_admit":   emergency,
        "treatment_cost":    cost,
        "readmission_risk":  round(readmission_prob, 4),
        "risk_level":        risk_level,
        "readmitted_30days": readmitted
    })

# ─────────────────────────────────────────
# CREATE DATAFRAME
# ─────────────────────────────────────────
df = pd.DataFrame(records)

# ─────────────────────────────────────────
# DYNAMIC PATHS — Works on Windows & Linux
# ─────────────────────────────────────────
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR   = os.path.join(BASE_DIR, "database")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(DB_DIR,   exist_ok=True)

# ─────────────────────────────────────────
# SAVE TO CSV (for EDA notebook later)
# ─────────────────────────────────────────
csv_path = os.path.join(DATA_DIR, "patients.csv")
df.to_csv(csv_path, index=False)
print(f"✅ CSV saved → {csv_path} ({len(df)} records)")

# ─────────────────────────────────────────
# SAVE TO SQLITE DATABASE
# ─────────────────────────────────────────
db_path = os.path.join(DB_DIR, "hospital.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Drop if exists (fresh start)
cursor.execute("DROP TABLE IF EXISTS patients")

# Create table with proper schema
cursor.execute("""
CREATE TABLE patients (
    patient_id          TEXT PRIMARY KEY,
    full_name           TEXT NOT NULL,
    age                 INTEGER,
    gender              TEXT,
    blood_group         TEXT,
    city                TEXT,
    department          TEXT,
    diagnosis           TEXT,
    admission_date      TEXT,
    discharge_date      TEXT,
    length_of_stay      INTEGER,
    insurance_type      TEXT,
    prev_admissions     INTEGER,
    comorbidities       INTEGER,
    emergency_admit     INTEGER,
    treatment_cost      INTEGER,
    readmission_risk    REAL,
    risk_level          TEXT,
    readmitted_30days   INTEGER
)
""")

# Insert all records
df.to_sql("patients", conn, if_exists="replace", index=False)
conn.commit()

# ─────────────────────────────────────────
# VERIFY DATA
# ─────────────────────────────────────────
print("\n📊 DATABASE SUMMARY")
print("=" * 50)
print(f"Total Patients       : {cursor.execute('SELECT COUNT(*) FROM patients').fetchone()[0]}")
print(f"Departments          : {df['department'].nunique()}")
print(f"Cities Covered       : {df['city'].nunique()}")
print(f"Readmitted Patients  : {df['readmitted_30days'].sum()}")
print(f"Readmission Rate     : {df['readmitted_30days'].mean()*100:.1f}%")
print(f"Avg Treatment Cost   : ₹{df['treatment_cost'].mean():,.0f}")
print(f"Avg Length of Stay   : {df['length_of_stay'].mean():.1f} days")
print("\n📋 SAMPLE RECORDS (First 5 patients):")
print(df[["patient_id","full_name","age","gender","department",
          "diagnosis","risk_level","readmitted_30days"]].head())

print("\n📈 RISK LEVEL DISTRIBUTION:")
print(df['risk_level'].value_counts())

print("\n🏥 READMISSION BY DEPARTMENT:")
dept_stats = df.groupby('department')['readmitted_30days'].agg(['sum','count','mean'])
dept_stats.columns = ['Readmitted', 'Total', 'Rate']
dept_stats['Rate'] = (dept_stats['Rate'] * 100).round(1).astype(str) + '%'
print(dept_stats)

conn.close()
print(f"\n✅ SQLite database created → {db_path}")
print("✅ Step 1 Complete! Dataset is ready.")