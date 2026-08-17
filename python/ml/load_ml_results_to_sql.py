import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

print("=" * 70)
print("       LOADING ML PREDICTIONS INTO SQL SERVER")
print("=" * 70)

# ---------------------------------------------------------------
# 1. FILE PATH
# ---------------------------------------------------------------

csv_file = r"outputs\ml\credit_eligibility_ml_predictions.csv"

print("\nLoading CSV...")
df = pd.read_csv(csv_file)

print("Rows loaded    :", len(df))
print("Columns loaded :", len(df.columns))

# ---------------------------------------------------------------
# 2. DATABASE CONNECTION
# ---------------------------------------------------------------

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

print("\nSQL Server connection: SUCCESS")

# ---------------------------------------------------------------
# 3. SELECT REQUIRED COLUMNS
# ---------------------------------------------------------------

columns = [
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
    "avg_utilization_rate",
    "eligibility_status",
    "ml_prediction",
    "ml_probability",
    "ml_prediction_status"
]

df = df[columns]

# ---------------------------------------------------------------
# 4. CLEAN DATA
# ---------------------------------------------------------------

df["customer_id"] = df["customer_id"].astype(str)

numeric_columns = [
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
    "avg_utilization_rate",
    "ml_prediction",
    "ml_probability"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# ---------------------------------------------------------------
# 5. LOAD INTO SQL SERVER
# ---------------------------------------------------------------

print("\nLoading ML results into SQL Server...")

df.to_sql(
    "CustomerCreditEligibilityML",
    con=engine,
    schema="dbo",
    if_exists="replace",
    index=False,
    chunksize=5000,
    method=None
)

print("ML results loaded successfully.")

# ---------------------------------------------------------------
# 6. VALIDATION
# ---------------------------------------------------------------

check_query = """
SELECT COUNT(*) AS total_customers
FROM dbo.CustomerCreditEligibilityML
"""

count_df = pd.read_sql(
    check_query,
    engine
)

print("\nSQL Server rows:")
print(count_df)

distribution_query = """
SELECT
    ml_prediction_status,
    COUNT(*) AS customer_count
FROM dbo.CustomerCreditEligibilityML
GROUP BY ml_prediction_status
ORDER BY customer_count DESC
"""

distribution = pd.read_sql(
    distribution_query,
    engine
)

print("\nML prediction distribution:")
print(distribution.to_string(index=False))

# ---------------------------------------------------------------
# 7. TOP ELIGIBLE CUSTOMERS
# ---------------------------------------------------------------

top_query = """
SELECT TOP 20
    customer_id,
    monthly_income,
    credit_score,
    risk_segment,
    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate,
    ml_probability,
    ml_prediction_status
FROM dbo.CustomerCreditEligibilityML
WHERE ml_prediction_status = 'Eligible'
ORDER BY ml_probability DESC
"""

top_customers = pd.read_sql(
    top_query,
    engine
)

print("\nTop ML eligible customers:")
print(top_customers.to_string(index=False))

print("\n" + "=" * 70)
print("ML RESULTS LOADED SUCCESSFULLY")
print("=" * 70)