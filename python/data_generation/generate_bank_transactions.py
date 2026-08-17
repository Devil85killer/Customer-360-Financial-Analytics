import os
import random
import numpy as np
import pandas as pd

# ============================================================
# CUSTOMER 360 FINANCIAL ANALYTICS
# BANK TRANSACTION GENERATOR
# ============================================================

SEED = 42

random.seed(SEED)
np.random.seed(SEED)

# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

CUSTOMER_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "customers.csv"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "data",
    "raw"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "bank_transactions.csv"
)

# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

TRANSACTION_COUNT = 1_000_000

START_DATE = pd.Timestamp("2025-01-01")
END_DATE = pd.Timestamp("2026-08-15")

print("=" * 70)
print("       CUSTOMER 360 - BANK TRANSACTION GENERATION")
print("=" * 70)

# ============================================================
# LOAD CUSTOMER MASTER
# ============================================================

print("\nLoading customer master...")

customers = pd.read_csv(
    CUSTOMER_FILE
)

print(
    "Customers loaded:",
    len(customers)
)

# ============================================================
# VALIDATE CUSTOMER MASTER
# ============================================================

if "customer_id" not in customers.columns:
    raise ValueError(
        "customer_id column not found in customers.csv"
    )

if customers["customer_id"].isna().any():
    raise ValueError(
        "Customer master contains missing customer_id values."
    )

if customers["customer_id"].duplicated().any():
    raise ValueError(
        "Customer master contains duplicate customer_id values."
    )

print(
    "Customer ID validation: PASS"
)

# ============================================================
# CREATE CUSTOMER WEIGHTS
# ============================================================
# Customers with higher income are given slightly higher
# transaction activity, while every customer still has a
# chance of generating transactions.

income = customers["monthly_income"].astype(float)

income_weight = np.sqrt(
    income / income.median()
)

income_weight = np.clip(
    income_weight,
    0.40,
    3.00
)

# Active customers get more activity
status_multiplier = np.where(
    customers["customer_status"].eq("Active"),
    1.50,
    np.where(
        customers["customer_status"].eq("Inactive"),
        0.60,
        0.25
    )
)

customer_weights = (
    income_weight *
    status_multiplier
)

customer_weights = np.asarray(
    customer_weights,
    dtype=float
)

customer_weights = (
    customer_weights /
    customer_weights.sum()
)

# ============================================================
# SAMPLE CUSTOMERS FOR TRANSACTIONS
# ============================================================

print(
    f"\nGenerating {TRANSACTION_COUNT:,} transactions..."
)

customer_index = np.random.choice(
    np.arange(len(customers)),
    size=TRANSACTION_COUNT,
    replace=True,
    p=customer_weights
)

selected_customers = customers.iloc[
    customer_index
].reset_index(drop=True)

# ============================================================
# TRANSACTION IDS
# ============================================================

transaction_ids = [
    f"BTRX{i:09d}"
    for i in range(
        1,
        TRANSACTION_COUNT + 1
    )
]

# ============================================================
# TRANSACTION DATE / TIME
# ============================================================

total_days = (
    END_DATE - START_DATE
).days + 1

random_days = np.random.randint(
    0,
    total_days,
    TRANSACTION_COUNT
)

random_seconds = np.random.randint(
    0,
    24 * 60 * 60,
    TRANSACTION_COUNT
)

transaction_date = (
    START_DATE
    + pd.to_timedelta(
        random_days,
        unit="D"
    )
    + pd.to_timedelta(
        random_seconds,
        unit="s"
    )
)

# ============================================================
# TRANSACTION AMOUNT
# ============================================================

customer_income = (
    selected_customers[
        "monthly_income"
    ].to_numpy()
)

# Typical transaction amount
base_amount = np.random.lognormal(
    mean=np.log(650),
    sigma=0.90,
    size=TRANSACTION_COUNT
)

income_factor = np.sqrt(
    customer_income / 50_000
)

amount = (
    base_amount *
    np.clip(
        income_factor,
        0.55,
        2.80
    )
)

amount = np.clip(
    amount,
    20,
    150_000
)

# ------------------------------------------------------------
# Occasional large transactions
# ------------------------------------------------------------

