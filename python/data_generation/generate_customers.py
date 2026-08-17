import os
import random
import numpy as np
import pandas as pd

# ============================================================
# CUSTOMER 360 FINANCIAL ANALYTICS
# CUSTOMER MASTER DATA GENERATOR
# ============================================================

SEED = 42

random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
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
    "customers.csv"
)

CUSTOMER_COUNT = 100_000


print("=" * 70)
print("       CUSTOMER 360 - CUSTOMER MASTER GENERATION")
print("=" * 70)

print(f"\nGenerating {CUSTOMER_COUNT:,} customers...")


# ============================================================
# CUSTOMER ID
# ============================================================

customer_id = [
    f"CUST{i:06d}"
    for i in range(
        1,
        CUSTOMER_COUNT + 1
    )
]


# ============================================================
# BASIC DEMOGRAPHICS
# ============================================================

gender = np.random.choice(
    ["Male", "Female", "Other"],
    size=CUSTOMER_COUNT,
    p=[0.50, 0.48, 0.02]
)


age = np.clip(
    np.random.normal(
        loc=36,
        scale=11,
        size=CUSTOMER_COUNT
    ),
    18,
    70
).astype(int)


# ============================================================
# LOCATION
# ============================================================

states = [
    "Maharashtra",
    "Karnataka",
    "Delhi",
    "Tamil Nadu",
    "Telangana",
    "Gujarat",
    "West Bengal",
    "Uttar Pradesh",
    "Rajasthan",
    "Kerala",
    "Odisha",
    "Madhya Pradesh",
    "Andhra Pradesh",
    "Punjab",
    "Haryana"
]

state = np.random.choice(
    states,
    size=CUSTOMER_COUNT
)

cities_by_state = {

    "Maharashtra": [
        "Mumbai",
        "Pune",
        "Nagpur"
    ],

    "Karnataka": [
        "Bengaluru",
        "Mysuru",
        "Mangaluru"
    ],

    "Delhi": [
        "New Delhi"
    ],

    "Tamil Nadu": [
        "Chennai",
        "Coimbatore",
        "Madurai"
    ],

    "Telangana": [
        "Hyderabad",
        "Warangal"
    ],

    "Gujarat": [
        "Ahmedabad",
        "Surat",
        "Vadodara"
    ],

    "West Bengal": [
        "Kolkata",
        "Siliguri"
    ],

    "Uttar Pradesh": [
        "Lucknow",
        "Noida",
        "Kanpur"
    ],

    "Rajasthan": [
        "Jaipur",
        "Jodhpur"
    ],

    "Kerala": [
        "Kochi",
        "Thiruvananthapuram"
    ],

    "Odisha": [
        "Bhubaneswar",
        "Cuttack",
        "Rourkela"
    ],

    "Madhya Pradesh": [
        "Bhopal",
        "Indore"
    ],

    "Andhra Pradesh": [
        "Visakhapatnam",
        "Vijayawada"
    ],

    "Punjab": [
        "Ludhiana",
        "Amritsar"
    ],

    "Haryana": [
        "Gurugram",
        "Faridabad"
    ]
}


city = [
    random.choice(
        cities_by_state[s]
    )
    for s in state
]


# ============================================================
# OCCUPATION
# ============================================================

occupations = [
    "Salaried",
    "Self Employed",
    "Business Owner",
    "Student",
    "Freelancer",
    "Professional",
    "Retired",
    "Homemaker"
]

occupation = np.random.choice(
    occupations,
    size=CUSTOMER_COUNT,
    p=[
        0.35,
        0.14,
        0.10,
        0.10,
        0.08,
        0.12,
        0.04,
        0.07
    ]
)


# ============================================================
# MONTHLY INCOME
# ============================================================

income_base = np.random.lognormal(
    mean=np.log(45_000),
    sigma=0.55,
    size=CUSTOMER_COUNT
)

# Occupation-based income adjustment
income_multiplier = np.ones(
    CUSTOMER_COUNT
)

income_multiplier[
    occupation == "Student"
] = 0.35

income_multiplier[
    occupation == "Retired"
] = 0.75

income_multiplier[
    occupation == "Business Owner"
] = 1.65

income_multiplier[
    occupation == "Professional"
] = 1.45

income_multiplier[
    occupation == "Freelancer"
] = 1.15

income_multiplier[
    occupation == "Homemaker"
] = 0.55

monthly_income = (
    income_base *
    income_multiplier
)

monthly_income = np.clip(
    monthly_income,
    12_000,
    500_000
)

monthly_income = np.round(
    monthly_income,
    2
)


# ============================================================
# CREDIT SCORE
# ============================================================

income_score = (
    np.log1p(monthly_income)
    - np.log1p(12_000)
)

income_score = income_score / (
    np.log1p(500_000)
    - np.log1p(12_000)
)

credit_score = (
    560
    + income_score * 210
    + np.random.normal(
        0,
        35,
        CUSTOMER_COUNT
    )
)

credit_score = np.clip(
    credit_score,
    300,
    850
).round().astype(int)


# ============================================================
# CUSTOMER SEGMENT
# ============================================================

