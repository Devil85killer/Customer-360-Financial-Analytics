import os
import random
import numpy as np
import pandas as pd

# ============================================================
# CUSTOMER 360 FINANCIAL ANALYTICS
# UPI TRANSACTION GENERATOR
# ============================================================

SEED = 42

random.seed(SEED)
np.random.seed(SEED)

# ============================================================
# PATHS
# ============================================================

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

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "upi_transactions.csv"
)

# ============================================================
# SETTINGS
# ============================================================

TRANSACTION_COUNT = 1_500_000

START_DATE = pd.Timestamp("2025-01-01")
END_DATE = pd.Timestamp("2026-08-15")

print("=" * 70)
print("       CUSTOMER 360 - UPI TRANSACTION GENERATION")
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
# VALIDATION
# ============================================================

if "customer_id" not in customers.columns:
    raise ValueError(
        "customer_id column missing in customers.csv"
    )

if customers["customer_id"].isna().any():
    raise ValueError(
        "Missing customer_id values found."
    )

if customers["customer_id"].duplicated().any():
    raise ValueError(
        "Duplicate customer_id values found."
    )

print(
    "Customer ID validation: PASS"
)

# ============================================================
# CUSTOMER ACTIVITY WEIGHTS
# ============================================================

income = customers[
    "monthly_income"
].astype(float)

engagement = customers[
    "digital_engagement_score"
].astype(float)

income_weight = np.sqrt(
    income / income.median()
)

engagement_weight = (
    0.70
    + engagement / 100
)

status_weight = np.where(
    customers["customer_status"].eq("Active"),
    1.50,
    np.where(
        customers["customer_status"].eq("Inactive"),
        0.55,
        0.25
    )
)

customer_weights = (
    income_weight
    * engagement_weight
    * status_weight
)

customer_weights = np.asarray(
    customer_weights,
    dtype=float
)

customer_weights = (
    customer_weights
    / customer_weights.sum()
)

# ============================================================
# SAMPLE CUSTOMERS
# ============================================================

print(
    f"\nGenerating {TRANSACTION_COUNT:,} UPI transactions..."
)

customer_index = np.random.choice(
    np.arange(len(customers)),
    size=TRANSACTION_COUNT,
    replace=True,
    p=customer_weights
)

selected_customers = (
    customers.iloc[
        customer_index
    ]
    .reset_index(drop=True)
)

# ============================================================
# TRANSACTION ID
# ============================================================

transaction_ids = [
    f"UTRX{i:09d}"
    for i in range(
        1,
        TRANSACTION_COUNT + 1
    )
]

# ============================================================
# DATE AND TIME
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

