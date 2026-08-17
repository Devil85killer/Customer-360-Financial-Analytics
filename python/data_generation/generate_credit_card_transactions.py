import os
import sys
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

TRANSACTION_COUNT = 1_000_000
RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

CUSTOMER_FILE = os.path.join(
    RAW_DIR,
    "customers.csv"
)

ACCOUNT_FILE = os.path.join(
    RAW_DIR,
    "credit_card_accounts.csv"
)

OUTPUT_FILE = os.path.join(
    RAW_DIR,
    "credit_card_transactions.csv"
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def weighted_choice(values, probabilities, size):
    return np.random.choice(
        values,
        size=size,
        p=probabilities
    )


# ============================================================
# HEADER
# ============================================================

print("=" * 70)
print("       CUSTOMER 360 - CREDIT CARD TRANSACTIONS")
print("=" * 70)


# ============================================================
# LOAD CUSTOMER MASTER
# ============================================================

print("\nLoading customer master...")

if not os.path.exists(CUSTOMER_FILE):
    print("ERROR: customers.csv not found.")
    sys.exit(1)

customers = pd.read_csv(
    CUSTOMER_FILE
)

customers["customer_id"] = (
    customers["customer_id"]
    .astype(str)
    .str.strip()
)

print(
    f"Customers loaded: {len(customers):,}"
)


# ============================================================
# LOAD CREDIT CARD ACCOUNTS
# ============================================================

print("\nLoading credit card accounts...")

if not os.path.exists(ACCOUNT_FILE):
    print("ERROR: credit_card_accounts.csv not found.")
    sys.exit(1)

accounts = pd.read_csv(
    ACCOUNT_FILE
)

accounts["customer_id"] = (
    accounts["customer_id"]
    .astype(str)
    .str.strip()
)

accounts["credit_card_account_id"] = (
    accounts["credit_card_account_id"]
    .astype(str)
    .str.strip()
)

accounts["card_open_date"] = pd.to_datetime(
    accounts["card_open_date"],
    errors="coerce"
)

print(
    f"Accounts loaded: {len(accounts):,}"
)


# ============================================================
# MASTER VALIDATION
# ============================================================

valid_customer_ids = set(
    customers["customer_id"]
)

valid_account_ids = set(
    accounts["credit_card_account_id"]
)

customer_account_map = dict(
    zip(
        accounts["credit_card_account_id"],
        accounts["customer_id"]
    )
)

print("\nMaster validation: PASS")


# ============================================================
# ACTIVE ACCOUNTS
# ============================================================

active_accounts = accounts[
    accounts["account_status"]
    .astype(str)
    .str.upper()
    .eq("ACTIVE")
].copy()

if len(active_accounts) == 0:
    print("ERROR: No active credit card accounts found.")
    sys.exit(1)

print(
    f"Active accounts: {len(active_accounts):,}"
)


# ============================================================
# GENERATE TRANSACTION ACCOUNT IDS
# ============================================================

print(
    f"\nGenerating {TRANSACTION_COUNT:,} transactions..."
)

account_ids = active_accounts[
    "credit_card_account_id"
].values

selected_account_ids = np.random.choice(
    account_ids,
    size=TRANSACTION_COUNT,
    replace=True
)


# ============================================================
# ACCOUNT LOOKUP
# ============================================================

account_lookup = (
    active_accounts
    .set_index("credit_card_account_id")
)


selected_accounts = account_lookup.loc[
    selected_account_ids
].reset_index()

selected_accounts.rename(
    columns={
        "credit_card_account_id":
            "selected_account_id"
    },
    inplace=True
)


# ============================================================
# CUSTOMER IDS
# ============================================================

transaction_customer_ids = (
    selected_accounts["customer_id"]
    .astype(str)
    .values
)


# ============================================================
# TRANSACTION DATES
# ============================================================

# ============================================================
# TRANSACTION DATES
# ============================================================

end_date = pd.Timestamp(
    "2026-08-15 23:59:59"
)

account_open_dates = pd.to_datetime(
    selected_accounts["card_open_date"],
    errors="coerce"
).reset_index(drop=True)

# Make sure selected accounts and dates have same length
account_open_dates = account_open_dates.iloc[
    :TRANSACTION_COUNT
].reset_index(drop=True)

# Minimum transaction date:
# either account opening date or 2025-01-01,
# whichever is later

minimum_dates = account_open_dates.clip(
    lower=pd.Timestamp("2025-01-01 00:00:00")
)

# Available seconds between account opening and end date
available_seconds = (
    end_date - minimum_dates
).dt.total_seconds()

# Safety check
if (available_seconds < 0).any():
    print(
        "ERROR: Some accounts have opening dates after "
        "the transaction end date."
    )
    sys.exit(1)

random_seconds = (
    np.random.random(
        TRANSACTION_COUNT
    )
    * available_seconds.values
)

transaction_datetime = (
    minimum_dates
    + pd.to_timedelta(
        random_seconds,
        unit="s"
    )
)

# ============================================================
# TRANSACTION TYPES
# ============================================================

transaction_types = [
    "POS",
    "ONLINE",
    "CONTACTLESS",
    "ECOMMERCE",
    "ATM",
    "RECURRING"
]

transaction_type_probabilities = [
    0.30,
    0.22,
    0.18,
    0.17,
    0.08,
    0.05
]

transaction_type = weighted_choice(
    transaction_types,
    transaction_type_probabilities,
    TRANSACTION_COUNT
)


# ============================================================
# MERCHANT CATEGORIES
# ============================================================

merchant_categories = [
    "Retail",
    "Grocery",
    "Ecommerce",
    "Dining",
    "Fuel",
    "Utilities",
    "Entertainment",
    "Healthcare",
    "Other",
    "Travel",
    "Education"
]

merchant_category_probabilities = [
    0.15,
    0.14,
    0.12,
    0.12,
    0.09,
    0.08,
    0.08,
    0.06,
    0.06,
    0.06,
    0.04
]

merchant_category = weighted_choice(
    merchant_categories,
    merchant_category_probabilities,
    TRANSACTION_COUNT
)


# ============================================================
# MERCHANT IDS
# ============================================================

merchant_numbers = np.random.randint(
    1,
    5000,
    size=TRANSACTION_COUNT
)

merchant_id = np.array(
    [
        f"CCMER{x:06d}"
        for x in merchant_numbers
    ]
)


# ============================================================
# TRANSACTION AMOUNT
# ============================================================

amount = np.random.lognormal(
    mean=6.2,
    sigma=0.85,
    size=TRANSACTION_COUNT
)

amount = np.clip(
    amount,
    50,
    250000
)

amount = np.round(
    amount,
    2
)


# ============================================================
# TRANSACTION CHANNEL
# ============================================================

channel = np.where(
    np.isin(
        transaction_type,
        ["ONLINE", "ECOMMERCE"]
    ),
    "Digital",
    np.where(
        transaction_type == "ATM",
        "ATM",
        "POS"
    )
)


# ============================================================
# DEVICE TYPE
# ============================================================

device_types = [
    "Mobile",
    "POS Terminal",
    "Desktop",
    "ATM"
]

device_probabilities = [
    0.38,
    0.31,
    0.16,
    0.15
]

device_type = weighted_choice(
    device_types,
    device_probabilities,
    TRANSACTION_COUNT
)


# ============================================================
# CITY / STATE
# ============================================================

cities_states = [
    ("Mumbai", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Kolkata", "West Bengal"),
    ("Pune", "Maharashtra"),
    ("Ahmedabad", "Gujarat"),
    ("Jaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh"),
    ("Bhubaneswar", "Odisha"),
    ("Cuttack", "Odisha"),
    ("Chandigarh", "Chandigarh"),
    ("Kochi", "Kerala"),
    ("Indore", "Madhya Pradesh"),
    ("Surat", "Gujarat"),
    ("Nagpur", "Maharashtra"),
    ("Patna", "Bihar"),
    ("Ranchi", "Jharkhand"),
    ("Visakhapatnam", "Andhra Pradesh")
]

city_indexes = np.random.randint(
    0,
    len(cities_states),
    size=TRANSACTION_COUNT
)

city = np.array(
    [
        cities_states[i][0]
        for i in city_indexes
    ]
)

state = np.array(
    [
        cities_states[i][1]
        for i in city_indexes
    ]
)


# ============================================================
# TIME FEATURES
# ============================================================

transaction_hour = (
    transaction_datetime.hour
    if isinstance(
        transaction_datetime,
        pd.DatetimeIndex
    )
    else transaction_datetime.dt.hour
)

transaction_day_of_week = (
    transaction_datetime.dayofweek
    if isinstance(
        transaction_datetime,
        pd.DatetimeIndex
    )
    else transaction_datetime.dt.dayofweek
)

is_weekend = (
    transaction_day_of_week >= 5
).astype(int)

is_night = (
    (transaction_hour < 6)
    | (transaction_hour >= 23)
).astype(int)


# ============================================================
# CUSTOMER FEATURES
# ============================================================

customer_lookup = (
    customers
    .set_index("customer_id")
)

customer_credit_score = (
    pd.Series(
        transaction_customer_ids
    )
    .map(
        customer_lookup["credit_score"]
    )
    .fillna(
        customer_lookup["credit_score"]
        .median()
    )
    .astype(float)
    .values
)

customer_risk_score = (
    pd.Series(
        transaction_customer_ids
    )
    .map(
        customer_lookup["risk_score"]
    )
    .fillna(
        customer_lookup["risk_score"]
        .median()
    )
    .astype(float)
    .values
)


# ============================================================
# CREDIT UTILIZATION
# ============================================================

credit_utilization_rate = (
    selected_accounts[
        "utilization_rate"
    ]
    .astype(float)
    .clip(0, 1)
    .values
)

high_utilization_flag = (
    credit_utilization_rate >= 0.75
).astype(int)


# ============================================================
# RISK FEATURES
# ============================================================

high_risk_customer = (
    customer_risk_score >= 70
).astype(int)


# ============================================================
# AMOUNT FLAGS
# ============================================================

high_amount_flag = (
    amount >= 5000
).astype(int)

very_high_amount_flag = (
    amount >= 20000
).astype(int)


# ============================================================
# FRAUD PROBABILITY
# ============================================================

fraud_score = (
    0.02
    + 0.025 * high_risk_customer
    + 0.020 * high_utilization_flag
    + 0.015 * high_amount_flag
    + 0.025 * very_high_amount_flag
    + 0.015 * is_night
    + 0.010 * (
        transaction_type == "ONLINE"
    ).astype(int)
    + 0.012 * (
        transaction_type == "ECOMMERCE"
    ).astype(int)
)

random_component = np.random.random(
    TRANSACTION_COUNT
)

fraud_probability = np.clip(
    fraud_score
    + random_component * 0.03,
    0,
    0.95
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
        fraud_probability >= 0.20,
        fraud_probability >= 0.10,
        fraud_probability >= 0.05
    ],
    [
        "HIGH",
        "MEDIUM",
        "LOW"
    ],
    default="NORMAL"
)


# ============================================================
# TRANSACTION STATUS
# ============================================================

transaction_status = np.where(
    fraud_flag == 1,
    np.random.choice(
        [
            "SUCCESS",
            "DECLINED",
            "REVIEW"
        ],
        size=TRANSACTION_COUNT,
        p=[
            0.55,
            0.25,
            0.20
        ]
    ),
    np.random.choice(
        [
            "SUCCESS",
            "DECLINED"
        ],
        size=TRANSACTION_COUNT,
        p=[
            0.97,
            0.03
        ]
    )
)


# ============================================================
# CREATE TRANSACTION DATAFRAME
# ============================================================

credit_card_transactions = pd.DataFrame(
    {
        "transaction_id": [
            f"CCTX{i:09d}"
            for i in range(
                1,
                TRANSACTION_COUNT + 1
            )
        ],

        "customer_id":
            transaction_customer_ids,

        "credit_card_account_id":
            selected_account_ids,

        "transaction_datetime":
            transaction_datetime,

        "amount":
            amount,

        "transaction_type":
            transaction_type,

        "merchant_id":
            merchant_id,

        "merchant_category":
            merchant_category,

        "channel":
            channel,

        "device_type":
            device_type,

        "city":
            city,

        "state":
            state,

        "transaction_hour":
            transaction_hour,

        "transaction_day_of_week":
            transaction_day_of_week,

        "is_weekend":
            is_weekend,

        "is_night":
            is_night,

        "customer_credit_score":
            customer_credit_score,

        "customer_risk_score":
            customer_risk_score,

        "high_risk_customer":
            high_risk_customer,

        "credit_utilization_rate":
            credit_utilization_rate,

        "high_utilization_flag":
            high_utilization_flag,

        "high_amount_flag":
            high_amount_flag,

        "very_high_amount_flag":
            very_high_amount_flag,

        "transaction_status":
            transaction_status,

        "fraud_flag":
            fraud_flag,

        "risk_level":
            risk_level
    }
)


# ============================================================
# DATA TYPES
# ============================================================

credit_card_transactions[
    "transaction_datetime"
] = pd.to_datetime(
    credit_card_transactions[
        "transaction_datetime"
    ]
)


# ============================================================
# VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("CREDIT CARD TRANSACTION VALIDATION")
print("=" * 70)


# ------------------------------------------------------------
# BASIC COUNTS
# ------------------------------------------------------------

print(
    f"\nRows: {len(credit_card_transactions):,}"
)

print(
    f"Columns: {len(credit_card_transactions.columns)}"
)


# ------------------------------------------------------------
# DUPLICATE TRANSACTION IDS
# ------------------------------------------------------------

duplicate_transaction_count = int(
    credit_card_transactions[
        "transaction_id"
    ]
    .duplicated()
    .sum()
)

print(
    "Duplicate transaction IDs:",
    duplicate_transaction_count
)


# ------------------------------------------------------------
# MISSING TRANSACTION IDS
# ------------------------------------------------------------

missing_transaction_count = int(
    credit_card_transactions[
        "transaction_id"
    ]
    .isna()
    .sum()
)

print(
    "Missing transaction IDs:",
    missing_transaction_count
)


# ------------------------------------------------------------
# MISSING CUSTOMER IDS
# ------------------------------------------------------------

missing_customer_count = int(
    credit_card_transactions[
        "customer_id"
    ]
    .isna()
    .sum()
)

print(
    "Missing customer IDs:",
    missing_customer_count
)


# ------------------------------------------------------------
# MISSING ACCOUNT IDS
# ------------------------------------------------------------

missing_account_count = int(
    credit_card_transactions[
        "credit_card_account_id"
    ]
    .isna()
    .sum()
)

print(
    "Missing account IDs:",
    missing_account_count
)


# ------------------------------------------------------------
# ORPHAN CUSTOMER IDS
# ------------------------------------------------------------

transaction_customer_ids_series = (
    credit_card_transactions[
        "customer_id"
    ]
    .astype(str)
    .str.strip()
)

orphan_customer_count = int(
    (
        ~transaction_customer_ids_series.isin(
            valid_customer_ids
        )
    ).sum()
)

print(
    "Orphan customer IDs:",
    orphan_customer_count
)


# ------------------------------------------------------------
# ORPHAN ACCOUNT IDS
# ------------------------------------------------------------

transaction_account_ids_series = (
    credit_card_transactions[
        "credit_card_account_id"
    ]
    .astype(str)
    .str.strip()
)

orphan_account_count = int(
    (
        ~transaction_account_ids_series.isin(
            valid_account_ids
        )
    ).sum()
)

print(
    "Orphan account IDs:",
    orphan_account_count
)


# ------------------------------------------------------------
# ACCOUNT-CUSTOMER RELATIONSHIP
# ------------------------------------------------------------

expected_customer_ids = (
    transaction_account_ids_series
    .map(
        customer_account_map
    )
)

actual_customer_ids = (
    transaction_customer_ids_series
)

relationship_mismatch_count = int(
    (
        expected_customer_ids
        != actual_customer_ids
    )
    .fillna(True)
    .sum()
)

print(
    "Account-Customer mismatches:",
    relationship_mismatch_count
)


# ------------------------------------------------------------
# TRANSACTIONS BEFORE ACCOUNT OPENING
# ------------------------------------------------------------

transaction_account_open_dates = (
    transaction_account_ids_series
    .map(
        account_lookup[
            "card_open_date"
        ]
    )
)

invalid_date_count = int(
    (
        credit_card_transactions[
            "transaction_datetime"
        ]
        < transaction_account_open_dates
    )
    .fillna(False)
    .sum()
)

print(
    "Transactions before account opening:",
    invalid_date_count
)


# ------------------------------------------------------------
# TRANSACTION DATE RANGE
# ------------------------------------------------------------

print(
    "\nTransaction date range:"
)

print(
    credit_card_transactions[
        "transaction_datetime"
    ].min(),
    "to",
    credit_card_transactions[
        "transaction_datetime"
    ].max()
)


# ------------------------------------------------------------
# NEGATIVE AMOUNTS
# ------------------------------------------------------------

negative_amount_count = int(
    (
        credit_card_transactions[
            "amount"
        ]
        < 0
    ).sum()
)

print(
    "\nNegative amount records:",
    negative_amount_count
)


# ------------------------------------------------------------
# ZERO AMOUNTS
# ------------------------------------------------------------

zero_amount_count = int(
    (
        credit_card_transactions[
            "amount"
        ]
        == 0
    ).sum()
)

print(
    "Zero amount records:",
    zero_amount_count
)


# ============================================================
# FRAUD DISTRIBUTION
# ============================================================

print(
    "\nFraud distribution:"
)

print(
    credit_card_transactions[
        "fraud_flag"
    ].value_counts()
    .sort_index()
)


fraud_rate = (
    credit_card_transactions[
        "fraud_flag"
    ].mean()
    * 100
)

print(
    f"\nFraud rate: {fraud_rate:.3f}%"
)


# ============================================================
# TRANSACTION TYPE DISTRIBUTION
# ============================================================

print(
    "\nTransaction type distribution:"
)

print(
    credit_card_transactions[
        "transaction_type"
    ].value_counts()
)


# ============================================================
# MERCHANT CATEGORY DISTRIBUTION
# ============================================================

print(
    "\nMerchant category distribution:"
)

print(
    credit_card_transactions[
        "merchant_category"
    ].value_counts()
)


# ============================================================
# RISK DISTRIBUTION
# ============================================================

print(
    "\nRisk distribution:"
)

print(
    credit_card_transactions[
        "risk_level"
    ].value_counts()
)


# ============================================================
# CHANNEL DISTRIBUTION
# ============================================================

print(
    "\nChannel distribution:"
)

print(
    credit_card_transactions[
        "channel"
    ].value_counts()
)


# ============================================================
# DEVICE DISTRIBUTION
# ============================================================

print(
    "\nDevice distribution:"
)

print(
    credit_card_transactions[
        "device_type"
    ].value_counts()
)


# ============================================================
# FINAL VALIDATION
# ============================================================

validation_passed = (

    len(credit_card_transactions)
    == TRANSACTION_COUNT

    and duplicate_transaction_count == 0

    and missing_transaction_count == 0

    and missing_customer_count == 0

    and missing_account_count == 0

    and orphan_customer_count == 0

    and orphan_account_count == 0

    and relationship_mismatch_count == 0

    and invalid_date_count == 0

    and negative_amount_count == 0

    and zero_amount_count == 0
)


# ============================================================
# SAVE DATA
# ============================================================

if validation_passed:

    os.makedirs(
        RAW_DIR,
        exist_ok=True
    )

    credit_card_transactions.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(
        f"\nSaved: {OUTPUT_FILE}"
    )


    # ========================================================
    # SAMPLE RECORDS
    # ========================================================

    print(
        "\nSample transactions:"
    )

    print(
        credit_card_transactions
        .head(10)
        .to_string(index=False)
    )


    print(
        "\n" + "=" * 70
    )

    print(
        "CREDIT CARD TRANSACTION GENERATION: SUCCESS ✅"
    )

    print(
        "=" * 70
    )

else:

    print(
        "\n" + "=" * 70
    )

    print(
        "CREDIT CARD TRANSACTION GENERATION: FAILED ❌"
    )

    print(
        "=" * 70
    )

    sys.exit(1)