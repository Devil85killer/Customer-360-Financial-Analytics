import os
import sys
import pandas as pd
import numpy as np

# ============================================================
# CUSTOMER 360 - BUILD CUSTOMER LEVEL ANALYTICS TABLE
# ============================================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs", "customer360")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("       CUSTOMER 360 - CUSTOMER LEVEL FEATURE ENGINEERING")
print("=" * 70)


# ============================================================
# 1. LOAD DATA
# ============================================================

print("\nLoading customer master...")
customers = pd.read_csv(
    os.path.join(RAW_DIR, "customers.csv")
)

print("Customers:", len(customers))

print("\nLoading bank transactions...")
bank = pd.read_csv(
    os.path.join(RAW_DIR, "bank_transactions.csv")
)

print("Bank transactions:", len(bank))

print("\nLoading UPI transactions...")
upi = pd.read_csv(
    os.path.join(RAW_DIR, "upi_transactions.csv")
)

print("UPI transactions:", len(upi))

print("\nLoading credit card accounts...")
cc_accounts = pd.read_csv(
    os.path.join(RAW_DIR, "credit_card_accounts.csv")
)

print("Credit card accounts:", len(cc_accounts))

print("\nLoading credit card transactions...")
cc_txn = pd.read_csv(
    os.path.join(RAW_DIR, "credit_card_transactions.csv")
)

print("Credit card transactions:", len(cc_txn))


# ============================================================
# 2. BASIC VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("DATA VALIDATION")
print("=" * 70)

required_customer_columns = [
    "customer_id",
    "age",
    "gender",
    "city",
    "state",
    "occupation",
    "monthly_income",
    "credit_score",
    "customer_segment",
    "customer_status",
    "digital_engagement_score",
    "risk_score",
    "risk_segment"
]

for col in required_customer_columns:
    if col not in customers.columns:
        print(f"ERROR: Missing customer column: {col}")
        sys.exit(1)

required_bank_columns = [
    "customer_id",
    "amount",
    "fraud_flag"
]

required_upi_columns = [
    "customer_id",
    "amount",
    "fraud_flag"
]

required_cc_account_columns = [
    "customer_id",
    "credit_card_account_id",
    "credit_limit",
    "current_balance",
    "available_credit",
    "utilization_rate",
    "account_status",
    "overdue_flag"
]

required_cc_txn_columns = [
    "customer_id",
    "credit_card_account_id",
    "amount",
    "fraud_flag"
]

for col in required_bank_columns:
    if col not in bank.columns:
        print(f"ERROR: Missing bank column: {col}")
        sys.exit(1)

for col in required_upi_columns:
    if col not in upi.columns:
        print(f"ERROR: Missing UPI column: {col}")
        sys.exit(1)

for col in required_cc_account_columns:
    if col not in cc_accounts.columns:
        print(f"ERROR: Missing credit-card account column: {col}")
        sys.exit(1)

for col in required_cc_txn_columns:
    if col not in cc_txn.columns:
        print(f"ERROR: Missing credit-card transaction column: {col}")
        sys.exit(1)

print("Required column validation: PASS")


# ============================================================
# 3. ENSURE NUMERIC COLUMNS
# ============================================================

numeric_columns = [
    "monthly_income",
    "credit_score",
    "digital_engagement_score",
    "risk_score"
]

for col in numeric_columns:
    customers[col] = pd.to_numeric(
        customers[col],
        errors="coerce"
    )

bank["amount"] = pd.to_numeric(
    bank["amount"],
    errors="coerce"
)

bank["fraud_flag"] = pd.to_numeric(
    bank["fraud_flag"],
    errors="coerce"
).fillna(0).astype(int)

upi["amount"] = pd.to_numeric(
    upi["amount"],
    errors="coerce"
)

upi["fraud_flag"] = pd.to_numeric(
    upi["fraud_flag"],
    errors="coerce"
).fillna(0).astype(int)

