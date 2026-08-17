USE Customer360DB;
GO

SET NOCOUNT ON;

PRINT '====================================================';
PRINT 'CUSTOMER 360 - CREDIT ELIGIBILITY ANALYSIS';
PRINT '====================================================';

-------------------------------------------------------
-- 1. DROP EXISTING TABLE
-------------------------------------------------------
IF OBJECT_ID('dbo.CustomerCreditEligibility', 'U') IS NOT NULL
    DROP TABLE dbo.CustomerCreditEligibility;
GO

-------------------------------------------------------
-- 2. CREATE CREDIT ELIGIBILITY TABLE
-------------------------------------------------------
CREATE TABLE dbo.CustomerCreditEligibility
(
    customer_id VARCHAR(20) NOT NULL,
    monthly_income DECIMAL(18,2),
    credit_score INT,
    risk_score DECIMAL(10,2),
    risk_segment VARCHAR(30),

    bank_transaction_count INT,
    bank_total_spending DECIMAL(18,2),
    bank_fraud_transactions INT,
    bank_fraud_rate DECIMAL(10,4),

    upi_transaction_count INT,
    upi_total_spending DECIMAL(18,2),
    upi_fraud_transactions INT,
    upi_fraud_rate DECIMAL(10,4),

    total_transactions INT,
    total_financial_spending DECIMAL(18,2),
    total_fraud_transactions INT,
    overall_fraud_rate DECIMAL(10,4),

    credit_card_count INT,
    total_credit_limit DECIMAL(18,2),
    current_credit_balance DECIMAL(18,2),
    avg_utilization_rate DECIMAL(10,4),

    eligibility_score INT,
    eligibility_status VARCHAR(30),
    credit_risk_category VARCHAR(30),
    recommended_credit_limit DECIMAL(18,2),
    eligibility_reason VARCHAR(500)
);
GO

-------------------------------------------------------
-- 3. INSERT ELIGIBILITY DATA
-------------------------------------------------------
INSERT INTO dbo.CustomerCreditEligibility
(
    customer_id,
    monthly_income,
    credit_score,
    risk_score,
    risk_segment,

    bank_transaction_count,
    bank_total_spending,
    bank_fraud_transactions,
    bank_fraud_rate,

    upi_transaction_count,
    upi_total_spending,
    upi_fraud_transactions,
    upi_fraud_rate,

    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate,

    credit_card_count,
    total_credit_limit,
    current_credit_balance,
    avg_utilization_rate,

    eligibility_score,
    eligibility_status,
    credit_risk_category,
    recommended_credit_limit,
    eligibility_reason
)

