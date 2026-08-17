USE Customer360DB;
GO

PRINT '====================================================';
PRINT ' CUSTOMER 360 - FINAL CREDIT DECISION';
PRINT '====================================================';

IF OBJECT_ID('dbo.FinalCreditDecision', 'U') IS NOT NULL
    DROP TABLE dbo.FinalCreditDecision;
GO

WITH FinalDecision AS
(
    SELECT
        e.customer_id,
        e.monthly_income,
        e.credit_score,
        e.risk_score,
        e.risk_segment,

        e.bank_transaction_count,
        e.bank_total_spending,
        e.bank_fraud_transactions,
        e.bank_fraud_rate,

        e.upi_transaction_count,
        e.upi_total_spending,
        e.upi_fraud_transactions,
        e.upi_fraud_rate,

        e.total_transactions,
        e.total_financial_spending,
        e.total_fraud_transactions,
        e.overall_fraud_rate,

        e.credit_card_count,
        e.total_credit_limit,
        e.current_credit_balance,
        e.avg_utilization_rate,

        ml.ml_prediction,
        ml.ml_probability,
        ml.ml_prediction_status,

        e.eligibility_score,
        e.eligibility_status,
        e.credit_risk_category,
        e.recommended_credit_limit AS sql_recommended_credit_limit,

        CASE
            WHEN ml.ml_prediction_status = 'Higher Risk'
                 AND e.overall_fraud_rate >= 0.05
                THEN 'Not Eligible'

            WHEN ml.ml_prediction_status = 'Higher Risk'
                 AND e.credit_score < 650
                THEN 'Not Eligible'

            WHEN ml.ml_prediction_status = 'Higher Risk'
                THEN 'Review Required'

            WHEN ml.ml_prediction_status = 'Lower Risk'
                 AND e.credit_score >= 700
                 AND e.monthly_income >= 50000
                 AND e.overall_fraud_rate < 0.03
                THEN 'Eligible'

            WHEN ml.ml_prediction_status = 'Lower Risk'
                 AND e.credit_score >= 650
                 AND e.monthly_income >= 30000
                THEN 'Review Required'

            ELSE 'Not Eligible'
        END AS final_credit_decision

    FROM dbo.CustomerCreditEligibility e
    INNER JOIN dbo.CustomerCreditEligibilityMLV2 ml
        ON e.customer_id = ml.customer_id
)
SELECT
    *,
    
    CASE
        WHEN final_credit_decision = 'Eligible'
            THEN
                CASE
                    WHEN ml_probability >= 0.95
                        THEN sql_recommended_credit_limit
                    WHEN ml_probability >= 0.80
                        THEN sql_recommended_credit_limit * 0.80
                    ELSE sql_recommended_credit_limit * 0.60
                END

        WHEN final_credit_decision = 'Review Required'
            THEN sql_recommended_credit_limit * 0.40

        ELSE 0
    END AS final_recommended_credit_limit,

    GETDATE() AS decision_date

INTO dbo.FinalCreditDecision
FROM FinalDecision;
GO

PRINT 'FINAL CREDIT DECISION TABLE CREATED SUCCESSFULLY';
PRINT '====================================================';
PRINT 'FINAL DECISION DISTRIBUTION';
PRINT '====================================================';

SELECT
    final_credit_decision,
    COUNT(*) AS customer_count,
    CAST(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dbo.FinalCreditDecision)
        AS DECIMAL(10,2)
    ) AS percentage_of_customers
FROM dbo.FinalCreditDecision
GROUP BY final_credit_decision
ORDER BY customer_count DESC;
GO

PRINT '====================================================';
PRINT 'ELIGIBLE CUSTOMERS';
PRINT '====================================================';

SELECT TOP 20
    customer_id,
    monthly_income,
    credit_score,
    risk_segment,
    ml_prediction_status,
    ml_probability,
    overall_fraud_rate,
    final_credit_decision,
    final_recommended_credit_limit
FROM dbo.FinalCreditDecision
WHERE final_credit_decision = 'Eligible'
ORDER BY
    ml_probability DESC,
    credit_score DESC,
    monthly_income DESC;
GO

PRINT '====================================================';
PRINT 'FINAL CREDIT DECISION SUMMARY';
PRINT '====================================================';

SELECT
    COUNT(*) AS total_customers,

    SUM(CASE
        WHEN final_credit_decision = 'Eligible'
        THEN 1 ELSE 0
    END) AS eligible_customers,

    SUM(CASE
        WHEN final_credit_decision = 'Review Required'
        THEN 1 ELSE 0
    END) AS review_required_customers,

    SUM(CASE
        WHEN final_credit_decision = 'Not Eligible'
        THEN 1 ELSE 0
    END) AS not_eligible_customers,

    CAST(SUM(final_recommended_credit_limit) AS DECIMAL(18,2))
        AS total_recommended_credit

FROM dbo.FinalCreditDecision;
GO

PRINT '====================================================';
PRINT ' FINAL CREDIT DECISION COMPLETED SUCCESSFULLY';
PRINT '====================================================';
GO