# 🏦 Customer 360 – Financial Analytics

## 📌 Project Overview

**Customer 360 – Financial Analytics** is an end-to-end financial analytics and credit risk project built using **SQL Server, Python, Machine Learning, and Power BI**.

The project provides a complete 360° view of **100,000 customers** by combining customer income, credit score, banking transactions, UPI transactions, credit card activity, fraud behaviour, and credit risk indicators.

The final solution uses Machine Learning and business rules to generate **credit risk predictions, final credit decisions, and recommended credit limits**, which are presented through an interactive Power BI dashboard.

---

## 📊 Power BI Dashboard

<p align="center">
  <img src="images/customer360_dashboard.png" alt="Customer 360 Financial Analytics Dashboard" width="950">
</p>


### Dashboard KPIs

* 👥 **Total Customers:** 100,000
* 🟢 **Eligible Customers:** 6,365
* 🟡 **Review Required:** 27,316
* 🔴 **Not Eligible:** 66,319
* 💰 **Recommended Credit:** ₹3.34B
* 📈 **Eligibility Rate:** 6.37%

---

## 🎯 Business Objectives

The main objectives of this project are:

* Build a complete Customer 360 view
* Analyse customer financial behaviour
* Analyse banking and UPI transactions
* Identify fraud risk
* Analyse customer credit profiles
* Predict credit risk using Machine Learning
* Generate ML risk probabilities
* Combine ML predictions with business rules
* Generate final credit decisions
* Recommend suitable credit limits
* Create an executive Power BI dashboard

---

## 🛠️ Technology Stack

* **SQL Server** – Database, transformation and analytics
* **Python** – Data processing and Machine Learning
* **Pandas** – Data manipulation
* **NumPy** – Numerical processing
* **Scikit-learn** – Machine Learning
* **Random Forest** – Credit risk classification
* **Power BI** – Dashboard and visualization
* **DAX** – KPI and business calculations
* **SQLCMD** – SQL automation
* **GitHub** – Version control

---

# 🔄 End-to-End Workflow

```text
Financial Data
      ↓
SQL Server
      ↓
Data Cleaning & Validation
      ↓
Customer 360 Feature Engineering
      ↓
Fraud & Financial Analysis
      ↓
Machine Learning Model
      ↓
ML Risk Probability
      ↓
Final Credit Decision
      ↓
Recommended Credit Limit
      ↓
Power BI Dashboard
```

---

# 🗄️ Data Analysis

The project combines customer-level information from multiple financial areas.

### Customer Information

* Customer ID
* Monthly income
* Credit score
* Risk score
* Risk segment

### Banking Transactions

* Transaction count
* Total spending
* Average transaction amount
* Fraud transactions
* Fraud rate

### UPI Transactions

* Transaction count
* Total spending
* Average transaction amount
* Fraud transactions
* Fraud rate

### Credit Card Information

* Credit card count
* Total credit limit
* Current credit balance
* Credit utilization rate

---

# 🧹 Data Quality & SQL Analysis

SQL Server was used to perform:

* Data loading
* Data validation
* Duplicate checks
* Missing-value checks
* Customer-level aggregation
* Fraud analysis
* Spending analysis
* Risk segmentation
* Credit eligibility analysis
* ML prediction storage
* Final credit decision generation

The final analytical dataset contains **100,000 customer records**.

---

# 🤖 Machine Learning

## Credit Risk Prediction

A **Random Forest Classifier** was used to classify customers into:

* **Lower Risk**
* **Higher Risk**

The model uses financial and behavioural features such as:

* Credit score
* Monthly income
* Risk score
* Bank spending
* UPI spending
* Transaction counts
* Fraud transactions
* Fraud rates
* Credit utilization
* Credit limits
* Financial activity

---

# 📈 Model Performance

The model was evaluated using an **80/20 train-test split**.

| Metric    |       Score |
| --------- | ----------: |
| Accuracy  |  **99.95%** |
| Precision |  **99.85%** |
| Recall    | **100.00%** |
| F1 Score  |  **99.92%** |
| ROC-AUC   |    **1.00** |

### Confusion Matrix

```text
                  Predicted
                Higher   Lower

Actual Higher    13541     10
Actual Lower         0   6449
```

> The unusually high performance should be interpreted carefully. For a production credit-risk system, independent target construction, leakage testing, temporal validation, and out-of-time testing would be required.

---

# 💳 Final Credit Decision

ML predictions were combined with customer financial and risk indicators to generate the final credit decision.

### 🟢 Eligible

Customers who satisfy the required credit and risk conditions.

### 🟡 Review Required

Customers who require additional manual assessment.

### 🔴 Not Eligible