SELECT
    customer_id,
    monthly_income,
    credit_score,
    risk_score,
    risk_segment,

    bank_transaction_count,
    bank_total_spending,
    bank_fraud_transactions,
    bank_fraud_rate,

    upi_transaction_count,
    upi_total_spending,
    upi_fraud_transactions,
    upi_fraud_rate,

    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate,

    credit_card_count,
    total_credit_limit,
    current_credit_balance,
    avg_utilization_rate,

    ---------------------------------------------------
    -- ELIGIBILITY SCORE
    ---------------------------------------------------
    (
        CASE
            WHEN credit_score >= 750 THEN 30
            WHEN credit_score >= 700 THEN 25
            WHEN credit_score >= 650 THEN 20
            WHEN credit_score >= 600 THEN 12
            ELSE 5
        END

        +

        CASE
            WHEN monthly_income >= 100000 THEN 25
            WHEN monthly_income >= 75000 THEN 20
            WHEN monthly_income >= 50000 THEN 15
            WHEN monthly_income >= 30000 THEN 10
            ELSE 5
        END

        +

        CASE
            WHEN risk_segment = 'Very Low' THEN 20
            WHEN risk_segment = 'Low' THEN 15
            WHEN risk_segment = 'Medium' THEN 8
            ELSE 0
        END

        +

        CASE
            WHEN overall_fraud_rate = 0 THEN 15
            WHEN overall_fraud_rate <= 0.02 THEN 12
            WHEN overall_fraud_rate <= 0.05 THEN 7
            ELSE 0
        END

        +

        CASE
            WHEN total_transactions >= 50 THEN 10
            WHEN total_transactions >= 25 THEN 7
            WHEN total_transactions >= 10 THEN 4
            ELSE 2
        END
    ) AS eligibility_score,

    ---------------------------------------------------
    -- ELIGIBILITY STATUS
    ---------------------------------------------------
    CASE
        WHEN
            credit_score >= 650
            AND monthly_income >= 30000
            AND risk_segment IN ('Very Low','Low','Medium')
            AND overall_fraud_rate <= 0.05
            AND total_transactions >= 10
        THEN 'Eligible'

        WHEN
            credit_score >= 600
            AND monthly_income >= 25000
            AND overall_fraud_rate <= 0.10
        THEN 'Review Required'

        ELSE 'Not Eligible'
    END AS eligibility_status,

    ---------------------------------------------------
    -- CREDIT RISK CATEGORY
    ---------------------------------------------------
    CASE
        WHEN
            credit_score >= 750
            AND risk_segment IN ('Very Low','Low')
            AND overall_fraud_rate <= 0.02
        THEN 'Low Risk'

        WHEN
            credit_score >= 650
            AND risk_segment IN ('Low','Medium')
            AND overall_fraud_rate <= 0.05
        THEN 'Medium Risk'

        ELSE 'High Risk'
    END AS credit_risk_category,

    ---------------------------------------------------
    -- RECOMMENDED CREDIT LIMIT
    ---------------------------------------------------
    CAST(
        CASE

            WHEN
                credit_score >= 750
                AND monthly_income >= 100000
                AND risk_segment IN ('Very Low','Low')
                AND overall_fraud_rate <= 0.02
            THEN monthly_income * 3.00

            WHEN
                credit_score >= 700
                AND monthly_income >= 75000
                AND risk_segment IN ('Very Low','Low','Medium')
                AND overall_fraud_rate <= 0.05
            THEN monthly_income * 2.50

            WHEN
                credit_score >= 650
                AND monthly_income >= 50000
                AND overall_fraud_rate <= 0.05
            THEN monthly_income * 2.00

            WHEN
                credit_score >= 600
                AND monthly_income >= 30000
                AND overall_fraud_rate <= 0.10
            THEN monthly_income * 1.25

            ELSE 0
        END
        AS DECIMAL(18,2)
    ) AS recommended_credit_limit,

    ---------------------------------------------------
    -- ELIGIBILITY REASON
    ---------------------------------------------------
    CASE

        WHEN
            credit_score >= 750
            AND monthly_income >= 100000
            AND risk_segment IN ('Very Low','Low')
            AND overall_fraud_rate <= 0.02
        THEN 'Excellent credit score, strong income, low risk and low fraud activity'

        WHEN
            credit_score >= 700
            AND monthly_income >= 75000
            AND risk_segment IN ('Very Low','Low','Medium')
            AND overall_fraud_rate <= 0.05
        THEN 'Good credit score, sufficient income and acceptable transaction risk'

        WHEN
            credit_score >= 650
            AND monthly_income >= 30000
            AND overall_fraud_rate <= 0.05
        THEN 'Acceptable credit profile with sufficient income and manageable fraud risk'

        WHEN
            credit_score < 600
        THEN 'Low credit score'

        WHEN
            monthly_income < 30000
        THEN 'Insufficient monthly income'

        WHEN
            overall_fraud_rate > 0.10
        THEN 'High transaction fraud rate'

        WHEN
            risk_segment = 'High'
        THEN 'High customer risk'

        ELSE 'Customer requires additional credit assessment'
    END AS eligibility_reason

FROM dbo.Customer360;
GO

-------------------------------------------------------
-- 4. VALIDATION
-------------------------------------------------------
PRINT '====================================================';
PRINT 'CREDIT ELIGIBILITY VALIDATION';
PRINT '====================================================';

