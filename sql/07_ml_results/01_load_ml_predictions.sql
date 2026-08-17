USE Customer360DB;
GO

PRINT '====================================================';
PRINT 'CUSTOMER 360 - ML PREDICTION RESULTS';
PRINT '====================================================';

IF OBJECT_ID('dbo.CustomerCreditEligibilityML', 'U') IS NOT NULL
    DROP TABLE dbo.CustomerCreditEligibilityML;
GO

CREATE TABLE dbo.CustomerCreditEligibilityML
(
    customer_id VARCHAR(50) NOT NULL,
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

    eligibility_status VARCHAR(30),
    ml_prediction INT,
    ml_probability DECIMAL(10,6),
    ml_prediction_status VARCHAR(30)
);
GO

PRINT 'ML RESULTS TABLE CREATED';
GO

BULK INSERT dbo.CustomerCreditEligibilityML
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\outputs\ml\credit_eligibility_ml_predictions.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK
);
GO

PRINT 'ML PREDICTIONS LOADED SUCCESSFULLY';
GO

PRINT '====================================================';
PRINT 'ML RESULT VALIDATION';
PRINT '====================================================';

SELECT COUNT(*) AS total_customers
FROM dbo.CustomerCreditEligibilityML;

SELECT
    ml_prediction_status,
    COUNT(*) AS customer_count,
    CAST(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dbo.CustomerCreditEligibilityML)
        AS DECIMAL(10,2)
    ) AS percentage_of_customers
FROM dbo.CustomerCreditEligibilityML
GROUP BY ml_prediction_status
ORDER BY customer_count DESC;

PRINT '====================================================';
PRINT 'TOP ML ELIGIBLE CUSTOMERS';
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
    ml_probability,
    ml_prediction_status
FROM dbo.CustomerCreditEligibilityML
WHERE ml_prediction_status = 'Eligible'
ORDER BY ml_probability DESC;

PRINT '====================================================';
PRINT 'ML RESULTS COMPLETED SUCCESSFULLY';
PRINT '====================================================';
GO