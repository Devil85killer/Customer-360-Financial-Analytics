# ================================================================
# CUSTOMER 360 - CREDIT ELIGIBILITY ML MODEL
# ================================================================

import os
import warnings
import pandas as pd
import numpy as np

from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix
)

warnings.filterwarnings("ignore")

print("=" * 70)
print("       CUSTOMER 360 - CREDIT ELIGIBILITY ML MODEL")
print("=" * 70)

# ================================================================
# 1. DATABASE CONNECTION
# ================================================================

print("\nConnecting to SQL Server...")

server = "localhost"
database = "Customer360DB"

connection_string = (
    "mssql+pyodbc://@"
    + server
    + "/"
    + database
    + "?driver=ODBC+Driver+18+for+SQL+Server"
    "&trusted_connection=yes"
    "&TrustServerCertificate=yes"
)

engine = create_engine(connection_string)

print("Database connection: SUCCESS")

# ================================================================
# 2. LOAD DATA
# ================================================================

print("\nLoading customer credit eligibility data...")

query = """
SELECT
    customer_id,
    monthly_income,
    credit_score,
    risk_score,
    risk_segment,
    bank_transaction_count,
    bank_total_spending,
    bank_fraud_transactions,
    bank_fraud_rate,
    upi_transaction_count,
    upi_total_spending,
    upi_fraud_transactions,
    upi_fraud_rate,
    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate,
    credit_card_count,
    total_credit_limit,
    current_credit_balance,
    avg_utilization_rate,
    eligibility_score,
    eligibility_status
FROM dbo.CustomerCreditEligibility
"""

df = pd.read_sql(query, engine)

print("Rows loaded    :", len(df))
print("Columns loaded :", len(df.columns))

# ================================================================
# 3. DATA VALIDATION
# ================================================================

print("\n" + "=" * 70)
print("DATA VALIDATION")
print("=" * 70)

print("Missing values :", df.isnull().sum().sum())
print("Duplicate rows :", df.duplicated().sum())

print("\nEligibility distribution:")
print(df["eligibility_status"].value_counts())

# ================================================================
# 4. CREATE ML TARGET
# ================================================================
# Eligible = 1
# Not Eligible / Review Required = 0

print("\nCreating ML target...")

df["target"] = (
    df["eligibility_status"]
    .str.strip()
    .eq("Eligible")
    .astype(int)
)

print("\nTarget distribution:")

target_counts = df["target"].value_counts()

print("Not Eligible / Review :", target_counts.get(0, 0))
print("Eligible              :", target_counts.get(1, 0))

# ================================================================
# 5. SELECT FEATURES
# ================================================================

features = [
    "monthly_income",
    "credit_score",
    "risk_score",
    "risk_segment",
    "bank_transaction_count",
    "bank_total_spending",
    "bank_fraud_transactions",
    "bank_fraud_rate",
    "upi_transaction_count",
    "upi_total_spending",
    "upi_fraud_transactions",
    "upi_fraud_rate",
    "total_transactions",
    "total_financial_spending",
    "total_fraud_transactions",
    "overall_fraud_rate",
    "credit_card_count",
    "total_credit_limit",
    "current_credit_balance",
    "avg_utilization_rate"
]

X = df[features].copy()
y = df["target"]

print("\nFeatures used :", len(features))

# ================================================================
# 6. NUMERIC + CATEGORICAL FEATURES
# ================================================================

numeric_features = [
    "monthly_income",
    "credit_score",
    "risk_score",
    "bank_transaction_count",
    "bank_total_spending",
    "bank_fraud_transactions",
    "bank_fraud_rate",
    "upi_transaction_count",
    "upi_total_spending",
    "upi_fraud_transactions",
    "upi_fraud_rate",
    "total_transactions",
    "total_financial_spending",
    "total_fraud_transactions",
    "overall_fraud_rate",
    "credit_card_count",
    "total_credit_limit",
    "current_credit_balance",
    "avg_utilization_rate"
]

categorical_features = [
    "risk_segment"
]

# ================================================================
# 7. PREPROCESSING
# ================================================================

numeric_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_pipeline, numeric_features),
        ("cat", categorical_pipeline, categorical_features)
    ]
)

# ================================================================
# 8. RANDOM FOREST MODEL
# ================================================================

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_split=10,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)

# ================================================================
# 9. TRAIN TEST SPLIT
# ================================================================