SELECT
    COUNT(*) AS total_customers
FROM dbo.CustomerCreditEligibility;

-------------------------------------------------------
-- 5. ELIGIBILITY DISTRIBUTION
-------------------------------------------------------
PRINT '====================================================';
PRINT 'ELIGIBILITY DISTRIBUTION';
PRINT '====================================================';

SELECT
    eligibility_status,
    COUNT(*) AS customer_count,
    CAST(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER()
        AS DECIMAL(10,2)
    ) AS percentage_of_customers
FROM dbo.CustomerCreditEligibility
GROUP BY eligibility_status
ORDER BY customer_count DESC;

-------------------------------------------------------
-- 6. CREDIT RISK DISTRIBUTION
-------------------------------------------------------
PRINT '====================================================';
PRINT 'CREDIT RISK DISTRIBUTION';
PRINT '====================================================';

SELECT
    credit_risk_category,
    COUNT(*) AS customer_count
FROM dbo.CustomerCreditEligibility
GROUP BY credit_risk_category
ORDER BY customer_count DESC;

-------------------------------------------------------
-- 7. TOP ELIGIBLE CUSTOMERS
-------------------------------------------------------
PRINT '====================================================';
PRINT 'TOP ELIGIBLE CUSTOMERS';
PRINT '====================================================';

SELECT TOP 20
    customer_id,
    monthly_income,
    credit_score,
    risk_segment,
    total_transactions,
    total_financial_spending,
    total_fraud_transactions,
    overall_fraud_rate,
    eligibility_score,
    eligibility_status,
    credit_risk_category,
    recommended_credit_limit
FROM dbo.CustomerCreditEligibility
WHERE eligibility_status = 'Eligible'
ORDER BY eligibility_score DESC,
         monthly_income DESC;

-------------------------------------------------------
-- 8. HIGH-RISK CUSTOMERS
-------------------------------------------------------
PRINT '====================================================';
PRINT 'HIGH-RISK CUSTOMERS';
PRINT '====================================================';

SELECT TOP 20
    customer_id,
    monthly_income,
    credit_score,
    risk_segment,
    total_transactions,
    total_fraud_transactions,
    overall_fraud_rate,
    eligibility_score,
    eligibility_status,
    credit_risk_category,
    eligibility_reason
FROM dbo.CustomerCreditEligibility
WHERE eligibility_status = 'Not Eligible'
ORDER BY eligibility_score ASC;

-------------------------------------------------------
-- 9. ELIGIBLE CUSTOMERS BY RISK SEGMENT
-------------------------------------------------------
PRINT '====================================================';
PRINT 'ELIGIBLE CUSTOMERS BY RISK SEGMENT';
PRINT '====================================================';

SELECT
    risk_segment,
    COUNT(*) AS eligible_customers,
    AVG(monthly_income) AS average_income,
    AVG(credit_score) AS average_credit_score,
    AVG(eligibility_score) AS average_eligibility_score,
    SUM(recommended_credit_limit) AS total_recommended_credit
FROM dbo.CustomerCreditEligibility
WHERE eligibility_status = 'Eligible'
GROUP BY risk_segment
ORDER BY eligible_customers DESC;

-------------------------------------------------------
-- 10. FINAL SUMMARY
-------------------------------------------------------
PRINT '====================================================';
PRINT 'CREDIT ELIGIBILITY ANALYSIS COMPLETED SUCCESSFULLY';
PRINT '====================================================';

SELECT
    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN eligibility_status = 'Eligible'
            THEN 1 ELSE 0
        END
    ) AS eligible_customers,

    SUM(
        CASE
            WHEN eligibility_status = 'Review Required'
            THEN 1 ELSE 0
        END
    ) AS review_required_customers,

    SUM(
        CASE
            WHEN eligibility_status = 'Not Eligible'
            THEN 1 ELSE 0
        END
    ) AS not_eligible_customers,

    SUM(recommended_credit_limit) AS total_recommended_credit
FROM dbo.CustomerCreditEligibility;
GO