large_transaction_flag = (
    np.random.random(
        TRANSACTION_COUNT
    ) < 0.012
)

amount[
    large_transaction_flag
] *= np.random.uniform(
    2.0,
    8.0,
    large_transaction_flag.sum()
)

amount = np.clip(
    amount,
    20,
    500_000
)

amount = np.round(
    amount,
    2
)

# ============================================================
# TRANSACTION TYPES
# ============================================================

transaction_type = np.random.choice(
    [
        "POS",
        "ATM",
        "ONLINE",
        "BANK_TRANSFER",
        "BILL_PAYMENT",
        "CASH_WITHDRAWAL"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.34,
        0.16,
        0.20,
        0.13,
        0.10,
        0.07
    ]
)

# ============================================================
# MERCHANT CATEGORY
# ============================================================

merchant_category = np.random.choice(
    [
        "Grocery",
        "Fuel",
        "Retail",
        "Food",
        "Travel",
        "Healthcare",
        "Education",
        "Entertainment",
        "Utilities",
        "Other"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.18,
        0.10,
        0.16,
        0.13,
        0.07,
        0.08,
        0.05,
        0.07,
        0.09,
        0.07
    ]
)

# ============================================================
# CHANNEL
# ============================================================

channel = np.select(
    [
        transaction_type == "ATM",
        transaction_type == "ONLINE",
        transaction_type == "BANK_TRANSFER",
        transaction_type == "BILL_PAYMENT",
        transaction_type == "CASH_WITHDRAWAL"
    ],
    [
        "ATM",
        "Digital",
        "Banking",
        "Digital",
        "ATM"
    ],
    default="POS"
)

# ============================================================
# DEVICE
# ============================================================

device_type = np.random.choice(
    [
        "Mobile",
        "Desktop",
        "ATM",
        "POS"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.42,
        0.18,
        0.18,
        0.22
    ]
)

# ============================================================
# TRANSACTION STATUS
# ============================================================

transaction_status = np.random.choice(
    [
        "SUCCESS",
        "FAILED",
        "DECLINED",
        "REVERSED"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.92,
        0.035,
        0.035,
        0.01
    ]
)

# ============================================================
# BALANCE AFTER TRANSACTION
# ============================================================

# Approximate available balance based on income.
monthly_income_array = (
    selected_customers[
        "monthly_income"
    ].to_numpy()
)

opening_balance = (
    monthly_income_array *
    np.random.uniform(
        0.25,
        3.50,
        TRANSACTION_COUNT
    )
)

balance_after = (
    opening_balance - amount
)

balance_after = np.maximum(
    balance_after,
    0
)

balance_after = np.round(
    balance_after,
    2
)

# ============================================================
# GEO / BRANCH
# ============================================================

branch_city = (
    selected_customers["city"]
    .to_numpy()
)

branch_state = (
    selected_customers["state"]
    .to_numpy()
)

# ============================================================
# FRAUD RISK FACTORS
# ============================================================

transaction_hour = (
    transaction_date.hour.to_numpy()
)

is_night = (
    (transaction_hour < 6) |
    (transaction_hour >= 23)
)

high_amount = (
    amount >=
    np.quantile(
        amount,
        0.95
    )
)

digital_txn = (
    channel == "Digital"
)

failed_or_declined = (
    (
        transaction_status == "FAILED"
    )
    |
    (
        transaction_status == "DECLINED"
    )
)

# High-risk customer features
customer_risk_score = (
    selected_customers[
        "risk_score"
    ].to_numpy()
)

high_customer_risk = (
    customer_risk_score >= 65
)

low_credit_score = (
    selected_customers[
        "credit_score"
    ].to_numpy() < 600
)

# ============================================================
# FRAUD FLAG
# ============================================================
# IMPORTANT:
# Fraud is generated from behavioural transaction signals.
# No fraud-derived feature is used to create the prediction
# features later.

fraud_probability_base = (
    0.002

    + high_customer_risk * 0.025

    + low_credit_score * 0.012

    + high_amount * 0.018

    + digital_txn * 0.007

    + is_night * 0.010

    + failed_or_declined * 0.006

    + (
        transaction_type == "BANK_TRANSFER"
    ) * 0.006

    + (
        transaction_type == "ONLINE"
    ) * 0.008
)