cc_accounts["credit_limit"] = pd.to_numeric(
    cc_accounts["credit_limit"],
    errors="coerce"
)

cc_accounts["current_balance"] = pd.to_numeric(
    cc_accounts["current_balance"],
    errors="coerce"
)

cc_accounts["available_credit"] = pd.to_numeric(
    cc_accounts["available_credit"],
    errors="coerce"
)

cc_accounts["utilization_rate"] = pd.to_numeric(
    cc_accounts["utilization_rate"],
    errors="coerce"
)

cc_accounts["overdue_flag"] = pd.to_numeric(
    cc_accounts["overdue_flag"],
    errors="coerce"
).fillna(0).astype(int)

cc_txn["amount"] = pd.to_numeric(
    cc_txn["amount"],
    errors="coerce"
)

cc_txn["fraud_flag"] = pd.to_numeric(
    cc_txn["fraud_flag"],
    errors="coerce"
).fillna(0).astype(int)


# ============================================================
# 4. CUSTOMER MASTER BASE
# ============================================================

customer_360 = customers.copy()

print("\nCustomer master base created:", len(customer_360))


# ============================================================
# 5. BANK AGGREGATION
# ============================================================

print("\nCreating bank transaction features...")

bank_features = (
    bank.groupby("customer_id")
    .agg(
        bank_transaction_count=("amount", "count"),
        bank_total_spending=("amount", "sum"),
        bank_average_transaction=("amount", "mean"),
        bank_max_transaction=("amount", "max"),
        bank_min_transaction=("amount", "min"),
        bank_fraud_transactions=("fraud_flag", "sum")
    )
    .reset_index()
)

bank_features["bank_fraud_rate"] = np.where(
    bank_features["bank_transaction_count"] > 0,
    bank_features["bank_fraud_transactions"]
    / bank_features["bank_transaction_count"],
    0
)

print(
    "Customers with bank transactions:",
    len(bank_features)
)


# ============================================================
# 6. BANK TRANSACTION TYPE FEATURES
# ============================================================

bank_type = pd.crosstab(
    bank["customer_id"],
    bank["transaction_type"]
)

bank_type.columns = [
    "bank_type_" + str(col).lower() + "_count"
    for col in bank_type.columns
]

bank_type = bank_type.reset_index()


# ============================================================
# 7. UPI AGGREGATION
# ============================================================

print("\nCreating UPI transaction features...")

upi_features = (
    upi.groupby("customer_id")
    .agg(
        upi_transaction_count=("amount", "count"),
        upi_total_spending=("amount", "sum"),
        upi_average_transaction=("amount", "mean"),
        upi_max_transaction=("amount", "max"),
        upi_min_transaction=("amount", "min"),
        upi_fraud_transactions=("fraud_flag", "sum")
    )
    .reset_index()
)

upi_features["upi_fraud_rate"] = np.where(
    upi_features["upi_transaction_count"] > 0,
    upi_features["upi_fraud_transactions"]
    / upi_features["upi_transaction_count"],
    0
)

print(
    "Customers with UPI transactions:",
    len(upi_features)
)


# ============================================================
# 8. UPI TRANSACTION TYPE FEATURES
# ============================================================

upi_type = pd.crosstab(
    upi["customer_id"],
    upi["transaction_type"]
)

upi_type.columns = [
    "upi_type_" + str(col).lower() + "_count"
    for col in upi_type.columns
]

upi_type = upi_type.reset_index()


# ============================================================
# 9. UPI MERCHANT CATEGORY FEATURES
# ============================================================

upi_category = pd.crosstab(
    upi["customer_id"],
    upi["merchant_category"]
)

upi_category.columns = [
    "upi_category_" + str(col).lower() + "_count"
    for col in upi_category.columns
]

upi_category = upi_category.reset_index()


# ============================================================
# 10. CREDIT CARD ACCOUNT AGGREGATION
# ============================================================