print("\n" + "=" * 70)
print("TRAIN TEST SPLIT")
print("=" * 70)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training rows :", len(X_train))
print("Testing rows  :", len(X_test))

# ================================================================
# 10. MODEL TRAINING
# ================================================================

print("\n" + "=" * 70)
print("MODEL TRAINING")
print("=" * 70)

print("Training Random Forest...")

pipeline.fit(X_train, y_train)

print("Model training: SUCCESS")

# ================================================================
# 11. PREDICTION
# ================================================================

print("\nGenerating predictions...")

y_pred = pipeline.predict(X_test)
y_probability = pipeline.predict_proba(X_test)[:, 1]

# ================================================================
# 12. MODEL EVALUATION
# ================================================================

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, zero_division=0)
recall = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)
roc_auc = roc_auc_score(y_test, y_probability)

print("\n" + "=" * 70)
print("MODEL PERFORMANCE")
print("=" * 70)

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1 Score  : {f1:.4f}")
print(f"ROC-AUC   : {roc_auc:.4f}")

# ================================================================
# 13. CLASSIFICATION REPORT
# ================================================================

print("\n" + "=" * 70)
print("CLASSIFICATION REPORT")
print("=" * 70)

print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Not Eligible", "Eligible"],
        zero_division=0
    )
)

# ================================================================
# 14. CONFUSION MATRIX
# ================================================================

print("=" * 70)
print("CONFUSION MATRIX")
print("=" * 70)

cm = confusion_matrix(y_test, y_pred)

print("\n                Predicted")
print("              Not Eligible  Eligible")
print(
    f"Actual Not    {cm[0][0]:10d}  {cm[0][1]:8d}"
)
print(
    f"Actual Eligible{cm[1][0]:9d}  {cm[1][1]:8d}"
)

# ================================================================
# 15. FEATURE IMPORTANCE
# ================================================================

print("\n" + "=" * 70)
print("FEATURE IMPORTANCE")
print("=" * 70)

try:

    feature_names = (
        pipeline
        .named_steps["preprocessor"]
        .get_feature_names_out()
    )

    importances = (
        pipeline
        .named_steps["model"]
        .feature_importances_
    )

    importance_df = pd.DataFrame({
        "feature": feature_names,
        "importance": importances
    })

    importance_df = importance_df.sort_values(
        "importance",
        ascending=False
    )

    print("\nTop 15 important features:")

    print(
        importance_df.head(15).to_string(index=False)
    )

except Exception as e:

    print("Feature importance unavailable:", e)

# ================================================================
# 16. PREDICT ALL CUSTOMERS
# ================================================================

print("\n" + "=" * 70)
print("PREDICTING ALL CUSTOMERS")
print("=" * 70)

df["ml_prediction"] = pipeline.predict(X)

df["ml_probability"] = pipeline.predict_proba(X)[:, 1]

df["ml_prediction_status"] = np.where(
    df["ml_prediction"] == 1,
    "Eligible",
    "Not Eligible"
)

# ================================================================
# 17. SAVE ML RESULTS
# ================================================================

output_dir = "outputs\\ml"

os.makedirs(output_dir, exist_ok=True)

output_file = (
    output_dir
    + "\\credit_eligibility_ml_predictions.csv"
)

df.to_csv(
    output_file,
    index=False
)

print("\nML predictions saved:")
print(output_file)

# ================================================================
# 18. SAVE TOP ELIGIBLE CUSTOMERS
# ================================================================

top_eligible = (
    df[df["ml_prediction_status"] == "Eligible"]
    .sort_values(
        "ml_probability",
        ascending=False
    )
    .head(1000)
)

top_file = (
    output_dir
    + "\\top_eligible_customers.csv"
)

top_eligible.to_csv(
    top_file,
    index=False
)

print("\nTop eligible customers saved:")
print(top_file)

# ================================================================
# 19. FINAL SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("CREDIT ELIGIBILITY ML COMPLETED SUCCESSFULLY")
print("=" * 70)

print("Total customers       :", len(df))
print(
    "ML predicted eligible :",
    int(df["ml_prediction"].sum())
)
print(
    "ML predicted not eligible :",
    int((df["ml_prediction"] == 0).sum())
)

print(f"Accuracy              : {accuracy:.4f}")
print(f"Precision             : {precision:.4f}")
print(f"Recall                : {recall:.4f}")
print(f"F1 Score              : {f1:.4f}")
print(f"ROC-AUC               : {roc_auc:.4f}")

print("\nOutput files:")
print(output_file)
print(top_file)

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)