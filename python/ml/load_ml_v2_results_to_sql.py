import os
import pandas as pd
from sqlalchemy import create_engine, text

print("=" * 70)
print("       LOADING ML V2 PREDICTIONS INTO SQL SERVER")
print("=" * 70)

# ---------------------------------------------------------
# 1. Paths
# ---------------------------------------------------------
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

CSV_PATH = os.path.join(
    BASE_DIR,
    "outputs",
    "ml",
    "credit_risk_ml_predictions_v2.csv"
)

# ---------------------------------------------------------
# 2. SQL Server connection
# ---------------------------------------------------------
SERVER = r"localhost"
DATABASE = "Customer360DB"

CONNECTION_STRING = (
    "mssql+pyodbc://@"
    + SERVER
    + "/"
    + DATABASE
    + "?driver=ODBC+Driver+17+for+SQL+Server"
    "&trusted_connection=yes"
    "&TrustServerCertificate=yes"
)

try:
    engine = create_engine(CONNECTION_STRING, fast_executemany=True)

    with engine.connect() as conn:
        print("\nSQL Server connection: SUCCESS")

except Exception as e:
    print("\nSQL Server connection: FAILED")
    print(e)
    raise SystemExit


# ---------------------------------------------------------
# 3. Load CSV
# ---------------------------------------------------------
print("\nLoading ML V2 CSV...")

if not os.path.exists(CSV_PATH):
    print("ERROR: CSV file not found:")
    print(CSV_PATH)
    raise SystemExit

df = pd.read_csv(CSV_PATH)

print("Rows loaded    :", len(df))
print("Columns loaded :", len(df.columns))


# ---------------------------------------------------------
# 4. Prepare data
# ---------------------------------------------------------
print("\nPreparing ML V2 results...")

df = df.replace({pd.NA: None})

# Make sure probability is numeric
if "ml_probability" in df.columns:
    df["ml_probability"] = pd.to_numeric(
        df["ml_probability"],
        errors="coerce"
    )

# Make sure prediction is integer
if "ml_prediction" in df.columns:
    df["ml_prediction"] = pd.to_numeric(
        df["ml_prediction"],
        errors="coerce"
    ).fillna(0).astype(int)


# ---------------------------------------------------------
# 5. Load into SQL Server
# ---------------------------------------------------------
print("\nLoading ML V2 results into SQL Server...")

try:

    df.to_sql(
        "CustomerCreditEligibilityMLV2",
        con=engine,
        schema="dbo",
        if_exists="replace",
        index=False,
        chunksize=5000,
        method=None
    )

    print("ML V2 results loaded successfully.")

except Exception as e:
    print("\nERROR while loading ML V2 results:")
    print(e)
    raise SystemExit


# ---------------------------------------------------------
# 6. Validate total rows
# ---------------------------------------------------------
print("\n" + "=" * 70)
print("ML V2 RESULT VALIDATION")
print("=" * 70)

with engine.connect() as conn:

    result = conn.execute(
        text("""
            SELECT COUNT(*) AS total_customers
            FROM dbo.CustomerCreditEligibilityMLV2
        """)
    )

    print("\nTotal customers loaded:")
    print(result.fetchone()[0])


# ---------------------------------------------------------
# 7. Prediction distribution
# ---------------------------------------------------------
print("\nML V2 prediction distribution:")

with engine.connect() as conn:

    result = conn.execute(
        text("""
            SELECT
                ml_prediction_status,
                COUNT(*) AS customer_count
            FROM dbo.CustomerCreditEligibilityMLV2
            GROUP BY ml_prediction_status
            ORDER BY customer_count DESC
        """)
    )

    rows = result.fetchall()

    for row in rows:
        print(f"{row[0]:20} {row[1]}")


# ---------------------------------------------------------
# 8. Top low-risk customers
# ---------------------------------------------------------
print("\n" + "=" * 70)
print("TOP ML LOW-RISK CUSTOMERS")
print("=" * 70)

with engine.connect() as conn:

    result = conn.execute(
        text("""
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
            FROM dbo.CustomerCreditEligibilityMLV2
            WHERE ml_prediction_status = 'Lower Risk'
            ORDER BY ml_probability DESC
        """)
    )

    rows = result.fetchall()

    for row in rows:
        print(row)


# ---------------------------------------------------------
# 9. Final summary
# ---------------------------------------------------------
with engine.connect() as conn:

    result = conn.execute(
        text("""
            SELECT
                COUNT(*) AS total_customers,
                SUM(CASE
                    WHEN ml_prediction_status = 'Lower Risk'
                    THEN 1 ELSE 0
                END) AS lower_risk_customers,
                SUM(CASE
                    WHEN ml_prediction_status = 'Higher Risk'
                    THEN 1 ELSE 0
                END) AS higher_risk_customers
            FROM dbo.CustomerCreditEligibilityMLV2
        """)
    )

    summary = result.fetchone()

print("\n" + "=" * 70)
print("ML V2 RESULTS LOADED SUCCESSFULLY")
print("=" * 70)

print("Total customers       :", summary[0])
print("Lower-risk customers  :", summary[1])
print("Higher-risk customers :", summary[2])

print("=" * 70)
print("DONE")
print("=" * 70)