print("\nCreating credit-card account features...")

cc_account_features = (
    cc_accounts.groupby("customer_id")
    .agg(
        credit_card_count=(
            "credit_card_account_id",
            "nunique"
        ),
        total_credit_limit=(
            "credit_limit",
            "sum"
        ),
        total_credit_card_balance=(
            "current_balance",
            "sum"
        ),
        total_available_credit=(
            "available_credit",
            "sum"
        ),
        average_credit_utilization=(
            "utilization_rate",
            "mean"
        ),
        blocked_card_count=(
            "account_status",
            lambda x: (x == "Blocked").sum()
        ),
        closed_card_count=(
            "account_status",
            lambda x: (x == "Closed").sum()
        ),
        overdue_card_count=(
            "overdue_flag",
            "sum"
        )
    )
    .reset_index()
)

cc_account_features["overall_credit_utilization"] = np.where(
    cc_account_features["total_credit_limit"] > 0,
    cc_account_features["total_credit_card_balance"]
    / cc_account_features["total_credit_limit"],
    0
)

print(
    "Customers with credit cards:",
    len(cc_account_features)
)


# ============================================================
# 11. CREDIT CARD TRANSACTION AGGREGATION
# ============================================================

print("\nCreating credit-card transaction features...")

cc_txn_features = (
    cc_txn.groupby("customer_id")
    .agg(
        credit_card_transaction_count=("amount", "count"),
        credit_card_total_spending=("amount", "sum"),
        credit_card_average_transaction=("amount", "mean"),
        credit_card_max_transaction=("amount", "max"),
        credit_card_min_transaction=("amount", "min"),
        credit_card_fraud_transactions=("fraud_flag", "sum")
    )
    .reset_index()
)

cc_txn_features["credit_card_fraud_rate"] = np.where(
    cc_txn_features["credit_card_transaction_count"] > 0,
    cc_txn_features["credit_card_fraud_transactions"]
    / cc_txn_features["credit_card_transaction_count"],
    0
)

print(
    "Customers with credit-card transactions:",
    len(cc_txn_features)
)


# ============================================================
# 12. CREDIT CARD TRANSACTION TYPE
# ============================================================

cc_type = pd.crosstab(
    cc_txn["customer_id"],
    cc_txn["transaction_type"]
)

cc_type.columns = [
    "cc_type_" + str(col).lower() + "_count"
    for col in cc_type.columns
]

cc_type = cc_type.reset_index()


# ============================================================
# 13. CREDIT CARD MERCHANT CATEGORY
# ============================================================

cc_category = pd.crosstab(
    cc_txn["customer_id"],
    cc_txn["merchant_category"]
)

cc_category.columns = [
    "cc_category_" + str(col).lower() + "_count"
    for col in cc_category.columns
]

cc_category = cc_category.reset_index()


# ============================================================
# 14. MERGE FEATURES
# ============================================================

print("\nMerging customer-level features...")

feature_tables = [
    bank_features,
    bank_type,
    upi_features,
    upi_type,
    upi_category,
    cc_account_features,
    cc_txn_features,
    cc_type,
    cc_category
]

for feature_table in feature_tables:

    customer_360 = customer_360.merge(
        feature_table,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )


# ============================================================
# 15. FILL MISSING TRANSACTION FEATURES
# ============================================================

print("\nFilling customers without transactions...")

transaction_columns = [
    col
    for col in customer_360.columns
    if any(
        keyword in col
        for keyword in [
            "_count",
            "_spending",
            "_transaction",
            "_fraud",
            "_rate",
            "_balance",
            "_limit",
            "_credit",
            "_utilization"
        ]
    )
]

for col in transaction_columns:

    if pd.api.types.is_numeric_dtype(
        customer_360[col]
    ):
        customer_360[col] = (
            customer_360[col]
            .fillna(0)
        )


