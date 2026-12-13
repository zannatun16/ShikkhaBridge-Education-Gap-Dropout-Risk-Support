
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay, accuracy_score, balanced_accuracy_score,
    classification_report, f1_score, precision_score, recall_score,
    roc_auc_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


#1. Settings
BASE = Path(__file__).resolve().parent
OUT = BASE / "results"
OUT.mkdir(exist_ok=True)

TARGET = "dropout_risk_label"
CLASSES = ["Low", "Medium", "High"]

NUMERIC = ["age", "class_level", "study_hours_per_day",
           "attendance_percentage", "previous_year_gpa"]
CATEGORICAL = ["gender", "area_type", "school_type", "medium",
               "family_income_level", "parent_education", "internet_access",
               "coaching", "extracurricular_activity"]
FEATURES = NUMERIC + CATEGORICAL

# Allowed (minimum, maximum) for each number column
RANGES = {"age": (5, 25), "class_level": (6, 12),
          "study_hours_per_day": (0, 24),
          "attendance_percentage": (0, 100), "previous_year_gpa": (0, 5)}


def save_graph(name):
    """Save the current graph, then show it."""
    plt.tight_layout()
    plt.savefig(OUT / f"{name}.png", dpi=300)
    plt.show()
    plt.close()


#2. Load data
df = pd.read_csv(BASE / "bangladesh_student_performance.csv")
print("Shape:", df.shape)
print(df.head())

missing = [c for c in ["student_id", TARGET, "data_split"] + FEATURES
           if c not in df.columns]
if missing:
    raise ValueError(f"Missing columns: {missing}")


#3. Clean data
# Remove extra spaces from all text
for col in df.columns:
    df[col] = df[col].map(lambda v: v.strip() if isinstance(v, str) else v)

# Same capital/small letter style for categories and labels
for col in CATEGORICAL + [TARGET]:
    df[col] = df[col].map(lambda v: v.title() if isinstance(v, str) else v)
df["data_split"] = df["data_split"].map(
    lambda v: v.lower() if isinstance(v, str) else v)

for col in NUMERIC:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.drop_duplicates()
if df["student_id"].duplicated().any():
    raise ValueError("Duplicate student IDs found. Check the dataset.")

# Find wrong rows (empty numbers are allowed, they are filled later)
bad = ~df[TARGET].isin(CLASSES)
bad |= ~df["data_split"].isin(["train", "validation", "test"])
for col, (low, high) in RANGES.items():
    bad |= df[col].notna() & ~df[col].between(low, high)

df[bad].to_csv(OUT / "invalid_rows.csv", index=False)
df = df[~bad].copy()
print("Invalid rows removed:", bad.sum())

df["extracurricular_activity"] = df["extracurricular_activity"].fillna("Unknown")


#4. Support indicators (for analysis only, not for the model) 
def risk_level(column, high_below, medium_below):
    levels = pd.cut(df[column], [-np.inf, high_below, medium_below, np.inf],
                    labels=["High", "Medium", "Low"], right=False)
    return levels.astype(object).fillna("Unknown")


df["attendance_risk_indicator"] = risk_level("attendance_percentage", 50, 80)
df["gpa_risk_indicator"] = risk_level("previous_year_gpa", 2.0, 3.5)
df["study_hours_risk_indicator"] = risk_level("study_hours_per_day", 1, 2)
df["low_income_flag"] = df["family_income_level"].isin(
    ["Low", "Lower-Middle"]).astype(int)

df.to_csv(OUT / "students_clean.csv", index=False)


#5. Graphs 
sns.set_theme(style="whitegrid")

sns.countplot(data=df, x=TARGET, order=CLASSES)
plt.title("Dropout Risk Distribution")
save_graph("01_risk_distribution")

box_graphs = [("attendance_percentage", "02_attendance"),
              ("previous_year_gpa", "03_gpa"),
              ("study_hours_per_day", "04_study_hours")]
for col, name in box_graphs:
    sns.boxplot(data=df, x=TARGET, y=col, order=CLASSES)
    plt.title(f"{col} by Dropout Risk")
    save_graph(name)

