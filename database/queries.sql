-- =============================================================
--   HOSPITAL ANALYTICS PORTAL — SQL QUERIES
--   All analytical queries used by the application
-- =============================================================

-- ─────────────────────────────────────────────
-- 1. OVERVIEW KPIs (Home Page)
-- ─────────────────────────────────────────────

-- Total patients
SELECT COUNT(*) AS total_patients FROM patients;

-- Overall readmission rate
SELECT
    COUNT(*) AS total_patients,
    SUM(readmitted_30days) AS total_readmitted,
    ROUND(AVG(readmitted_30days) * 100, 2) AS readmission_rate_pct
FROM patients;

-- Average length of stay
SELECT ROUND(AVG(length_of_stay), 1) AS avg_los_days FROM patients;

-- Average treatment cost
SELECT ROUND(AVG(treatment_cost), 0) AS avg_cost_inr FROM patients;

-- Total revenue generated
SELECT SUM(treatment_cost) AS total_revenue FROM patients;

-- ─────────────────────────────────────────────
-- 2. DEPARTMENT-WISE ANALYSIS (Dashboard)
-- ─────────────────────────────────────────────

-- Readmission rate by department
SELECT
    department,
    COUNT(*) AS total_patients,
    SUM(readmitted_30days) AS readmitted,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate,
    ROUND(AVG(length_of_stay), 1) AS avg_los,
    ROUND(AVG(treatment_cost), 0) AS avg_cost
FROM patients
GROUP BY department
ORDER BY readmission_rate DESC;

-- ─────────────────────────────────────────────
-- 3. AGE GROUP ANALYSIS (Dashboard)
-- ─────────────────────────────────────────────

SELECT
    CASE
        WHEN age < 18  THEN 'Child (0-17)'
        WHEN age < 35  THEN 'Young Adult (18-34)'
        WHEN age < 50  THEN 'Adult (35-49)'
        WHEN age < 65  THEN 'Middle Aged (50-64)'
        ELSE                'Senior (65+)'
    END AS age_group,
    COUNT(*) AS total_patients,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate
FROM patients
GROUP BY age_group
ORDER BY readmission_rate DESC;

-- ─────────────────────────────────────────────
-- 4. INSURANCE TYPE ANALYSIS
-- ─────────────────────────────────────────────

SELECT
    insurance_type,
    COUNT(*) AS total_patients,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate,
    ROUND(AVG(treatment_cost), 0) AS avg_cost
FROM patients
GROUP BY insurance_type
ORDER BY total_patients DESC;

-- ─────────────────────────────────────────────
-- 5. MONTHLY ADMISSION TRENDS
-- ─────────────────────────────────────────────

SELECT
    SUBSTR(admission_date, 1, 7) AS month,
    COUNT(*) AS total_admissions,
    SUM(readmitted_30days) AS readmissions
FROM patients
GROUP BY month
ORDER BY month;

-- ─────────────────────────────────────────────
-- 6. HIGH RISK PATIENTS LIST
-- ─────────────────────────────────────────────

SELECT
    patient_id,
    full_name,
    age,
    department,
    diagnosis,
    readmission_risk,
    risk_level,
    prev_admissions,
    comorbidities
FROM patients
WHERE risk_level = 'High'
ORDER BY readmission_risk DESC;

-- ─────────────────────────────────────────────
-- 7. TOP DIAGNOSES BY READMISSION
-- ─────────────────────────────────────────────

SELECT
    diagnosis,
    COUNT(*) AS total_cases,
    SUM(readmitted_30days) AS readmitted,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate
FROM patients
GROUP BY diagnosis
ORDER BY readmission_rate DESC
LIMIT 10;

-- ─────────────────────────────────────────────
-- 8. CITY-WISE PATIENT DISTRIBUTION
-- ─────────────────────────────────────────────

SELECT
    city,
    COUNT(*) AS total_patients,
    ROUND(AVG(treatment_cost), 0) AS avg_cost,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate
FROM patients
GROUP BY city
ORDER BY total_patients DESC;

-- ─────────────────────────────────────────────
-- 9. EMERGENCY vs PLANNED ADMISSIONS
-- ─────────────────────────────────────────────

SELECT
    CASE WHEN emergency_admit = 1 THEN 'Emergency' ELSE 'Planned' END AS admission_type,
    COUNT(*) AS total,
    ROUND(AVG(readmitted_30days) * 100, 1) AS readmission_rate,
    ROUND(AVG(length_of_stay), 1) AS avg_los,
    ROUND(AVG(treatment_cost), 0) AS avg_cost
FROM patients
GROUP BY emergency_admit;

-- ─────────────────────────────────────────────
-- 10. PATIENT SEARCH QUERY (Records Page)
-- ─────────────────────────────────────────────

-- Search by name / department / risk level
SELECT
    patient_id,
    full_name,
    age,
    gender,
    department,
    diagnosis,
    admission_date,
    length_of_stay,
    treatment_cost,
    risk_level,
    readmitted_30days
FROM patients
WHERE
    (full_name LIKE '%search_term%' OR department = 'dept_filter')
    AND risk_level = 'risk_filter'
ORDER BY admission_date DESC
LIMIT 50;