# ============================================================
# 16. TOTAL DIGITAL SPENDING
# ============================================================

customer_360["total_digital_spending"] = (
    customer_360.get(
        "upi_total_spending",
        0
    )
    +
    customer_360.get(
        "credit_card_total_spending",
        0
    )
)


# ============================================================
# 17. TOTAL SPENDING
# ============================================================

customer_360["total_financial_spending"] = (
    customer_360.get(
        "bank_total_spending",
        0
    )
    +
    customer_360.get(
        "upi_total_spending",
        0
    )
    +
    customer_360.get(
        "credit_card_total_spending",
        0
    )
)


# ============================================================
# 18. TOTAL TRANSACTIONS
# ============================================================

customer_360["total_transactions"] = (
    customer_360.get(
        "bank_transaction_count",
        0
    )
    +
    customer_360.get(
        "upi_transaction_count",
        0
    )
    +
    customer_360.get(
        "credit_card_transaction_count",
        0
    )
)


# ============================================================
# 19. TOTAL FRAUD TRANSACTIONS
# ============================================================

customer_360["total_fraud_transactions"] = (
    customer_360.get(
        "bank_fraud_transactions",
        0
    )
    +
    customer_360.get(
        "upi_fraud_transactions",
        0
    )
    +
    customer_360.get(
        "credit_card_fraud_transactions",
        0
    )
)


# ============================================================
# 20. OVERALL FRAUD RATE
# ============================================================

customer_360["overall_fraud_rate"] = np.where(
    customer_360["total_transactions"] > 0,

    customer_360["total_fraud_transactions"]
    / customer_360["total_transactions"],

    0
)


# ============================================================
# 21. SPENDING TO INCOME RATIO
# ============================================================

customer_360["annual_income"] = (
    customer_360["monthly_income"] * 12
)

customer_360["spending_to_annual_income_ratio"] = np.where(
    customer_360["annual_income"] > 0,

    customer_360["total_financial_spending"]
    / customer_360["annual_income"],

    0
)


# ============================================================
# 22. DIGITAL SPENDING RATIO
# ============================================================

customer_360["digital_spending_ratio"] = np.where(
    customer_360["total_financial_spending"] > 0,

    customer_360["total_digital_spending"]
    / customer_360["total_financial_spending"],

    0
)


# ============================================================
# 23. CUSTOMER ACTIVITY SEGMENT
# ============================================================

customer_360["activity_segment"] = pd.cut(
    customer_360["total_transactions"],
    bins=[
        -1,
        0,
        10,
        50,
        100,
        np.inf
    ],
    labels=[
        "No Activity",
        "Low Activity",
        "Moderate Activity",
        "High Activity",
        "Very High Activity"
    ]
)


# ============================================================
# 24. SPENDING SEGMENT
# ============================================================

customer_360["spending_segment"] = pd.qcut(
    customer_360["total_financial_spending"]
    .rank(method="first"),
    q=4,
    labels=[
        "Low Spender",
        "Medium Spender",
        "High Spender",
        "Very High Spender"
    ]
)


# ============================================================
# 25. FRAUD RISK SEGMENT
# ============================================================

customer_360["fraud_risk_segment"] = np.select(
    [
        customer_360["overall_fraud_rate"] >= 0.05,
        customer_360["overall_fraud_rate"] >= 0.02,
        customer_360["overall_fraud_rate"] >= 0.01
    ],
    [
        "Very High",
        "High",
        "Medium"
    ],
    default="Low"
)


# ============================================================
# 26. DATA QUALITY VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("CUSTOMER 360 VALIDATION")
print("=" * 70)

print(
    "Rows:",
    len(customer_360)
)

print(
    "Columns:",
    len(customer_360.columns)
)

print(
    "Duplicate customer IDs:",
    customer_360["customer_id"].duplicated().sum()
)

print(
    "Missing customer IDs:",
    customer_360["customer_id"].isna().sum()
)

