import os
import pandas as pd
import numpy as np

from sqlalchemy import create_engine
from urllib.parse import quote_plus

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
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

import joblib


print("=" * 70)
print("       CUSTOMER 360 - CREDIT ELIGIBILITY ML MODEL V2")
print("       LEAKAGE-REDUCED VERSION")
print("=" * 70)


# ================================================================
# 1. SQL SERVER CONNECTION
# ================================================================

print("\nConnecting to SQL Server...")

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=Customer360DB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

engine = create_engine(
    "mssql+pyodbc:///?odbc_connect="
    + quote_plus(connection_string)
)

print("Database connection: SUCCESS")


# ================================================================
# 2. LOAD CUSTOMER 360 DATA
# ================================================================

print("\nLoading Customer 360 data...")

query = """
SELECT
    customer_id,
    monthly_income,
    credit_score,
    risk_score,
    risk_segment,

    bank_transaction_count,
    bank_total_spending,
    bank_avg_transaction,
    bank_fraud_transactions,
    bank_fraud_rate,

    upi_transaction_count,
    upi_total_spending,
    upi_avg_transaction,
    upi_fraud_transactions,
    upi_fraud_rate,

    credit_card_count,
    total_credit_limit,
    current_credit_balance,
    avg_utilization_rate,

    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate
FROM dbo.Customer360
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


# ================================================================
# 4. CREATE INDEPENDENT ML TARGET
# ================================================================
#
# IMPORTANT:
# We DO NOT use eligibility_status as target.
#
# We create a behavioral credit-risk target using:
#   - fraud rate
#   - credit score
#   - utilization
#   - financial activity
#
# This is a proxy target for this synthetic project.
#
# ================================================================

print("\nCreating independent behavioral ML target...")

df["ml_target"] = np.where(
    (
        (df["credit_score"] >= 650)
        &
        (df["overall_fraud_rate"] <= 0.05)
        &
        (df["avg_utilization_rate"] <= 0.80)
        &
        (df["monthly_income"] >= 30000)
    ),
    1,
    0
)

print("\nTarget distribution:")

print(
    df["ml_target"]
    .value_counts()
    .rename(
        index={
            0: "Higher Risk",
            1: "Lower Risk"
        }
    )
)


# ================================================================
# 5. FEATURES
# ================================================================

features = [
    "monthly_income",
    "credit_score",
    "risk_score",
    "risk_segment",

    "bank_transaction_count",
    "bank_total_spending",
    "bank_avg_transaction",
    "bank_fraud_transactions",
    "bank_fraud_rate",

    "upi_transaction_count",
    "upi_total_spending",
    "upi_avg_transaction",
    "upi_fraud_transactions",
    "upi_fraud_rate",

    "credit_card_count",
    "total_credit_limit",
    "current_credit_balance",
    "avg_utilization_rate",

    "total_transactions",
    "total_financial_spending",
    "total_fraud_transactions",
    "overall_fraud_rate"
]

X = df[features]
y = df["ml_target"]


print("\nFeatures used :", len(features))


# ================================================================
# 6. TRAIN TEST SPLIT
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
# 7. NUMERIC / CATEGORICAL FEATURES
# ================================================================

numeric_features = [
    "monthly_income",
    "credit_score",
    "risk_score",

    "bank_transaction_count",
    "bank_total_spending",
    "bank_avg_transaction",
    "bank_fraud_transactions",
    "bank_fraud_rate",

    "upi_transaction_count",
    "upi_total_spending",
    "upi_avg_transaction",
    "upi_fraud_transactions",
    "upi_fraud_rate",

    "credit_card_count",
    "total_credit_limit",
    "current_credit_balance",
    "avg_utilization_rate",

    "total_transactions",
    "total_financial_spending",
    "total_fraud_transactions",
    "overall_fraud_rate"
]

categorical_features = [
    "risk_segment"
]


# ================================================================
# 8. PREPROCESSING
# ================================================================

numeric_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        )
    ]
)

categorical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            numeric_pipeline,
            numeric_features
        ),
        (
            "cat",
            categorical_pipeline,
            categorical_features
        )
    ]
)


# ================================================================
# 9. RANDOM FOREST
# ================================================================

print("\n" + "=" * 70)
print("MODEL TRAINING")
print("=" * 70)

model = RandomForestClassifier(
    n_estimators=250,
    max_depth=12,
    min_samples_leaf=10,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

pipeline = Pipeline(
    steps=[
        (
            "preprocessor",
            preprocessor
        ),
        (
            "model",
            model
        )
    ]
)

print("Training Random Forest...")

pipeline.fit(
    X_train,
    y_train
)

print("Model training: SUCCESS")


# ================================================================
# 10. TEST PREDICTIONS
# ================================================================

print("\nGenerating predictions...")

y_pred = pipeline.predict(X_test)

y_probability = pipeline.predict_proba(X_test)[:, 1]


# ================================================================
# 11. MODEL PERFORMANCE
# ================================================================

accuracy = accuracy_score(
    y_test,
    y_pred
)

precision = precision_score(
    y_test,
    y_pred,
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    zero_division=0
)

roc_auc = roc_auc_score(
    y_test,
    y_probability
)


print("\n" + "=" * 70)
print("MODEL PERFORMANCE - TEST DATA")
print("=" * 70)

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1 Score  : {f1:.4f}")
print(f"ROC-AUC   : {roc_auc:.4f}")


# ================================================================
# 12. CLASSIFICATION REPORT
# ================================================================

print("\n" + "=" * 70)
print("CLASSIFICATION REPORT")
print("=" * 70)

print(
    classification_report(
        y_test,
        y_pred,
        target_names=[
            "Higher Risk",
            "Lower Risk"
        ],
        zero_division=0
    )
)


# ================================================================
# 13. CONFUSION MATRIX
# ================================================================

print("\n" + "=" * 70)
print("CONFUSION MATRIX")
print("=" * 70)

cm = confusion_matrix(
    y_test,
    y_pred
)

print(
    "\n              Predicted"
)

print(
    "              Higher  Lower"
)

print(
    f"Actual Higher {cm[0][0]:8d} {cm[0][1]:7d}"
)

print(
    f"Actual Lower  {cm[1][0]:8d} {cm[1][1]:7d}"
)


# ================================================================
# 14. FEATURE IMPORTANCE
# ================================================================

print("\n" + "=" * 70)
print("FEATURE IMPORTANCE")
print("=" * 70)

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

importance_df = pd.DataFrame(
    {
        "feature": feature_names,
        "importance": importances
    }
)

importance_df = importance_df.sort_values(
    "importance",
    ascending=False
)

print("\nTop 15 important features:")

print(
    importance_df
    .head(15)
    .to_string(index=False)
)


# ================================================================
# 15. PREDICT ALL CUSTOMERS
# ================================================================

print("\n" + "=" * 70)
print("PREDICTING ALL CUSTOMERS")
print("=" * 70)

all_predictions = pipeline.predict(X)

all_probabilities = pipeline.predict_proba(X)[:, 1]


# ================================================================
# 16. CREATE OUTPUT DATASET
# ================================================================

output_df = df[
    [
        "customer_id",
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
].copy()


output_df["ml_prediction"] = all_predictions

output_df["ml_probability"] = all_probabilities

output_df["ml_prediction_status"] = np.where(
    all_predictions == 1,
    "Lower Risk",
    "Higher Risk"
)


# ================================================================
# 17. OUTPUT DIRECTORY
# ================================================================

output_dir = "outputs/ml"

os.makedirs(
    output_dir,
    exist_ok=True
)


# ================================================================
# 18. SAVE PREDICTIONS
# ================================================================

prediction_file = (
    f"{output_dir}/"
    "credit_risk_ml_predictions_v2.csv"
)

output_df.to_csv(
    prediction_file,
    index=False
)

print("\nML predictions saved:")
print(prediction_file)


# ================================================================
# 19. TOP LOW-RISK CUSTOMERS
# ================================================================

top_customers = (
    output_df[
        output_df["ml_prediction_status"] == "Lower Risk"
    ]
    .sort_values(
        "ml_probability",
        ascending=False
    )
    .head(100)
)

top_file = (
    f"{output_dir}/"
    "top_low_risk_customers_v2.csv"
)

top_customers.to_csv(
    top_file,
    index=False
)

print("\nTop low-risk customers saved:")
print(top_file)


# ================================================================
# 20. SAVE MODEL
# ================================================================

model_file = (
    f"{output_dir}/"
    "credit_risk_random_forest_v2.joblib"
)

joblib.dump(
    pipeline,
    model_file
)

print("\nModel saved:")
print(model_file)


# ================================================================
# 21. FINAL SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("CREDIT RISK ML V2 COMPLETED SUCCESSFULLY")
print("=" * 70)

print(
    f"Total customers       : {len(output_df)}"
)

print(
    "Lower-risk customers  :",
    int((all_predictions == 1).sum())
)

print(
    "Higher-risk customers :",
    int((all_predictions == 0).sum())
)

print(
    f"Accuracy              : {accuracy:.4f}"
)

print(
    f"Precision             : {precision:.4f}"
)

print(
    f"Recall                : {recall:.4f}"
)

print(
    f"F1 Score              : {f1:.4f}"
)

print(
    f"ROC-AUC               : {roc_auc:.4f}"
)

print("\nOutput files:")
print(prediction_file)
print(top_file)
print(model_file)

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)