transaction_datetime = (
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
# UPI APPS
# ============================================================

upi_app = np.random.choice(
    [
        "GooglePay",
        "PhonePe",
        "Paytm",
        "BHIM",
        "AmazonPay",
        "WhatsAppPay"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.28,
        0.30,
        0.18,
        0.07,
        0.10,
        0.07
    ]
)

# ============================================================
# TRANSACTION TYPES
# ============================================================

transaction_type = np.random.choice(
    [
        "P2P",
        "P2M",
        "BILL_PAYMENT",
        "RECHARGE",
        "ONLINE_PAYMENT",
        "ATM_CASH_WITHDRAWAL"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.28,
        0.31,
        0.14,
        0.09,
        0.14,
        0.04
    ]
)

# ============================================================
# MERCHANT CATEGORY
# ============================================================

merchant_category = np.random.choice(
    [
        "Grocery",
        "Food",
        "Fuel",
        "Retail",
        "Travel",
        "Utilities",
        "Healthcare",
        "Education",
        "Entertainment",
        "Ecommerce",
        "Other"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.14,
        0.15,
        0.09,
        0.12,
        0.06,
        0.10,
        0.06,
        0.04,
        0.07,
        0.10,
        0.07
    ]
)

# ============================================================
# MERCHANT ID
# ============================================================

merchant_pool = [
    f"MER{num:06d}"
    for num in range(
        1,
        5001
    )
]

merchant_id = np.random.choice(
    merchant_pool,
    size=TRANSACTION_COUNT
)

# ============================================================
# DEVICE TYPE
# ============================================================

device_type = np.random.choice(
    [
        "Android",
        "iOS",
        "Web"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.72,
        0.22,
        0.06
    ]
)

# ============================================================
# NETWORK TYPE
# ============================================================

network_type = np.random.choice(
    [
        "4G",
        "5G",
        "WiFi",
        "3G"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.38,
        0.30,
        0.25,
        0.07
    ]
)

# ============================================================
# LOCATION
# ============================================================

state = selected_customers[
    "state"
].to_numpy()

city = selected_customers[
    "city"
].to_numpy()

# ============================================================
# AMOUNT
# ============================================================

income_array = selected_customers[
    "monthly_income"
].to_numpy()

base_amount = np.random.lognormal(
    mean=np.log(450),
    sigma=1.00,
    size=TRANSACTION_COUNT
)

income_multiplier = np.sqrt(
    income_array / 50_000
)

amount = (
    base_amount
    * np.clip(
        income_multiplier,
        0.50,
        2.50
    )
)

amount = np.clip(
    amount,
    5,
    200_000
)

# Higher amounts for some transaction types
amount += (
    (transaction_type == "ONLINE_PAYMENT")
    * np.random.uniform(
        0,
        1000,
        TRANSACTION_COUNT
    )
)

amount += (
    (transaction_type == "P2M")
    * np.random.uniform(
        0,
        500,
        TRANSACTION_COUNT
    )
)

amount = np.clip(
    amount,
    5,
    250_000
)

amount = np.round(
    amount,
    2
)

# ============================================================
# TRANSACTION HOUR
# ============================================================

transaction_hour = (
    transaction_datetime
    .hour
    .to_numpy()
)

# ============================================================
# TIME FLAGS
# ============================================================

is_night = (
    (transaction_hour < 6)
    |
    (transaction_hour >= 23)
)

business_hour_flag = (
    (transaction_hour >= 9)
    &
    (transaction_hour <= 18)
)

weekend_flag = (
    transaction_datetime
    .dayofweek
    .to_numpy()
    >= 5
)

# ============================================================
# DIGITAL RISK
# ============================================================

customer_risk_score = (
    selected_customers[
        "risk_score"
    ]
    .to_numpy()
)

customer_credit_score = (
    selected_customers[
        "credit_score"
    ]
    .to_numpy()
)

digital_engagement = (
    selected_customers[
        "digital_engagement_score"
    ]
    .to_numpy()
)

high_risk_customer = (
    customer_risk_score >= 65
)

low_credit_score = (
    customer_credit_score < 600
)

# ============================================================
# BEHAVIOURAL FLAGS
# ============================================================

high_amount_flag = (
    amount >=
    np.quantile(
        amount,
        0.95
    )
)

very_high_amount_flag = (
    amount >=
    np.quantile(
        amount,
        0.99
    )
)

unusual_night_flag = (
    is_night
    &
    (
        digital_engagement < 35
    )
)

# ============================================================
# FRAUD PROBABILITY
# ============================================================
# Fraud generated from transaction/customer behaviour.
# No fraud-derived variable is used later as a feature.

fraud_probability = (

    0.0015

    + high_risk_customer * 0.020

    + low_credit_score * 0.010

    + high_amount_flag * 0.018

    + very_high_amount_flag * 0.022

    + unusual_night_flag * 0.015

    + (
        network_type == "3G"
    ) * 0.008

    + (
        transaction_type == "ONLINE_PAYMENT"
    ) * 0.006

    + (
        transaction_type == "P2P"
    ) * 0.005

    + (
        upi_app == "BHIM"
    ) * 0.002

    + (
        merchant_category == "Other"
    ) * 0.004

)

fraud_probability = np.clip(
    fraud_probability,
    0.0003,
    0.45
)

# ============================================================
# FRAUD FLAG
# ============================================================

fraud_flag = (
    np.random.random(
        TRANSACTION_COUNT
    )
    < fraud_probability
).astype(int)

# ============================================================
# RISK LEVEL
# ============================================================

risk_level = np.select(
    [
        fraud_probability >= 0.15,
        fraud_probability >= 0.08,
        fraud_probability >= 0.04,
        fraud_probability >= 0.02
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
# TRANSACTION STATUS
# ============================================================

transaction_status = np.random.choice(
    [
        "SUCCESS",
        "FAILED",
        "PENDING",
        "REVERSED"
    ],
    size=TRANSACTION_COUNT,
    p=[
        0.945,
        0.025,
        0.020,
        0.010
    ]
)

# ============================================================
# BUILD DATAFRAME
# ============================================================

upi_transactions = pd.DataFrame({

    "transaction_id":
        transaction_ids,

    "customer_id":
        selected_customers[
            "customer_id"
        ].to_numpy(),

    "transaction_datetime":
        transaction_datetime.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

    "amount":
        amount,

    "transaction_type":
        transaction_type,

    "merchant_id":
        merchant_id,

    "merchant_category":
        merchant_category,

    "upi_app":
        upi_app,

    "device_type":
        device_type,

    "network_type":
        network_type,

    "city":
        city,

    "state":
        state,

    "transaction_hour":
        transaction_hour,

    "is_night":
        is_night.astype(int),

    "business_hour_flag":
        business_hour_flag.astype(int),

    "weekend_flag":
        weekend_flag.astype(int),

    "customer_risk_score":
        customer_risk_score,

    "high_risk_customer":
        high_risk_customer.astype(int),

    "high_amount_flag":
        high_amount_flag.astype(int),

    "very_high_amount_flag":
        very_high_amount_flag.astype(int),

    "transaction_status":
        transaction_status,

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
    "UPI TRANSACTION VALIDATION"
)

print(
    "=" * 70
)

print(
    "\nRows:",
    len(upi_transactions)
)

print(
    "Columns:",
    len(upi_transactions.columns)
)

print(
    "\nDuplicate transaction IDs:",
    upi_transactions[
        "transaction_id"
    ].duplicated().sum()
)

print(
    "Missing transaction IDs:",
    upi_transactions[
        "transaction_id"
    ].isna().sum()
)

print(
    "Missing customer IDs:",
    upi_transactions[
        "customer_id"
    ].isna().sum()
)

# ============================================================
# ORPHAN CHECK
# ============================================================

valid_customer_ids = set(
    customers[
        "customer_id"
    ]
)

orphan_count = (
    ~upi_transactions[
        "customer_id"
    ].isin(
        valid_customer_ids
    )
).sum()

print(
    "Orphan customer IDs:",
    orphan_count
)

# ============================================================
# FRAUD SUMMARY
# ============================================================

print(
    "\nFraud distribution:"
)

print(
    upi_transactions[
        "fraud_flag"
    ].value_counts()
)

fraud_rate = (
    upi_transactions[
        "fraud_flag"
    ].mean()
    * 100
)

print(
    f"\nFraud rate: {fraud_rate:.3f}%"
)

print(
    "\nUPI app distribution:"
)

print(
    upi_transactions[
        "upi_app"
    ].value_counts()
)

print(
    "\nTransaction type distribution:"
)

print(
    upi_transactions[
        "transaction_type"
    ].value_counts()
)

print(
    "\nRisk distribution:"
)

print(
    upi_transactions[
        "risk_level"
    ].value_counts()
)

print(
    "\nMerchant category distribution:"
)

print(
    upi_transactions[
        "merchant_category"
    ].value_counts()
)

# ============================================================
# SAVE
# ============================================================

upi_transactions.to_csv(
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
    upi_transactions
    .head(10)
    .to_string(
        index=False
    )
)

# ============================================================
# FINAL VALIDATION
# ============================================================

validation_passed = (

    len(upi_transactions)
    == TRANSACTION_COUNT

    and
    upi_transactions[
        "transaction_id"
    ].notna().all()

    and
    not upi_transactions[
        "transaction_id"
    ].duplicated().any()

    and
    upi_transactions[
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
        "UPI TRANSACTION GENERATION: SUCCESS ✅"
    )

else:

    print(
        "UPI TRANSACTION GENERATION: FAILED ❌"
    )

print(
    "=" * 70
)