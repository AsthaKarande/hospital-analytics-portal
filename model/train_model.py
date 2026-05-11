"""
=============================================================
  HOSPITAL ANALYTICS PORTAL — ML MODEL TRAINING
  Step 3: Train XGBoost model to predict patient readmission
  
  📁 FILE LOCATION: hospital_portal/model/train_model.py
=============================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import pickle
import os
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (classification_report, confusion_matrix,
                             roc_auc_score, roc_curve, accuracy_score,
                             precision_score, recall_score, f1_score)
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────
# DYNAMIC PATHS — Works on Windows & Linux
# ─────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH   = os.path.join(BASE_DIR, "database", "hospital.db")
MODEL_DIR = os.path.join(BASE_DIR, "model")
CHART_DIR = os.path.join(BASE_DIR, "model", "charts")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(CHART_DIR, exist_ok=True)

# ─────────────────────────────────────────
# PLOT STYLE
# ─────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#0f1923",
    "axes.facecolor":   "#0f1923",
    "axes.edgecolor":   "#2a3a4a",
    "axes.labelcolor":  "#c8d8e8",
    "axes.titlecolor":  "#ffffff",
    "axes.titlesize":   13,
    "axes.labelsize":   10,
    "axes.grid":        True,
    "grid.color":       "#1e2e3e",
    "xtick.color":      "#8899aa",
    "ytick.color":      "#8899aa",
    "text.color":       "#c8d8e8",
    "legend.facecolor": "#1a2a3a",
    "legend.edgecolor": "#2a3a4a",
    "figure.dpi":       150,
})
COLORS = {
    "primary": "#00b4d8", "accent": "#f72585",
    "success": "#06d6a0", "warning": "#ffd166", "danger": "#ef233c",
    "palette": ["#00b4d8", "#f72585", "#06d6a0", "#ffd166", "#7b2d8b", "#ff6b35"],
}

def save_chart(fig, name):
    path = os.path.join(CHART_DIR, f"{name}.png")
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✅ Chart saved → model/charts/{name}.png")

print("=" * 60)
print("  HOSPITAL ANALYTICS — ML MODEL TRAINING")
print("=" * 60)

# ══════════════════════════════════════════
# STEP 3.1 — LOAD DATA
# ══════════════════════════════════════════
print("\n📦 STEP 3.1: Loading Data...")
conn = sqlite3.connect(DB_PATH)
df   = pd.read_sql("SELECT * FROM patients", conn)
conn.close()
print(f"  Loaded {len(df)} patient records")

# ══════════════════════════════════════════
# STEP 3.2 — FEATURE ENGINEERING
# ══════════════════════════════════════════
print("\n⚙️  STEP 3.2: Feature Engineering...")

# Encode categorical columns to numbers
# (ML models only understand numbers, not text)
le_dept   = LabelEncoder()
le_diag   = LabelEncoder()
le_ins    = LabelEncoder()
le_gender = LabelEncoder()

df["dept_encoded"]   = le_dept.fit_transform(df["department"])
df["diag_encoded"]   = le_diag.fit_transform(df["diagnosis"])
df["ins_encoded"]    = le_ins.fit_transform(df["insurance_type"])
df["gender_encoded"] = le_gender.fit_transform(df["gender"])

# New derived features
df["age_group"]       = pd.cut(df["age"],
                                bins=[0, 17, 34, 49, 64, 100],
                                labels=[0, 1, 2, 3, 4]).astype(int)
df["cost_per_day"]    = df["treatment_cost"] / df["length_of_stay"]
df["high_comorbidity"]= (df["comorbidities"] >= 2).astype(int)
df["repeat_patient"]  = (df["prev_admissions"] > 0).astype(int)

# Final features for model
FEATURES = [
    "age",
    "gender_encoded",
    "dept_encoded",
    "diag_encoded",
    "ins_encoded",
    "length_of_stay",
    "prev_admissions",
    "comorbidities",
    "emergency_admit",
    "age_group",
    "cost_per_day",
    "high_comorbidity",
    "repeat_patient",
]
TARGET = "readmitted_30days"

X = df[FEATURES]
y = df[TARGET]

print(f"  Features selected    : {len(FEATURES)}")
print(f"  Not Readmitted (0)   : {(y==0).sum()} ({(y==0).mean()*100:.1f}%)")
print(f"  Readmitted     (1)   : {(y==1).sum()} ({(y==1).mean()*100:.1f}%)")

# ══════════════════════════════════════════
# STEP 3.3 — TRAIN / TEST SPLIT
# ══════════════════════════════════════════
print("\n✂️  STEP 3.3: Splitting Data (80% Train / 20% Test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"  Training samples : {len(X_train)}")
print(f"  Testing  samples : {len(X_test)}")

# ══════════════════════════════════════════
# STEP 3.4 — TRAIN 3 MODELS & COMPARE
# ══════════════════════════════════════════
print("\n🏋️  STEP 3.4: Training 3 Models...")

models = {
    "Logistic Regression": LogisticRegression(random_state=42, max_iter=1000),
    "Random Forest":       RandomForestClassifier(n_estimators=100, random_state=42),
    "XGBoost":             XGBClassifier(n_estimators=100, random_state=42,
                                          eval_metric="logloss", verbosity=0),
}

results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred  = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    results[name] = {
        "model":     model,
        "accuracy":  accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall":    recall_score(y_test, y_pred, zero_division=0),
        "f1":        f1_score(y_test, y_pred, zero_division=0),
        "auc_roc":   roc_auc_score(y_test, y_proba),
        "y_pred":    y_pred,
        "y_proba":   y_proba,
    }
    print(f"\n  ✅ {name}")
    print(f"     Accuracy : {results[name]['accuracy']*100:.1f}%")
    print(f"     AUC-ROC  : {results[name]['auc_roc']:.3f}")
    print(f"     F1 Score : {results[name]['f1']:.3f}")

# ══════════════════════════════════════════
# STEP 3.5 — PICK BEST MODEL
# ══════════════════════════════════════════
print("\n🏆 STEP 3.5: Selecting Best Model (by AUC-ROC)...")
best_name  = max(results, key=lambda k: results[k]["auc_roc"])
best       = results[best_name]
best_model = best["model"]
print(f"  🥇 Winner : {best_name}")
print(f"     Accuracy  : {best['accuracy']*100:.1f}%")
print(f"     Precision : {best['precision']*100:.1f}%")
print(f"     Recall    : {best['recall']*100:.1f}%")
print(f"     F1 Score  : {best['f1']:.3f}")
print(f"     AUC-ROC   : {best['auc_roc']:.3f}")
print(f"\n📋 Full Classification Report:")
print(classification_report(y_test, best["y_pred"],
                             target_names=["Not Readmitted", "Readmitted"]))

# ══════════════════════════════════════════
# STEP 3.6 — CROSS VALIDATION
# ══════════════════════════════════════════
print("\n🔄 STEP 3.6: 5-Fold Cross Validation...")
cv_scores = cross_val_score(best_model, X, y, cv=5, scoring="roc_auc")
print(f"  CV AUC Scores : {[round(s, 3) for s in cv_scores]}")
print(f"  Mean AUC      : {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")

# ══════════════════════════════════════════
# STEP 3.7 — GENERATE CHARTS
# ══════════════════════════════════════════
print("\n🎨 STEP 3.7: Generating ML Charts...")

# Chart 1: Model Comparison + ROC Curves
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
metrics = ["accuracy", "precision", "recall", "f1", "auc_roc"]
x = np.arange(len(metrics))
w = 0.25
for i, (name, res) in enumerate(results.items()):
    vals = [res[m] for m in metrics]
    axes[0].bar(x + i*w, vals, w, label=name,
                color=COLORS["palette"][i], alpha=0.85)
axes[0].set_xticks(x + w)
axes[0].set_xticklabels(["Accuracy","Precision","Recall","F1","AUC-ROC"], rotation=15)
axes[0].set_ylabel("Score")
axes[0].set_ylim(0, 1.15)
axes[0].set_title("Model Performance Comparison")
axes[0].legend(fontsize=8)

for name, res in results.items():
    fpr, tpr, _ = roc_curve(y_test, res["y_proba"])
    axes[1].plot(fpr, tpr, linewidth=2,
                 label=f"{name} (AUC={res['auc_roc']:.3f})")
axes[1].plot([0,1],[0,1], "k--", linewidth=1, alpha=0.5, label="Random Guess")
axes[1].set_xlabel("False Positive Rate")
axes[1].set_ylabel("True Positive Rate")
axes[1].set_title("ROC Curves — All Models")
axes[1].legend(fontsize=8)
fig.suptitle("ML Model Evaluation Dashboard", fontsize=14, fontweight="bold")
plt.tight_layout()
save_chart(fig, "11_model_comparison")

# Chart 2: Confusion Matrix
fig, ax = plt.subplots(figsize=(6, 5))
cm = confusion_matrix(y_test, best["y_pred"])
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
            xticklabels=["Not Readmitted","Readmitted"],
            yticklabels=["Not Readmitted","Readmitted"],
            linewidths=2, linecolor="#0f1923",
            annot_kws={"size": 14, "weight": "bold"})
ax.set_xlabel("Predicted Label")
ax.set_ylabel("Actual Label")
ax.set_title(f"Confusion Matrix — {best_name}", fontweight="bold")
save_chart(fig, "12_confusion_matrix")

# Chart 3: Feature Importance
if hasattr(best_model, "feature_importances_"):
    fig, ax = plt.subplots(figsize=(9, 6))
    importance = pd.Series(best_model.feature_importances_, index=FEATURES)
    importance = importance.sort_values(ascending=True)
    colors_imp = [COLORS["danger"]  if v > importance.quantile(0.75) else
                  COLORS["warning"] if v > importance.quantile(0.50) else
                  COLORS["primary"] for v in importance.values]
    bars = ax.barh(importance.index, importance.values,
                   color=colors_imp, edgecolor="#0f1923", height=0.6)
    for bar, val in zip(bars, importance.values):
        ax.text(val + 0.002, bar.get_y() + bar.get_height()/2,
                f"{val:.3f}", va="center", color="white",
                fontsize=9, fontweight="bold")
    ax.set_xlabel("Importance Score")
    ax.set_title(f"Feature Importance — {best_name}", fontweight="bold")
    from matplotlib.patches import Patch
    legend_el = [Patch(facecolor=COLORS["danger"],  label="High Importance"),
                 Patch(facecolor=COLORS["warning"], label="Medium Importance"),
                 Patch(facecolor=COLORS["primary"], label="Low Importance")]
    ax.legend(handles=legend_el)
    save_chart(fig, "13_feature_importance")

# Chart 4: Risk Score Distribution
fig, ax = plt.subplots(figsize=(9, 5))
proba_df = pd.DataFrame({"risk_score": best["y_proba"], "actual": y_test.values})
ax.hist(proba_df[proba_df["actual"]==0]["risk_score"], bins=30,
        alpha=0.7, color=COLORS["success"], label="Not Readmitted", edgecolor="#0f1923")
ax.hist(proba_df[proba_df["actual"]==1]["risk_score"], bins=30,
        alpha=0.7, color=COLORS["danger"],  label="Readmitted",     edgecolor="#0f1923")
ax.axvline(0.5, color=COLORS["warning"], linestyle="--",
           linewidth=2, label="Decision Threshold (0.5)")
ax.set_xlabel("Predicted Risk Score (Probability)")
ax.set_ylabel("Number of Patients")
ax.set_title("Risk Score Distribution by Actual Outcome", fontweight="bold")
ax.legend()
save_chart(fig, "14_risk_score_distribution")

# ══════════════════════════════════════════
# STEP 3.8 — SAVE MODEL & ARTIFACTS
# ══════════════════════════════════════════
print("\n💾 STEP 3.8: Saving Model & Artifacts...")

# Trained ML model
with open(os.path.join(MODEL_DIR, "readmission_model.pkl"), "wb") as f:
    pickle.dump(best_model, f)
print("  ✅ readmission_model.pkl → model/")

# Label encoders (required for prediction page)
encoders = {
    "department":     le_dept,
    "diagnosis":      le_diag,
    "insurance_type": le_ins,
    "gender":         le_gender,
}
with open(os.path.join(MODEL_DIR, "encoders.pkl"), "wb") as f:
    pickle.dump(encoders, f)
print("  ✅ encoders.pkl          → model/")

# Feature list (Flask app uses this)
with open(os.path.join(MODEL_DIR, "features.pkl"), "wb") as f:
    pickle.dump(FEATURES, f)
print("  ✅ features.pkl          → model/")

# Model metadata (shown on website)
model_meta = {
    "model_name":  best_name,
    "accuracy":    round(best["accuracy"], 4),
    "auc_roc":     round(best["auc_roc"], 4),
    "f1_score":    round(best["f1"], 4),
    "precision":   round(best["precision"], 4),
    "recall":      round(best["recall"], 4),
    "cv_mean_auc": round(cv_scores.mean(), 4),
    "features":    FEATURES,
    "departments": list(le_dept.classes_),
    "diagnoses":   list(le_diag.classes_),
    "insurances":  list(le_ins.classes_),
    "genders":     list(le_gender.classes_),
}
with open(os.path.join(MODEL_DIR, "model_info.pkl"), "wb") as f:
    pickle.dump(model_meta, f)
print("  ✅ model_info.pkl        → model/")

# ══════════════════════════════════════════
# STEP 3.9 — DEMO PREDICTION
# ══════════════════════════════════════════
print("\n🔮 STEP 3.9: Demo — Predicting for Sample Patient...")

sample = {
    "age":             72,
    "gender_encoded":  le_gender.transform(["Male"])[0],
    "dept_encoded":    le_dept.transform(["Cardiology"])[0],
    "diag_encoded":    le_diag.transform(["Heart Failure"])[0],
    "ins_encoded":     le_ins.transform(["Government (Ayushman)"])[0],
    "length_of_stay":  12,
    "prev_admissions": 3,
    "comorbidities":   2,
    "emergency_admit": 1,
    "age_group":       4,
    "cost_per_day":    55000,
    "high_comorbidity":1,
    "repeat_patient":  1,
}
sample_df  = pd.DataFrame([sample])
risk_score = best_model.predict_proba(sample_df)[0][1]
prediction = best_model.predict(sample_df)[0]
risk_label = "High" if risk_score >= 0.65 else "Medium" if risk_score >= 0.45 else "Low"

print(f"\n  Patient   : Ramesh Sharma (72yr, Male)")
print(f"  Dept      : Cardiology | Diagnosis: Heart Failure")
print(f"  Stay      : 12 days | Emergency: Yes | Prev Visits: 3")
print(f"  ─────────────────────────────────────")
print(f"  Risk Score : {risk_score:.1%}")
print(f"  Risk Level : {risk_label}")
print(f"  Prediction : {'WILL BE Readmitted ⚠️' if prediction==1 else 'NOT Readmitted ✅'}")
print(f"  ─────────────────────────────────────")

print("\n" + "=" * 60)
print("  ✅ STEP 3 COMPLETE!")
print(f"  Best Model : {best_name}")
print(f"  Accuracy   : {best['accuracy']*100:.1f}%")
print(f"  AUC-ROC    : {best['auc_roc']:.3f}")
print("=" * 60)