print(
    "Duplicate rows:",
    customer_360.duplicated().sum()
)

# Validate customer count remains exactly 100,000
if len(customer_360) != len(customers):
    print(
        "ERROR: Customer count changed after aggregation!"
    )
    sys.exit(1)

if customer_360["customer_id"].duplicated().any():
    print(
        "ERROR: Duplicate customer IDs found!"
    )
    sys.exit(1)

if customer_360["customer_id"].isna().any():
    print(
        "ERROR: Missing customer IDs found!"
    )
    sys.exit(1)

print("\nCustomer-level grain validation: PASS")


# ============================================================
# 27. CHECK FINANCIAL TOTALS
# ============================================================

print("\n" + "=" * 70)
print("TOTAL SPENDING RECONCILIATION")
print("=" * 70)

source_bank_total = bank["amount"].sum()
customer_bank_total = customer_360[
    "bank_total_spending"
].sum()

source_upi_total = upi["amount"].sum()
customer_upi_total = customer_360[
    "upi_total_spending"
].sum()

source_cc_total = cc_txn["amount"].sum()
customer_cc_total = customer_360[
    "credit_card_total_spending"
].sum()

print(
    f"Bank source total     : {source_bank_total:,.2f}"
)

print(
    f"Bank customer total   : {customer_bank_total:,.2f}"
)

print(
    f"UPI source total      : {source_upi_total:,.2f}"
)

print(
    f"UPI customer total    : {customer_upi_total:,.2f}"
)

print(
    f"Credit Card source    : {source_cc_total:,.2f}"
)

print(
    f"Credit Card customer  : {customer_cc_total:,.2f}"
)

# Reconciliation checks
bank_ok = np.isclose(
    source_bank_total,
    customer_bank_total,
    rtol=1e-9,
    atol=0.01
)

upi_ok = np.isclose(
    source_upi_total,
    customer_upi_total,
    rtol=1e-9,
    atol=0.01
)

cc_ok = np.isclose(
    source_cc_total,
    customer_cc_total,
    rtol=1e-9,
    atol=0.01
)

print(
    "\nBank reconciliation:",
    "PASS" if bank_ok else "FAIL"
)

print(
    "UPI reconciliation:",
    "PASS" if upi_ok else "FAIL"
)

print(
    "Credit Card reconciliation:",
    "PASS" if cc_ok else "FAIL"
)


# ============================================================
# 28. SAVE CUSTOMER 360
# ============================================================

output_file = os.path.join(
    PROCESSED_DIR,
    "customer_360.csv"
)

customer_360.to_csv(
    output_file,
    index=False
)

# Also save a copy in outputs
output_report = os.path.join(
    OUTPUT_DIR,
    "customer_360.csv"
)

customer_360.to_csv(
    output_report,
    index=False
)


# ============================================================
# 29. SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("CUSTOMER 360 GENERATION SUCCESS ✅")
print("=" * 70)

print(
    f"\nCustomers: {len(customer_360):,}"
)

print(
    f"Features : {len(customer_360.columns):,}"
)

print(
    f"\nSaved:"
)

print(output_file)
print(output_report)

print("\nSample Customer 360:")

display_columns = [
    "customer_id",
    "age",
    "monthly_income",
    "credit_score",
    "customer_segment",
    "risk_segment",
    "bank_transaction_count",
    "bank_total_spending",
    "upi_transaction_count",
    "upi_total_spending",
    "credit_card_count",
    "credit_card_total_spending",
    "total_financial_spending",
    "total_transactions",
    "total_fraud_transactions",
    "overall_fraud_rate",
    "activity_segment",
    "spending_segment",
    "fraud_risk_segment"
]

display_columns = [
    col
    for col in display_columns
    if col in customer_360.columns
]

print(
    customer_360[
        display_columns
    ].head(10).to_string(index=False)
)

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)