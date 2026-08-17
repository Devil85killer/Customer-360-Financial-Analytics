USE Customer360DB;
GO

IF OBJECT_ID('dbo.Customer360', 'V') IS NOT NULL
    DROP VIEW dbo.Customer360;
GO

CREATE VIEW dbo.Customer360
AS
SELECT
    c.customer_id,
    c.gender,
    c.age,
    c.date_of_birth,
    c.city,
    c.state,
    c.occupation,
    c.monthly_income,
    c.credit_score,
    c.customer_segment,
    c.join_date,
    c.customer_status,
    c.digital_engagement_score,
    c.risk_score,
    c.risk_segment,

    -- Bank
    ISNULL(b.bank_transaction_count, 0) AS bank_transaction_count,
    ISNULL(b.bank_total_spending, 0) AS bank_total_spending,
    ISNULL(b.bank_avg_transaction, 0) AS bank_avg_transaction,
    ISNULL(b.bank_fraud_transactions, 0) AS bank_fraud_transactions,
    ISNULL(b.bank_fraud_rate, 0) AS bank_fraud_rate,

    -- UPI
    ISNULL(u.upi_transaction_count, 0) AS upi_transaction_count,
    ISNULL(u.upi_total_spending, 0) AS upi_total_spending,
    ISNULL(u.upi_avg_transaction, 0) AS upi_avg_transaction,
    ISNULL(u.upi_fraud_transactions, 0) AS upi_fraud_transactions,
    ISNULL(u.upi_fraud_rate, 0) AS upi_fraud_rate,

    -- Credit Card
    ISNULL(cc.credit_card_count, 0) AS credit_card_count,
    ISNULL(cc.total_credit_limit, 0) AS total_credit_limit,
    ISNULL(cc.current_credit_balance, 0) AS current_credit_balance,
    ISNULL(cc.avg_utilization_rate, 0) AS avg_utilization_rate,

    ISNULL(ct.credit_card_transaction_count, 0) AS credit_card_transaction_count,
    ISNULL(ct.credit_card_total_spending, 0) AS credit_card_total_spending,
    ISNULL(ct.credit_card_avg_transaction, 0) AS credit_card_avg_transaction,

    -- Overall
    ISNULL(b.bank_transaction_count, 0)
        + ISNULL(u.upi_transaction_count, 0)
        + ISNULL(ct.credit_card_transaction_count, 0)
        AS total_transactions,

    ISNULL(b.bank_total_spending, 0)
        + ISNULL(u.upi_total_spending, 0)
        + ISNULL(ct.credit_card_total_spending, 0)
        AS total_financial_spending,

    ISNULL(b.bank_fraud_transactions, 0)
        + ISNULL(u.upi_fraud_transactions, 0)
        + ISNULL(ct.credit_card_fraud_transactions, 0)
        AS total_fraud_transactions,

    CASE
        WHEN
            ISNULL(b.bank_transaction_count, 0)
            + ISNULL(u.upi_transaction_count, 0)
            + ISNULL(ct.credit_card_transaction_count, 0) > 0
        THEN CAST(
            (
                ISNULL(b.bank_fraud_transactions, 0)
                + ISNULL(u.upi_fraud_transactions, 0)
                + ISNULL(ct.credit_card_fraud_transactions, 0)
            ) * 1.0
            /
            (
                ISNULL(b.bank_transaction_count, 0)
                + ISNULL(u.upi_transaction_count, 0)
                + ISNULL(ct.credit_card_transaction_count, 0)
            )
            AS DECIMAL(10,4)
        )
        ELSE 0
    END AS overall_fraud_rate

FROM dbo.Customers c

LEFT JOIN
(
    SELECT
        customer_id,
        COUNT(*) AS bank_transaction_count,
        SUM(amount) AS bank_total_spending,
        AVG(amount) AS bank_avg_transaction,
        SUM(CASE WHEN fraud_flag = 1 THEN 1 ELSE 0 END)
            AS bank_fraud_transactions,
        CAST(
            SUM(CASE WHEN fraud_flag = 1 THEN 1 ELSE 0 END) * 1.0
            / NULLIF(COUNT(*), 0)
            AS DECIMAL(10,4)
        ) AS bank_fraud_rate
    FROM dbo.BankTransactions
    GROUP BY customer_id
) b
ON c.customer_id = b.customer_id

LEFT JOIN
(
    SELECT
        customer_id,
        COUNT(*) AS upi_transaction_count,
        SUM(amount) AS upi_total_spending,
        AVG(amount) AS upi_avg_transaction,
        SUM(CASE WHEN fraud_flag = 1 THEN 1 ELSE 0 END)
            AS upi_fraud_transactions,
        CAST(
            SUM(CASE WHEN fraud_flag = 1 THEN 1 ELSE 0 END) * 1.0
            / NULLIF(COUNT(*), 0)
            AS DECIMAL(10,4)
        ) AS upi_fraud_rate
    FROM dbo.UPITransactions
    GROUP BY customer_id
) u
ON c.customer_id = u.customer_id

LEFT JOIN
(
    SELECT
        customer_id,
        COUNT(*) AS credit_card_count,
        SUM(credit_limit) AS total_credit_limit,
        SUM(current_balance) AS current_credit_balance,
        AVG(utilization_rate) AS avg_utilization_rate
    FROM dbo.CreditCardAccounts
    GROUP BY customer_id
) cc
ON c.customer_id = cc.customer_id

LEFT JOIN
(
    SELECT
        customer_id,
        COUNT(*) AS credit_card_transaction_count,
        SUM(amount) AS credit_card_total_spending,
        AVG(amount) AS credit_card_avg_transaction,
        SUM(CASE WHEN fraud_flag = 1 THEN 1 ELSE 0 END)
            AS credit_card_fraud_transactions
    FROM dbo.CreditCardTransactions
    GROUP BY customer_id
) ct
ON c.customer_id = ct.customer_id;
GO

PRINT '====================================================';
PRINT 'CUSTOMER 360 VIEW CREATED SUCCESSFULLY';
PRINT '====================================================';

SELECT
    COUNT(*) AS total_customers
FROM dbo.Customer360;
GO