Customers who do not satisfy the required credit and risk conditions.

---

# 📊 Final Decision Results

| Final Decision     |   Customers | Percentage |
| ------------------ | ----------: | ---------: |
| 🟢 Eligible        |       6,365 |      6.37% |
| 🟡 Review Required |      27,316 |     27.32% |
| 🔴 Not Eligible    |      66,319 |     66.32% |
| **Total**          | **100,000** |   **100%** |

---

# 💰 Credit Limit Recommendation

The project calculates a recommended credit limit based on customer financial characteristics and final credit eligibility.

### Total Recommended Credit Exposure

# **₹3.34 Billion**

This helps financial institutions estimate potential credit exposure before approving customers.

---

# 📊 Power BI Dashboard Analysis

The dashboard provides an executive view of customer credit risk.

### Key Visualizations

**Recommended Credit by Final Decision**

Shows recommended credit exposure for Eligible, Review Required and Not Eligible customers.

**Customer Distribution by Risk Segment & Decision**

Shows how customer risk segments are distributed across final credit decisions.

**Customer Distribution by Credit Score Band**

Shows customers across different credit score ranges.

**Top Eligible Customers**

Displays:

* Customer ID
* Monthly Income
* Credit Score
* Risk Segment
* ML Probability
* Final Credit Decision
* Recommended Credit Limit

**Customer Distribution by Risk Segment**

Shows Low, Medium, High and Very Low risk customers.

**Customer Distribution by Final Credit Decision**

Displays the overall Eligible, Review Required and Not Eligible distribution.

**Risk Profile by Income & Fraud Rate**

Compares customer income with fraud risk.

**Fraud Risk vs Monthly Income**

Uses transaction activity, fraud rate and income to identify customer risk patterns.

---

# 📐 Power BI KPIs

The dashboard contains the following key measures:

* Total Customers
* Eligible Customers
* Review Required
* Not Eligible
* Total Recommended Credit
* Eligibility %

### Eligibility Rate

The final eligibility rate is:

**6.37%**

---

# 💡 Business Insights

This solution helps financial teams answer:

* Which customers are eligible for credit?
* Which customers require manual review?
* Which customers should not receive credit?
* Which customers have higher fraud exposure?
* Which risk segment contains the most customers?
* What is the total recommended credit exposure?
* How does income relate to fraud risk?
* How does credit score affect credit eligibility?
* Which customers have the strongest ML risk probability?

---

# 🚀 Business Value

The project provides a centralized analytical solution for:

* **Credit Risk Assessment**
* **Fraud Risk Analysis**
* **Customer Segmentation**
* **Credit Limit Recommendation**
* **ML-Based Decision Support**
* **Customer 360 Analytics**
* **Executive Reporting**

Instead of analysing banking, UPI, credit card, fraud and customer information separately, the solution combines them into a single **Customer 360 financial risk view**.

---

# 📌 Key Results

```text
Total Customers            : 100,000

Eligible Customers          : 6,365
Review Required             : 27,316
Not Eligible                : 66,319

Eligibility Rate            : 6.37%

Recommended Credit Exposure : ₹3.34B

ML Model                    : Random Forest
Test Accuracy               : 99.95%
Test Precision              : 99.85%
Test Recall                 : 100.00%
Test F1 Score               : 99.92%
ROC-AUC                     : 1.00
```

---

# 🧠 Skills Demonstrated

### SQL

* SQL Server
* Joins
* Aggregations
* CTEs
* Data Validation
* Customer Analytics
* Fraud Analytics

### Python & Machine Learning

* Pandas
* NumPy
* Scikit-learn
* Feature Engineering
* Random Forest
* Classification
* Model Evaluation
* Probability Prediction

### Power BI

* Data Modeling
* DAX
* KPI Cards
* Slicers
* Scatter Charts
* Donut Charts
* Bar Charts
* Customer-level Tables
* Interactive Dashboard Design

---

# 🏁 Conclusion

**Customer 360 – Financial Analytics** demonstrates a complete end-to-end analytics workflow from financial data processing to Machine Learning and business intelligence.

The project combines **SQL Server + Python + Machine Learning + Power BI** to provide customer-level financial insights, fraud risk analysis, credit risk prediction, final credit decisions and recommended credit limits.

### End-to-End Solution

**SQL Server → Customer 360 → Financial & Fraud Analytics → Machine Learning → Credit Decision → Power BI**

---

## 👤 Author

**JOGESH SAHU**

**Data Analytics | SQL | Python | Machine Learning | Power BI**

---

## ⚠️ Disclaimer

This project is created for **learning, analytics and portfolio demonstration purposes**. The datasets and credit decisions should not be considered financial advice or a production lending decision system.