fraud_probability_base = np.clip(
    fraud_probability_base,
    0.0005,
    0.40
)

fraud_flag = (
    np.random.random(
        TRANSACTION_COUNT
    )
    < fraud_probability_base
).astype(int)

# ============================================================
# RISK LEVEL
# ============================================================

risk_level = np.select(
    [
        fraud_probability_base >= 0.15,
        fraud_probability_base >= 0.08,
        fraud_probability_base >= 0.04,
        fraud_probability_base >= 0.02
    ],
    [
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW"
    ],
    default="NORMAL"
)

# ============================================================
# BUILD TRANSACTION DATAFRAME
# ============================================================

bank_transactions = pd.DataFrame({

    "transaction_id":
        transaction_ids,

    "customer_id":
        selected_customers[
            "customer_id"
        ].to_numpy(),

    "transaction_date":
        transaction_date.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

    "amount":
        amount,

    "transaction_type":
        transaction_type,

    "merchant_category":
        merchant_category,

    "channel":
        channel,

    "device_type":
        device_type,

    "transaction_status":
        transaction_status,

    "balance_after":
        balance_after,

    "branch_city":
        branch_city,

    "branch_state":
        branch_state,

    "transaction_hour":
        transaction_hour,

    "is_night":
        is_night.astype(int),

    "customer_risk_score":
        customer_risk_score,

    "high_customer_risk":
        high_customer_risk.astype(int),

    "fraud_flag":
        fraud_flag,

    "risk_level":
        risk_level
})

# ============================================================
# VALIDATION
# ============================================================

print(
    "\n" + "=" * 70
)

print(
    "BANK TRANSACTION VALIDATION"
)

print(
    "=" * 70
)

print(
    "\nRows:",
    len(bank_transactions)
)

print(
    "Columns:",
    len(bank_transactions.columns)
)

print(
    "\nDuplicate transaction IDs:",
    bank_transactions[
        "transaction_id"
    ].duplicated().sum()
)

print(
    "Missing transaction IDs:",
    bank_transactions[
        "transaction_id"
    ].isna().sum()
)

print(
    "Missing customer IDs:",
    bank_transactions[
        "customer_id"
    ].isna().sum()
)

# ------------------------------------------------------------
# Orphan customer check
# ------------------------------------------------------------

valid_customer_ids = set(
    customers[
        "customer_id"
    ]
)

orphan_count = (
    ~bank_transactions[
        "customer_id"
    ].isin(
        valid_customer_ids
    )
).sum()

print(
    "Orphan customer IDs:",
    orphan_count
)

print(
    "\nFraud distribution:"
)

print(
    bank_transactions[
        "fraud_flag"
    ].value_counts()
)

fraud_rate = (
    bank_transactions[
        "fraud_flag"
    ].mean() * 100
)

print(
    f"\nFraud rate: {fraud_rate:.3f}%"
)

print(
    "\nTransaction type distribution:"
)

print(
    bank_transactions[
        "transaction_type"
    ].value_counts()
)

print(
    "\nRisk distribution:"
)

print(
    bank_transactions[
        "risk_level"
    ].value_counts()
)

# ============================================================
# SAVE
# ============================================================

bank_transactions.to_csv(
    OUTPUT_FILE,
    index=False
)

print(
    "\nSaved:",
    OUTPUT_FILE
)

print(
    "\nSample transactions:"
)

print(
    bank_transactions.head(
        10
    ).to_string(
        index=False
    )
)

# ============================================================
# FINAL VALIDATION
# ============================================================

validation_passed = (

    len(bank_transactions)
    == TRANSACTION_COUNT

    and
    bank_transactions[
        "transaction_id"
    ].notna().all()

    and
    not bank_transactions[
        "transaction_id"
    ].duplicated().any()

    and
    bank_transactions[
        "customer_id"
    ].notna().all()

    and
    orphan_count == 0
)

print(
    "\n" + "=" * 70
)

if validation_passed:

    print(
        "BANK TRANSACTION GENERATION: SUCCESS ✅"
    )

else:

    print(
        "BANK TRANSACTION GENERATION: FAILED ❌"
    )

print(
    "=" * 70
)