customer_segment = np.select(

    [
        monthly_income >= 150_000,

        monthly_income >= 75_000,

        monthly_income >= 35_000
    ],

    [
        "Premium",

        "Affluent",

        "Mass Affluent"
    ],

    default="Mass Market"
)


# ============================================================
# DATE OF BIRTH
# ============================================================

reference_date = pd.Timestamp(
    "2026-08-01"
)

date_of_birth = (
    reference_date
    - pd.to_timedelta(
        age * 365.25,
        unit="D"
    )
    - pd.to_timedelta(
        np.random.randint(
            0,
            365,
            CUSTOMER_COUNT
        ),
        unit="D"
    )
)


# ============================================================
# CUSTOMER JOIN DATE
# ============================================================

join_days = np.random.randint(
    30,
    3650,
    CUSTOMER_COUNT
)

join_date = (
    reference_date
    - pd.to_timedelta(
        join_days,
        unit="D"
    )
)


# ============================================================
# CUSTOMER STATUS
# ============================================================

customer_status = np.random.choice(
    [
        "Active",
        "Inactive",
        "Dormant"
    ],
    size=CUSTOMER_COUNT,
    p=[
        0.82,
        0.12,
        0.06
    ]
)


# ============================================================
# DIGITAL ENGAGEMENT SCORE
# ============================================================

digital_engagement_score = (

    30

    + (
        age <= 40
    ).astype(int) * 20

    + (
        age <= 30
    ).astype(int) * 15

    + (
        customer_segment == "Premium"
    ).astype(int) * 10

    + np.random.normal(
        0,
        10,
        CUSTOMER_COUNT
    )
)

digital_engagement_score = np.clip(
    digital_engagement_score,
    0,
    100
).round(2)


# ============================================================
# RISK SEGMENT
# ============================================================

risk_score = (

    50

    + (
        700 - credit_score
    ) * 0.08

    + (
        digital_engagement_score < 25
    ).astype(int) * 8

    + np.random.normal(
        0,
        7,
        CUSTOMER_COUNT
    )
)

risk_score = np.clip(
    risk_score,
    0,
    100
).round(2)

risk_segment = np.select(

    [
        risk_score >= 70,

        risk_score >= 50,

        risk_score >= 30
    ],

    [
        "High",

        "Medium",

        "Low"
    ],

    default="Very Low"
)


# ============================================================
# BUILD DATAFRAME
# ============================================================

customers = pd.DataFrame({

    "customer_id": customer_id,

    "gender": gender,

    "age": age,

    "date_of_birth": (
        pd.to_datetime(date_of_birth)
        .strftime("%Y-%m-%d")
    ),

    "city": city,

    "state": state,

    "occupation": occupation,

    "monthly_income": monthly_income,

    "credit_score": credit_score,

    "customer_segment": customer_segment,

    "join_date": (
        pd.to_datetime(join_date)
        .strftime("%Y-%m-%d")
    ),

    "customer_status": customer_status,

    "digital_engagement_score":
        digital_engagement_score,

    "risk_score": risk_score,

    "risk_segment": risk_segment
})


# ============================================================
# VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("CUSTOMER MASTER VALIDATION")
print("=" * 70)

print(
    "\nRows:",
    len(customers)
)

print(
    "Columns:",
    len(customers.columns)
)

print(
    "\nDuplicate customer IDs:",
    customers["customer_id"].duplicated().sum()
)

print(
    "Missing customer IDs:",
    customers["customer_id"].isna().sum()
)

print(
    "Duplicate rows:",
    customers.duplicated().sum()
)

print(
    "Missing values:"
)

print(
    customers.isna()
    .sum()
    .sort_values(
        ascending=False
    )
    .head(15)
)


# ============================================================
# RANGE CHECKS
# ============================================================

print(
    "\nCredit score range:",
    customers["credit_score"].min(),
    "-",
    customers["credit_score"].max()
)

print(
    "Income range:",
    customers["monthly_income"].min(),
    "-",
    customers["monthly_income"].max()
)

print(
    "Risk segments:"
)

print(
    customers["risk_segment"]
    .value_counts()
)


print(
    "\nCustomer segments:"
)

print(
    customers["customer_segment"]
    .value_counts()
)


# ============================================================
# SAVE
# ============================================================

customers.to_csv(
    OUTPUT_FILE,
    index=False
)

print(
    "\nSaved:",
    OUTPUT_FILE
)

print("\nSample records:")

print(
    customers.head(10).to_string(
        index=False
    )
)


# ============================================================
# FINAL STATUS
# ============================================================

validation_passed = (

    len(customers) == CUSTOMER_COUNT

    and customers["customer_id"]
    .notna()
    .all()

    and not customers["customer_id"]
    .duplicated()
    .any()

    and not customers.duplicated()
    .any()
)


print(
    "\n" + "=" * 70
)

if validation_passed:

    print(
        "CUSTOMER MASTER GENERATION: SUCCESS ✅"
    )

else:

    print(
        "CUSTOMER MASTER GENERATION: FAILED ❌"
    )

print(
    "=" * 70
)
