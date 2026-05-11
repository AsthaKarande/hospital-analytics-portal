"""
=============================================================
  EXPLORATORY DATA ANALYSIS
  Step 2: Deep analysis of patient readmission data
  Tools: pandas, matplotlib, seaborn
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for saving files
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3
import warnings
import os

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────
# DYNAMIC PATHS — Works on Windows & Linux
# ─────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH    = os.path.join(BASE_DIR, "database", "hospital.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "notebooks", "charts")
os.makedirs(OUTPUT_DIR, exist_ok=True)
plt.rcParams.update({
    "figure.facecolor":  "#0f1923",
    "axes.facecolor":    "#0f1923",
    "axes.edgecolor":    "#2a3a4a",
    "axes.labelcolor":   "#c8d8e8",
    "axes.titlecolor":   "#ffffff",
    "axes.titlesize":    14,
    "axes.labelsize":    11,
    "axes.grid":         True,
    "grid.color":        "#1e2e3e",
    "grid.linewidth":    0.8,
    "xtick.color":       "#8899aa",
    "ytick.color":       "#8899aa",
    "text.color":        "#c8d8e8",
    "legend.facecolor":  "#1a2a3a",
    "legend.edgecolor":  "#2a3a4a",
    "figure.dpi":        150,
    "font.family":       "DejaVu Sans",
})

COLORS = {
    "primary":   "#00b4d8",
    "secondary": "#0077b6",
    "accent":    "#f72585",
    "success":   "#06d6a0",
    "warning":   "#ffd166",
    "danger":    "#ef233c",
    "low":       "#06d6a0",
    "medium":    "#ffd166",
    "high":      "#ef233c",
    "palette":   ["#00b4d8","#f72585","#06d6a0","#ffd166",
                  "#7b2d8b","#ff6b35","#4cc9f0","#ef233c"],
}

# ─────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df   = pd.read_sql("SELECT * FROM patients", conn)
conn.close()

df["admission_date"]  = pd.to_datetime(df["admission_date"])
df["discharge_date"]  = pd.to_datetime(df["discharge_date"])
df["admission_month"] = df["admission_date"].dt.to_period("M").astype(str)

print("=" * 60)
print("  HOSPITAL ANALYTICS — EDA REPORT")
print("=" * 60)

# ══════════════════════════════════════════
# SECTION 1 — BASIC DATA OVERVIEW
# ══════════════════════════════════════════
print("\n📋 SECTION 1: DATA OVERVIEW")
print("-" * 40)
print(f"  Shape              : {df.shape[0]} rows × {df.shape[1]} columns")
print(f"  Missing Values     : {df.isnull().sum().sum()}")
print(f"  Duplicate Records  : {df.duplicated().sum()}")
print(f"  Date Range         : {df['admission_date'].min().date()} → {df['admission_date'].max().date()}")
print(f"\n  Columns:\n  {list(df.columns)}")

print("\n📊 DESCRIPTIVE STATISTICS (Numeric Columns):")
stats = df[["age","length_of_stay","prev_admissions",
            "comorbidities","treatment_cost","readmission_risk"]].describe().round(2)
print(stats.to_string())

# ══════════════════════════════════════════
# SECTION 2 — KPI SUMMARY
# ══════════════════════════════════════════
print("\n\n📈 SECTION 2: KEY PERFORMANCE INDICATORS")
print("-" * 40)
total      = len(df)
readmitted = df["readmitted_30days"].sum()
rate       = readmitted / total * 100
avg_los    = df["length_of_stay"].mean()
avg_cost   = df["treatment_cost"].mean()
total_rev  = df["treatment_cost"].sum()
emergency  = df["emergency_admit"].mean() * 100

print(f"  Total Patients        : {total}")
print(f"  Total Readmitted      : {readmitted}")
print(f"  Readmission Rate      : {rate:.1f}%")
print(f"  Avg Length of Stay    : {avg_los:.1f} days")
print(f"  Avg Treatment Cost    : ₹{avg_cost:,.0f}")
print(f"  Total Revenue         : ₹{total_rev:,.0f}")
print(f"  Emergency Admissions  : {emergency:.1f}%")

# ══════════════════════════════════════════
# SECTION 3 — CHARTS
# ══════════════════════════════════════════

def save_chart(fig, name):
    path = f"{OUTPUT_DIR}/{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✅ Saved → charts/{name}.png")
    return path

print("\n\n🎨 SECTION 3: GENERATING CHARTS")
print("-" * 40)

# ─── CHART 1: Risk Level Distribution (Donut) ─────────────
fig, ax = plt.subplots(figsize=(7, 6))
risk_counts = df["risk_level"].value_counts().reindex(["High","Medium","Low"])
wedge_colors = [COLORS["high"], COLORS["medium"], COLORS["low"]]
wedges, texts, autotexts = ax.pie(
    risk_counts,
    labels=risk_counts.index,
    colors=wedge_colors,
    autopct="%1.1f%%",
    startangle=90,
    pctdistance=0.78,
    wedgeprops=dict(width=0.55, edgecolor="#0f1923", linewidth=3)
)
for t in texts:    t.set_color("#c8d8e8"); t.set_fontsize(12)
for a in autotexts: a.set_color("white");  a.set_fontweight("bold"); a.set_fontsize(11)
ax.set_title("Patient Risk Level Distribution", fontsize=15, fontweight="bold", pad=15)
centre = plt.Circle((0,0), 0.35, color="#0f1923")
ax.add_artist(centre)
ax.text(0, 0, f"{total}\nPatients", ha="center", va="center",
        fontsize=13, color="white", fontweight="bold")
save_chart(fig, "01_risk_distribution")

# ─── CHART 2: Readmission Rate by Department (Bar) ────────
fig, ax = plt.subplots(figsize=(10, 6))
dept_data = (df.groupby("department")["readmitted_30days"]
               .mean().mul(100).sort_values(ascending=True))
bars = ax.barh(dept_data.index, dept_data.values,
               color=COLORS["palette"][:len(dept_data)],
               edgecolor="#0f1923", height=0.6)
for bar, val in zip(bars, dept_data.values):
    ax.text(val + 0.3, bar.get_y() + bar.get_height()/2,
            f"{val:.1f}%", va="center", color="white", fontweight="bold")
ax.set_xlabel("Readmission Rate (%)")
ax.set_title("30-Day Readmission Rate by Department", fontsize=15, fontweight="bold")
ax.set_xlim(0, dept_data.max() + 5)
ax.axvline(dept_data.mean(), color=COLORS["warning"], linestyle="--",
           linewidth=1.5, label=f"Avg: {dept_data.mean():.1f}%")
ax.legend()
save_chart(fig, "02_dept_readmission")

# ─── CHART 3: Age Distribution by Risk Level ──────────────
fig, ax = plt.subplots(figsize=(10, 6))
for risk, color in [("High", COLORS["high"]),
                    ("Medium", COLORS["medium"]),
                    ("Low", COLORS["low"])]:
    subset = df[df["risk_level"] == risk]["age"]
    ax.hist(subset, bins=20, alpha=0.7, label=f"{risk} Risk",
            color=color, edgecolor="#0f1923")
ax.set_xlabel("Patient Age")
ax.set_ylabel("Number of Patients")
ax.set_title("Age Distribution by Risk Level", fontsize=15, fontweight="bold")
ax.legend()
save_chart(fig, "03_age_risk_distribution")

# ─── CHART 4: Monthly Admission Trend ─────────────────────
fig, ax = plt.subplots(figsize=(12, 5))
monthly = df.groupby("admission_month").agg(
    total=("patient_id","count"),
    readmitted=("readmitted_30days","sum")
).reset_index()
x = range(len(monthly))
ax.fill_between(x, monthly["total"], alpha=0.2, color=COLORS["primary"])
ax.plot(x, monthly["total"], color=COLORS["primary"], linewidth=2.5,
        marker="o", markersize=5, label="Total Admissions")
ax.fill_between(x, monthly["readmitted"], alpha=0.3, color=COLORS["accent"])
ax.plot(x, monthly["readmitted"], color=COLORS["accent"], linewidth=2,
        marker="s", markersize=5, label="Readmissions")
ax.set_xticks(x)
ax.set_xticklabels(monthly["admission_month"], rotation=45, ha="right", fontsize=8)
ax.set_ylabel("Number of Patients")
ax.set_title("Monthly Admission & Readmission Trend", fontsize=15, fontweight="bold")
ax.legend()
save_chart(fig, "04_monthly_trend")

# ─── CHART 5: Treatment Cost by Department (Box) ──────────
fig, ax = plt.subplots(figsize=(12, 6))
dept_order = (df.groupby("department")["treatment_cost"]
                .median().sort_values(ascending=False).index.tolist())
data_by_dept = [df[df["department"] == d]["treatment_cost"].values / 1000
                for d in dept_order]
bp = ax.boxplot(data_by_dept, patch_artist=True, notch=False,
                medianprops=dict(color="white", linewidth=2))
for patch, color in zip(bp["boxes"], COLORS["palette"]):
    patch.set_facecolor(color); patch.set_alpha(0.7)
for element in ["whiskers","caps","fliers"]:
    for item in bp[element]:
        item.set_color("#8899aa")
ax.set_xticklabels(dept_order, rotation=20, ha="right")
ax.set_ylabel("Treatment Cost (₹ Thousands)")
ax.set_title("Treatment Cost Distribution by Department", fontsize=15, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}K"))
save_chart(fig, "05_cost_by_dept")

# ─── CHART 6: Insurance Type vs Readmission ───────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
ins_counts = df["insurance_type"].value_counts()
axes[0].pie(ins_counts, labels=ins_counts.index, colors=COLORS["palette"],
            autopct="%1.1f%%", startangle=90,
            wedgeprops=dict(edgecolor="#0f1923", linewidth=2))
axes[0].set_title("Insurance Type Distribution", fontweight="bold")

ins_read = df.groupby("insurance_type")["readmitted_30days"].mean().mul(100).sort_values()
bars = axes[1].barh(ins_read.index, ins_read.values,
                    color=COLORS["palette"][:len(ins_read)], height=0.5)
for bar, val in zip(bars, ins_read.values):
    axes[1].text(val + 0.2, bar.get_y() + bar.get_height()/2,
                 f"{val:.1f}%", va="center", color="white", fontweight="bold")
axes[1].set_xlabel("Readmission Rate (%)")
axes[1].set_title("Readmission Rate by Insurance Type", fontweight="bold")
fig.suptitle("Insurance Analysis", fontsize=15, fontweight="bold")
plt.tight_layout()
save_chart(fig, "06_insurance_analysis")

# ─── CHART 7: Correlation Heatmap ─────────────────────────
fig, ax = plt.subplots(figsize=(9, 7))
corr_cols = ["age","length_of_stay","prev_admissions",
             "comorbidities","emergency_admit","treatment_cost",
             "readmission_risk","readmitted_30days"]
corr = df[corr_cols].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm",
            center=0, ax=ax, linewidths=0.5, linecolor="#0f1923",
            annot_kws={"size": 9}, cbar_kws={"shrink": 0.8})
ax.set_title("Feature Correlation Heatmap", fontsize=15, fontweight="bold", pad=15)
plt.xticks(rotation=35, ha="right")
plt.yticks(rotation=0)
save_chart(fig, "07_correlation_heatmap")

# ─── CHART 8: Emergency vs Planned ───────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
em_data = df.groupby("emergency_admit").agg(
    count=("patient_id","count"),
    readmit_rate=("readmitted_30days","mean"),
    avg_cost=("treatment_cost","mean"),
    avg_los=("length_of_stay","mean")
).reset_index()
em_data["type"] = em_data["emergency_admit"].map({0:"Planned",1:"Emergency"})
x = np.arange(len(em_data))
w = 0.25
b1 = ax.bar(x - w, em_data["readmit_rate"]*100, w, label="Readmission Rate %",
            color=COLORS["accent"], alpha=0.85)
b2 = ax.bar(x,     em_data["avg_los"],           w, label="Avg Length of Stay",
            color=COLORS["primary"], alpha=0.85)
b3 = ax.bar(x + w, em_data["avg_cost"]/10000,    w, label="Avg Cost (₹×10K)",
            color=COLORS["success"], alpha=0.85)
for bars in [b1, b2, b3]:
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                f"{bar.get_height():.1f}", ha="center", va="bottom",
                color="white", fontsize=9, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(em_data["type"])
ax.set_title("Emergency vs Planned Admissions Comparison", fontsize=15, fontweight="bold")
ax.legend()
save_chart(fig, "08_emergency_vs_planned")

# ─── CHART 9: Top 10 Diagnoses by Readmission ────────────
fig, ax = plt.subplots(figsize=(10, 6))
diag_data = (df.groupby("diagnosis")["readmitted_30days"]
               .mean().mul(100).sort_values(ascending=False).head(10))
colors_grad = [COLORS["high"] if v > 20 else
               COLORS["warning"] if v > 15 else
               COLORS["success"] for v in diag_data.values]
bars = ax.bar(range(len(diag_data)), diag_data.values,
              color=colors_grad, edgecolor="#0f1923", width=0.65)
for bar, val in zip(bars, diag_data.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{val:.1f}%", ha="center", va="bottom",
            color="white", fontsize=9, fontweight="bold")
ax.set_xticks(range(len(diag_data)))
ax.set_xticklabels(diag_data.index, rotation=30, ha="right", fontsize=9)
ax.set_ylabel("Readmission Rate (%)")
ax.set_title("Top 10 Diagnoses by Readmission Rate", fontsize=15, fontweight="bold")
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=COLORS["high"],    label=">20% (Critical)"),
                   Patch(facecolor=COLORS["warning"],  label="15-20% (Warning)"),
                   Patch(facecolor=COLORS["success"],  label="<15% (Normal)")]
ax.legend(handles=legend_elements)
save_chart(fig, "09_top_diagnoses")

# ─── CHART 10: Comorbidities vs Risk ──────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
comor_risk = df.groupby(["comorbidities","risk_level"]).size().unstack(fill_value=0)
comor_risk = comor_risk.reindex(columns=["Low","Medium","High"], fill_value=0)
x = np.arange(len(comor_risk))
w = 0.28
ax.bar(x - w, comor_risk["Low"],    w, label="Low Risk",    color=COLORS["low"],    alpha=0.85)
ax.bar(x,     comor_risk["Medium"], w, label="Medium Risk", color=COLORS["medium"], alpha=0.85)
ax.bar(x + w, comor_risk["High"],   w, label="High Risk",   color=COLORS["high"],   alpha=0.85)
ax.set_xticks(x)
ax.set_xticklabels([f"{i} Conditions" for i in comor_risk.index])
ax.set_ylabel("Number of Patients")
ax.set_title("Comorbidity Count vs Risk Level", fontsize=15, fontweight="bold")
ax.legend()
save_chart(fig, "10_comorbidities_risk")

# ══════════════════════════════════════════
# SECTION 4 — KEY FINDINGS SUMMARY
# ══════════════════════════════════════════
print("\n\n🔍 SECTION 4: KEY ANALYTICAL FINDINGS")
print("=" * 60)

highest_dept = df.groupby("department")["readmitted_30days"].mean().idxmax()
highest_rate = df.groupby("department")["readmitted_30days"].mean().max() * 100

costliest_dept = df.groupby("department")["treatment_cost"].mean().idxmax()
costliest_avg  = df.groupby("department")["treatment_cost"].mean().max()

em_rate   = df[df["emergency_admit"]==1]["readmitted_30days"].mean() * 100
plan_rate = df[df["emergency_admit"]==0]["readmitted_30days"].mean() * 100

high_comor_rate = df[df["comorbidities"] >= 3]["readmitted_30days"].mean() * 100
low_comor_rate  = df[df["comorbidities"] == 0]["readmitted_30days"].mean() * 100

senior_rate = df[df["age"] >= 65]["readmitted_30days"].mean() * 100
young_rate  = df[df["age"] < 35]["readmitted_30days"].mean() * 100

print(f"\n  1. HIGHEST RISK DEPARTMENT")
print(f"     → {highest_dept} has the highest readmission rate: {highest_rate:.1f}%")

print(f"\n  2. COSTLIEST DEPARTMENT")
print(f"     → {costliest_dept} has avg treatment cost: ₹{costliest_avg:,.0f}")

print(f"\n  3. EMERGENCY vs PLANNED ADMISSIONS")
print(f"     → Emergency: {em_rate:.1f}% readmission | Planned: {plan_rate:.1f}% readmission")
print(f"     → Emergency patients are {(em_rate/plan_rate):.1f}x more likely to be readmitted")

print(f"\n  4. COMORBIDITIES IMPACT")
print(f"     → Patients with 3+ conditions: {high_comor_rate:.1f}% readmission")
print(f"     → Patients with 0 conditions:  {low_comor_rate:.1f}% readmission")

print(f"\n  5. AGE IMPACT")
print(f"     → Senior patients (65+): {senior_rate:.1f}% readmission rate")
print(f"     → Young patients (<35):  {young_rate:.1f}% readmission rate")

print(f"\n  6. RISK DISTRIBUTION")
risk_dist = df["risk_level"].value_counts(normalize=True).mul(100).round(1)
for risk, pct in risk_dist.items():
    print(f"     → {risk:7s} Risk: {pct}% of patients")

print("\n" + "=" * 60)
print("  ✅ EDA COMPLETE — 10 charts generated in /notebooks/charts/")
print("=" * 60)