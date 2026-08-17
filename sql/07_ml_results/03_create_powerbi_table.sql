USE Customer360DB;
GO

IF OBJECT_ID('dbo.PowerBI_CreditDashboard', 'U') IS NOT NULL
    DROP TABLE dbo.PowerBI_CreditDashboard;
GO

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

    ml_prediction,
    CAST(ml_probability AS DECIMAL(10,6)) AS ml_probability,
    ml_prediction_status,

    final_credit_decision,
    CAST(final_recommended_credit_limit AS DECIMAL(18,2))
        AS final_recommended_credit_limit

INTO dbo.PowerBI_CreditDashboard
FROM dbo.FinalCreditDecision;
GO

PRINT '====================================================';
PRINT ' POWER BI TABLE CREATED AND LOADED SUCCESSFULLY';
PRINT '====================================================';

SELECT COUNT(*) AS total_customers
FROM dbo.PowerBI_CreditDashboard;
GO