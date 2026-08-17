USE Customer360DB;
GO

PRINT '====================================================';
PRINT ' CUSTOMER 360 - ML V2 RESULTS TABLE';
PRINT '====================================================';
GO

/* Drop old V2 table if it already exists */
IF OBJECT_ID('dbo.CustomerCreditRiskML', 'U') IS NOT NULL
    DROP TABLE dbo.CustomerCreditRiskML;
GO

/* Create ML V2 results table */
CREATE TABLE dbo.CustomerCreditRiskML
(
    customer_id VARCHAR(50) NOT NULL,

    monthly_income DECIMAL(18,2),
    credit_score INT,
    risk_score DECIMAL(10,2),
    risk_segment VARCHAR(50),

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

    ml_prediction INT,
    ml_probability DECIMAL(10,6),
    ml_prediction_status VARCHAR(30),

    created_at DATETIME DEFAULT GETDATE(),

    CONSTRAINT PK_CustomerCreditRiskML
        PRIMARY KEY (customer_id)
);
GO

PRINT 'ML V2 RESULTS TABLE CREATED SUCCESSFULLY';
GO


/* Validation */
SELECT COUNT(*) AS total_customers
FROM dbo.CustomerCreditRiskML;
GO


/* Check table structure */
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'CustomerCreditRiskML'
ORDER BY ORDINAL_POSITION;
GO

PRINT '====================================================';
PRINT ' ML V2 RESULTS TABLE READY FOR PYTHON LOADING';
PRINT '====================================================';
GO