plt.figure(figsize=(10, 5))
sns.countplot(data=df, x="family_income_level", hue=TARGET, hue_order=CLASSES,
              order=["Low", "Lower-Middle", "Middle", "Upper-Middle", "High"])
plt.title("Family Income vs Dropout Risk")
save_graph("05_income")

counts = pd.Series({
    "Attendance < 50%": (df["attendance_percentage"] < 50).sum(),
    "GPA < 2.00": (df["previous_year_gpa"] < 2).sum(),
    "Study < 1 hour": (df["study_hours_per_day"] < 1).sum(),
    "Low income": df["low_income_flag"].sum(),
})
counts.plot(kind="bar", rot=20, figsize=(10, 5))
plt.title("Student Support Indicators")
save_graph("06_support_indicators")


# 6. Split data (use the existing split)
# Check dataset split percentage
print("\nDataset Split Count:")
print(df["data_split"].value_counts())
 
print("\nDataset Split Percentage:")
print(
    (df["data_split"].value_counts(normalize=True) * 100).round(2)
)
train = df[df["data_split"] == "train"]
validation = df[df["data_split"] == "validation"]
test = df[df["data_split"] == "test"]
print("Train:", len(train), "Validation:", len(validation), "Test:", len(test))

if train.empty or validation.empty or test.empty:
    raise ValueError("One of the data splits is empty.")
if set(train[TARGET]) != set(CLASSES):
    raise ValueError("Training data must have Low, Medium and High.")
  

#7. Build and train the model 
preprocess = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(strategy="median"),
                          StandardScaler()), NUMERIC),
    ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                          OneHotEncoder(handle_unknown="ignore")), CATEGORICAL),
])

# One pipeline does preprocessing + model together
model = make_pipeline(
    preprocess,
    LogisticRegression(max_iter=2000, class_weight="balanced"),
)
model.fit(train[FEATURES], train[TARGET])


#8. Check the model and save predictions
def evaluate(data, name):
    actual = data[TARGET]
    predicted = model.predict(data[FEATURES])
    probability = model.predict_proba(data[FEATURES])
    macro = {"labels": CLASSES, "average": "macro", "zero_division": 0}

    scores = {
        "Dataset": name,
        "Accuracy": accuracy_score(actual, predicted),
        "Precision": precision_score(actual, predicted, **macro),
        "Recall": recall_score(actual, predicted, **macro),
        "F1": f1_score(actual, predicted, **macro),
        "Balanced Accuracy": balanced_accuracy_score(actual, predicted),
        # ROC-AUC needs all 3 classes in the data
        "ROC-AUC": roc_auc_score(actual, probability, multi_class="ovr")
        if actual.nunique() == 3 else np.nan,
    }

    report = classification_report(actual, predicted, labels=CLASSES,
                                   zero_division=0)
    print(f"\n{name} report:\n{report}")
    (OUT / f"{name}_report.txt").write_text(report, encoding="utf-8")

    ConfusionMatrixDisplay.from_predictions(actual, predicted,
                                            labels=CLASSES, cmap="Blues")
    plt.title(f"{name} Confusion Matrix")
    save_graph(f"{name}_confusion_matrix")

    result = data[["student_id"]].copy()
    result["actual"] = actual
    result["predicted"] = predicted
    result["confidence_%"] = (probability.max(axis=1) * 100).round(2)
    for i, label in enumerate(model.classes_):
        result[f"{label}_%"] = (probability[:, i] * 100).round(2)
    result.to_csv(OUT / f"{name}_predictions.csv", index=False)

    if name == "test":
        result[result["predicted"] == "High"].to_csv(
            OUT / "high_risk_students.csv", index=False)

    return scores


scores = pd.DataFrame([evaluate(validation, "validation"),
                       evaluate(test, "test")])
scores.to_csv(OUT / "model_scores.csv", index=False)
print(scores.round(4).to_string(index=False))


#9. Important features 
importance = pd.Series(
    np.abs(model[-1].coef_).mean(axis=0),
    index=model[0].get_feature_names_out(),
).nlargest(15)

importance.sort_values().plot(kind="barh", figsize=(10, 7))
plt.title("Top 15 Features")
save_graph("feature_importance")


# 10. Save model 
joblib.dump(model, OUT / "dropout_model.pkl")
print("\nDone! All files are in:", OUT)