import os
import random
import numpy as np
import pandas as pd

# ============================================================
# CUSTOMER 360 FINANCIAL ANALYTICS
# CREDIT CARD ACCOUNT GENERATOR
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
    "credit_card_accounts.csv"
)

# ============================================================
# SETTINGS
# ============================================================

CUSTOMER_COUNT_EXPECTED = 100_000

print("=" * 70)
print("       CUSTOMER 360 - CREDIT CARD ACCOUNT GENERATION")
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

required_customer_columns = [
    "customer_id",
    "monthly_income",
    "credit_score",
    "customer_segment",
    "customer_status"
]

missing_columns = [
    col
    for col in required_customer_columns
    if col not in customers.columns
]

if missing_columns:
    raise ValueError(
        "Missing columns in customers.csv: "
        + str(missing_columns)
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
# CREDIT CARD OWNERSHIP
# ============================================================
# Not every customer owns a credit card.
# Probability depends on income, credit score and segment.

income = customers[
    "monthly_income"
].astype(float).to_numpy()

credit_score = customers[
    "credit_score"
].astype(float).to_numpy()

customer_segment = customers[
    "customer_segment"
].astype(str).to_numpy()

customer_status = customers[
    "customer_status"
].astype(str).to_numpy()

# Base ownership probability
ownership_probability = np.full(
    len(customers),
    0.35
)

# Income effect
ownership_probability += np.where(
    income >= 150_000,
    0.35,
    np.where(
        income >= 75_000,
        0.20,
        np.where(
            income >= 35_000,
            0.08,
            -0.03
        )
    )
)

# Credit score effect
ownership_probability += np.where(
    credit_score >= 750,
    0.15,
    np.where(
        credit_score >= 700,
        0.08,
        np.where(
            credit_score < 550,
            -0.12,
            0
        )
    )
)

# Premium / affluent customers
ownership_probability += np.where(
    customer_segment == "Premium",
    0.15,
    np.where(
        customer_segment == "Affluent",
        0.08,
        0
    )
)

# Inactive customers have lower chance
ownership_probability -= np.where(
    customer_status == "Inactive",
    0.08,
    np.where(
        customer_status == "Dormant",
        0.15,
        0
    )
)

ownership_probability = np.clip(
    ownership_probability,
    0.05,
    0.95
)

has_credit_card = (
    np.random.random(
        len(customers)
    )
    < ownership_probability
)

cardholder_customers = customers.loc[
    has_credit_card
].copy()

print(
    f"\nCredit card customers: "
    f"{len(cardholder_customers):,}"
)

print(
    f"Credit card ownership rate: "
    f"{len(cardholder_customers) / len(customers) * 100:.2f}%"
)

# ============================================================
# NUMBER OF CARDS PER CUSTOMER
# ============================================================
# Most customers have one card.
# Some higher-value customers have two or more.

number_of_cards = np.ones(
    len(cardholder_customers),
    dtype=int
)

card_income = cardholder_customers[
    "monthly_income"
].to_numpy()

card_segment = cardholder_customers[
    "customer_segment"
].to_numpy()

extra_card_probability = np.where(
    card_segment == "Premium",
    0.40,
    np.where(
        card_segment == "Affluent",
        0.25,
        np.where(
            card_income >= 75_000,
            0.12,
            0.04
        )
    )
)

extra_card = (
    np.random.random(
        len(cardholder_customers)
    )
    < extra_card_probability
)

number_of_cards += extra_card.astype(int)

# Small number can have a third card
third_card_probability = np.where(
    card_segment == "Premium",
    0.12,
    np.where(
        card_segment == "Affluent",
        0.05,
        0.01
    )
)

third_card = (
    np.random.random(
        len(cardholder_customers)
    )
    < third_card_probability
)

number_of_cards += third_card.astype(int)

# ============================================================
# EXPAND CUSTOMERS TO ACCOUNT LEVEL
# ============================================================

expanded_customers = (
    cardholder_customers
    .loc[
        cardholder_customers.index.repeat(
            number_of_cards
        )
    ]
    .reset_index(drop=True)
)

print(
    f"Total credit card accounts: "
    f"{len(expanded_customers):,}"
)

# ============================================================
# ACCOUNT IDS
# ============================================================

account_ids = [
    f"CCACC{i:08d}"
    for i in range(
        1,
        len(expanded_customers) + 1
    )
]

# ============================================================
# CARD NETWORK
# ============================================================

card_network = np.random.choice(
    [
        "Visa",
        "Mastercard",
        "RuPay",
        "Amex"
    ],
    size=len(expanded_customers),
    p=[
        0.44,
        0.37,
        0.16,
        0.03
    ]
)

# ============================================================
# CARD TYPE
# ============================================================

card_type = np.random.choice(
    [
        "Classic",
        "Gold",
        "Platinum",
        "Signature",
        "Infinite"
    ],
    size=len(expanded_customers),
    p=[
        0.36,
        0.28,
        0.22,
        0.10,
        0.04
    ]
)

# ============================================================
# CARD LIMIT
# ============================================================

account_income = expanded_customers[
    "monthly_income"
].to_numpy()

account_credit_score = expanded_customers[
    "credit_score"
].to_numpy()

card_type_multiplier = {
    "Classic": 1.00,
    "Gold": 1.80,
    "Platinum": 2.80,
    "Signature": 4.00,
    "Infinite": 6.00
}

multiplier = np.array([
    card_type_multiplier[x]
    for x in card_type
])

base_limit = (
    account_income
    * np.random.uniform(
        1.5,
        4.0,
        len(expanded_customers)
    )
)

credit_score_factor = np.clip(
    account_credit_score / 650,
    0.70,
    1.35
)

credit_limit = (
    base_limit
    * multiplier
    * credit_score_factor
)

credit_limit = np.clip(
    credit_limit,
    20_000,
    2_000_000
)

credit_limit = np.round(
    credit_limit,
    0
).astype(int)

# ============================================================
# CURRENT BALANCE
# ============================================================

utilization = np.random.beta(
    2.0,
    5.0,
    len(expanded_customers)
)

# Higher risk customers tend to utilize more
risk_score_estimate = (
    800 - account_credit_score
)

utilization += np.clip(
    risk_score_estimate / 2000,
    0,
    0.20
)

utilization = np.clip(
    utilization,
    0.02,
    0.95
)

current_balance = (
    credit_limit
    * utilization
)

current_balance = np.round(
    current_balance,
    2
)

# ============================================================
# AVAILABLE CREDIT
# ============================================================

available_credit = (
    credit_limit
    - current_balance
)

available_credit = np.maximum(
    available_credit,
    0
)

available_credit = np.round(
    available_credit,
    2
)

# ============================================================
# CARD OPEN DATE
# ============================================================

reference_date = pd.Timestamp(
    "2026-08-15"
)

open_days = np.random.randint(
    30,
    3650,
    len(expanded_customers)
)

card_open_date = (
    reference_date
    - pd.to_timedelta(
        open_days,
        unit="D"
    )
)

# ============================================================
# CARD STATUS
# ============================================================

account_status = np.random.choice(
    [
        "Active",
        "Blocked",
        "Closed"
    ],
    size=len(expanded_customers),
    p=[
        0.93,
        0.04,
        0.03
    ]
)

# Credit score / risk adjustments
high_risk_mask = (
    account_credit_score < 520
)

blocked_probability = (
    high_risk_mask * 0.10
)

blocked_random = (
    np.random.random(
        len(expanded_customers)
    )
    < blocked_probability
)

account_status[
    blocked_random
] = "Blocked"

# ============================================================
# BILLING DAY
# ============================================================

billing_day = np.random.randint(
    1,
    29,
    len(expanded_customers)
)

# ============================================================
# MINIMUM PAYMENT
# ============================================================

minimum_payment = np.maximum(
    current_balance * 0.05,
    500
)

minimum_payment = np.round(
    minimum_payment,
    2
)

# ============================================================
# INTEREST RATE
# ============================================================

annual_interest_rate = np.random.uniform(
    24,
    48,
    len(expanded_customers)
)

# Better customers get slightly lower rate
annual_interest_rate -= np.where(
    account_credit_score >= 750,
    4,
    np.where(
        account_credit_score >= 700,
        2,
        0
    )
)

annual_interest_rate = np.clip(
    annual_interest_rate,
    18,
    50
)

annual_interest_rate = np.round(
    annual_interest_rate,
    2
)

# ============================================================
# REWARDS
# ============================================================

reward_points = np.random.randint(
    0,
    150_000,
    len(expanded_customers)
)

# ============================================================
# OVERDUE FLAG
# ============================================================

overdue_probability = (
    0.025
    + (utilization > 0.80) * 0.08
    + (account_credit_score < 600) * 0.05
)

overdue_flag = (
    np.random.random(
        len(expanded_customers)
    )
    < overdue_probability
).astype(int)

# ============================================================
# BUILD ACCOUNT DATAFRAME
# ============================================================

credit_card_accounts = pd.DataFrame({

    "credit_card_account_id":
        account_ids,

    "customer_id":
        expanded_customers[
            "customer_id"
        ].to_numpy(),

    "card_network":
        card_network,

    "card_type":
        card_type,

    "credit_limit":
        credit_limit,

    "current_balance":
        current_balance,

    "available_credit":
        available_credit,

    "utilization_rate":
        np.round(
            current_balance /
            credit_limit,
            4
        ),

    "card_open_date":
        pd.to_datetime(
            card_open_date
        ).strftime(
            "%Y-%m-%d"
        ),

    "account_status":
        account_status,

    "billing_day":
        billing_day,

    "minimum_payment":
        minimum_payment,

    "annual_interest_rate":
        annual_interest_rate,

    "reward_points":
        reward_points,

    "overdue_flag":
        overdue_flag
})

# ============================================================
# VALIDATION
# ============================================================

print(
    "\n" + "=" * 70
)

print(
    "CREDIT CARD ACCOUNT VALIDATION"
)

print(
    "=" * 70
)

print(
    "\nAccounts:",
    len(credit_card_accounts)
)

print(
    "Columns:",
    len(credit_card_accounts.columns)
)

print(
    "\nDuplicate account IDs:",
    credit_card_accounts[
        "credit_card_account_id"
    ].duplicated().sum()
)

print(
    "Missing account IDs:",
    credit_card_accounts[
        "credit_card_account_id"
    ].isna().sum()
)

print(
    "Missing customer IDs:",
    credit_card_accounts[
        "customer_id"
    ].isna().sum()
)

# ============================================================
# ORPHAN CUSTOMER CHECK
# ============================================================

valid_customer_ids = set(
    customers[
        "customer_id"
    ]
)

orphan_customers = (
    ~credit_card_accounts[
        "customer_id"
    ].isin(
        valid_customer_ids
    )
).sum()

print(
    "Orphan customer IDs:",
    orphan_customers
)

# ============================================================
# ACCOUNT DISTRIBUTION
# ============================================================

print(
    "\nCard network distribution:"
)

print(
    credit_card_accounts[
        "card_network"
    ].value_counts()
)

print(
    "\nCard type distribution:"
)

print(
    credit_card_accounts[
        "card_type"
    ].value_counts()
)

print(
    "\nAccount status:"
)

print(
    credit_card_accounts[
        "account_status"
    ].value_counts()
)

print(
    "\nAverage credit limit:",
    round(
        credit_card_accounts[
            "credit_limit"
        ].mean(),
        2
    )
)

print(
    "Average utilization:",
    round(
        credit_card_accounts[
            "utilization_rate"
        ].mean() * 100,
        2
    ),
    "%"
)

# ============================================================
# SAVE
# ============================================================

credit_card_accounts.to_csv(
    OUTPUT_FILE,
    index=False
)

print(
    "\nSaved:",
    OUTPUT_FILE
)

print(
    "\nSample accounts:"
)

print(
    credit_card_accounts
    .head(10)
    .to_string(
        index=False
    )
)

# ============================================================
# FINAL VALIDATION
# ============================================================

validation_passed = (

    len(credit_card_accounts) > 0

    and

    credit_card_accounts[
        "credit_card_account_id"
    ].notna().all()

    and

    not credit_card_accounts[
        "credit_card_account_id"
    ].duplicated().any()

    and

    credit_card_accounts[
        "customer_id"
    ].notna().all()

    and

    orphan_customers == 0
)

print(
    "\n" + "=" * 70
)

if validation_passed:

    print(
        "CREDIT CARD ACCOUNT GENERATION: SUCCESS ✅"
    )

else:

    print(
        "CREDIT CARD ACCOUNT GENERATION: FAILED ❌"
    )

print(
    "=" * 70
)