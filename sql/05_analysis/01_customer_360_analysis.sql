USE Customer360DB;
GO

PRINT '====================================================';
PRINT 'CUSTOMER 360 - BUSINESS ANALYSIS';
PRINT '====================================================';
GO


/* =========================================================
   1. CUSTOMER OVERVIEW
   ========================================================= */

PRINT '1. CUSTOMER OVERVIEW';
GO

SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN customer_status = 'Active' THEN 1 ELSE 0 END) AS active_customers,
    SUM(CASE WHEN customer_status = 'Inactive' THEN 1 ELSE 0 END) AS inactive_customers,
    AVG(age) AS average_age,
    AVG(monthly_income) AS average_monthly_income,
    AVG(credit_score) AS average_credit_score
FROM dbo.Customers;
GO


/* =========================================================
   2. CUSTOMER SEGMENT DISTRIBUTION
   ========================================================= */

PRINT '2. CUSTOMER SEGMENT DISTRIBUTION';
GO

SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    CAST(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER ()
        AS DECIMAL(10,2)
    ) AS percentage_of_customers
FROM dbo.Customers
GROUP BY customer_segment
ORDER BY customer_count DESC;
GO


/* =========================================================
   3. RISK SEGMENT DISTRIBUTION
   ========================================================= */

PRINT '3. RISK SEGMENT DISTRIBUTION';
GO

SELECT
    risk_segment,
    COUNT(*) AS customer_count,
    AVG(credit_score) AS avg_credit_score,
    AVG(risk_score) AS avg_risk_score
FROM dbo.Customers
GROUP BY risk_segment
ORDER BY
    CASE risk_segment
        WHEN 'Very Low' THEN 1
        WHEN 'Low' THEN 2
        WHEN 'Medium' THEN 3
        WHEN 'High' THEN 4
        ELSE 5
    END;
GO


/* =========================================================
   4. BANK SPENDING BY CUSTOMER
   ========================================================= */

PRINT '4. TOP CUSTOMERS - BANK SPENDING';
GO

SELECT TOP 20
    c.customer_id,
    c.customer_segment,
    c.risk_segment,
    COUNT(b.transaction_id) AS bank_transactions,
    SUM(b.amount) AS bank_total_spending,
    AVG(b.amount) AS bank_avg_transaction
FROM dbo.Customers c
INNER JOIN dbo.BankTransactions b
    ON c.customer_id = b.customer_id
GROUP BY
    c.customer_id,
    c.customer_segment,
    c.risk_segment
ORDER BY bank_total_spending DESC;
GO


/* =========================================================
   5. UPI SPENDING BY CUSTOMER
   ========================================================= */

PRINT '5. TOP CUSTOMERS - UPI SPENDING';
GO

SELECT TOP 20
    c.customer_id,
    c.customer_segment,
    c.risk_segment,
    COUNT(u.transaction_id) AS upi_transactions,
    SUM(u.amount) AS upi_total_spending,
    AVG(u.amount) AS upi_avg_transaction
FROM dbo.Customers c
INNER JOIN dbo.UPITransactions u
    ON c.customer_id = u.customer_id
GROUP BY
    c.customer_id,
    c.customer_segment,
    c.risk_segment
ORDER BY upi_total_spending DESC;
GO


/* =========================================================
   6. CREDIT CARD SPENDING BY CUSTOMER
   ========================================================= */

PRINT '6. TOP CUSTOMERS - CREDIT CARD SPENDING';
GO

SELECT TOP 20
    c.customer_id,
    c.customer_segment,
    c.risk_segment,
    COUNT(ct.transaction_id) AS credit_card_transactions,
    SUM(ct.amount) AS credit_card_total_spending,
    AVG(ct.amount) AS credit_card_avg_transaction
FROM dbo.Customers c
INNER JOIN dbo.CreditCardTransactions ct
    ON c.customer_id = ct.customer_id
GROUP BY
    c.customer_id,
    c.customer_segment,
    c.risk_segment
ORDER BY credit_card_total_spending DESC;
GO


/* =========================================================
   7. TOTAL SPENDING ACROSS ALL CHANNELS
   ========================================================= */

PRINT '7. CUSTOMER TOTAL SPENDING';
GO

WITH bank AS
(
    SELECT
        customer_id,
        SUM(amount) AS bank_spending
    FROM dbo.BankTransactions
    GROUP BY customer_id
),
upi AS
(
    SELECT
        customer_id,
        SUM(amount) AS upi_spending
    FROM dbo.UPITransactions
    GROUP BY customer_id
),
credit AS
(
    SELECT
        customer_id,
        SUM(amount) AS credit_card_spending
    FROM dbo.CreditCardTransactions
    GROUP BY customer_id
)
SELECT TOP 20
    c.customer_id,
    c.customer_segment,
    c.risk_segment,
    ISNULL(b.bank_spending,0) AS bank_spending,
    ISNULL(u.upi_spending,0) AS upi_spending,
    ISNULL(cr.credit_card_spending,0) AS credit_card_spending,
    ISNULL(b.bank_spending,0)
        + ISNULL(u.upi_spending,0)
        + ISNULL(cr.credit_card_spending,0)
        AS total_spending
FROM dbo.Customers c
LEFT JOIN bank b
    ON c.customer_id = b.customer_id
LEFT JOIN upi u
    ON c.customer_id = u.customer_id
LEFT JOIN credit cr
    ON c.customer_id = cr.customer_id
ORDER BY total_spending DESC;
GO


/* =========================================================
   8. SPENDING BY CUSTOMER SEGMENT
   ========================================================= */

PRINT '8. SPENDING BY CUSTOMER SEGMENT';
GO

WITH spending AS
(
    SELECT
        customer_id,
        SUM(amount) AS total_spending
    FROM dbo.BankTransactions
    GROUP BY customer_id

    UNION ALL

    SELECT
        customer_id,
        SUM(amount)
    FROM dbo.UPITransactions
    GROUP BY customer_id

    UNION ALL

    SELECT
        customer_id,
        SUM(amount)
    FROM dbo.CreditCardTransactions
    GROUP BY customer_id
),
customer_spending AS
(
    SELECT
        customer_id,
        SUM(total_spending) AS total_spending
    FROM spending
    GROUP BY customer_id
)
SELECT
    c.customer_segment,
    COUNT(c.customer_id) AS customers,
    SUM(ISNULL(cs.total_spending,0)) AS total_spending,
    AVG(ISNULL(cs.total_spending,0)) AS avg_customer_spending
FROM dbo.Customers c
LEFT JOIN customer_spending cs
    ON c.customer_id = cs.customer_id
GROUP BY c.customer_segment
ORDER BY total_spending DESC;
GO


/* =========================================================
   9. BANK FRAUD ANALYSIS
   ========================================================= */

PRINT '9. BANK FRAUD ANALYSIS';
GO

SELECT
    risk_level,
    COUNT(*) AS total_transactions,
    SUM(CAST(fraud_flag AS INT)) AS fraud_transactions,
    CAST(
        SUM(CAST(fraud_flag AS INT)) * 100.0 /
        NULLIF(COUNT(*),0)
        AS DECIMAL(10,2)
    ) AS fraud_rate_percentage
FROM dbo.BankTransactions
GROUP BY risk_level
ORDER BY fraud_rate_percentage DESC;
GO


/* =========================================================
   10. UPI FRAUD ANALYSIS
   ========================================================= */

PRINT '10. UPI FRAUD ANALYSIS';
GO

SELECT
    merchant_category,
    COUNT(*) AS total_transactions,
    SUM(CAST(fraud_flag AS INT)) AS fraud_transactions,
    CAST(
        SUM(CAST(fraud_flag AS INT)) * 100.0 /
        NULLIF(COUNT(*),0)
        AS DECIMAL(10,2)
    ) AS fraud_rate_percentage
FROM dbo.UPITransactions
GROUP BY merchant_category
ORDER BY fraud_rate_percentage DESC;
GO


/* =========================================================
   11. CREDIT CARD FRAUD ANALYSIS
   ========================================================= */

PRINT '11. CREDIT CARD FRAUD ANALYSIS';
GO

SELECT
    risk_level,
    COUNT(*) AS total_transactions,
    SUM(CAST(fraud_flag AS INT)) AS fraud_transactions,
    CAST(
        SUM(CAST(fraud_flag AS INT)) * 100.0 /
        NULLIF(COUNT(*),0)
        AS DECIMAL(10,2)
    ) AS fraud_rate_percentage
FROM dbo.CreditCardTransactions
GROUP BY risk_level
ORDER BY fraud_rate_percentage DESC;
GO


/* =========================================================
   12. CREDIT CARD UTILIZATION
   ========================================================= */

PRINT '12. CREDIT CARD UTILIZATION';
GO

SELECT
    account_status,
    COUNT(*) AS accounts,
    AVG(utilization_rate) * 100 AS avg_utilization_percentage,
    SUM(CASE WHEN utilization_rate >= 0.75 THEN 1 ELSE 0 END)
        AS high_utilization_accounts
FROM dbo.CreditCardAccounts
GROUP BY account_status
ORDER BY avg_utilization_percentage DESC;
GO


/* =========================================================
   13. CREDIT CARD NETWORK ANALYSIS
   ========================================================= */

PRINT '13. CREDIT CARD NETWORK ANALYSIS';
GO

SELECT
    card_network,
    COUNT(*) AS accounts,
    AVG(credit_limit) AS avg_credit_limit,
    AVG(utilization_rate) * 100 AS avg_utilization_percentage
FROM dbo.CreditCardAccounts
GROUP BY card_network
ORDER BY accounts DESC;
GO


/* =========================================================
   14. DIGITAL ENGAGEMENT
   ========================================================= */

PRINT '14. DIGITAL ENGAGEMENT';
GO

SELECT
    customer_segment,
    COUNT(*) AS customers,
    AVG(digital_engagement_score) AS avg_digital_engagement
FROM dbo.Customers
GROUP BY customer_segment
ORDER BY avg_digital_engagement DESC;
GO


/* =========================================================
   15. TOP HIGH-VALUE CUSTOMERS
   ========================================================= */

PRINT '15. HIGH-VALUE CUSTOMERS';
GO

WITH bank AS
(
    SELECT customer_id, SUM(amount) AS spending
    FROM dbo.BankTransactions
    GROUP BY customer_id
),
upi AS
(
    SELECT customer_id, SUM(amount) AS spending
    FROM dbo.UPITransactions
    GROUP BY customer_id
),
credit AS
(
    SELECT customer_id, SUM(amount) AS spending
    FROM dbo.CreditCardTransactions
    GROUP BY customer_id
)
SELECT TOP 20
    c.customer_id,
    c.age,
    c.city,
    c.customer_segment,
    c.risk_segment,
    c.monthly_income,
    c.credit_score,
    ISNULL(b.spending,0)
        + ISNULL(u.spending,0)
        + ISNULL(cr.spending,0)
        AS total_financial_spending
FROM dbo.Customers c
LEFT JOIN bank b
    ON c.customer_id = b.customer_id
LEFT JOIN upi u
    ON c.customer_id = u.customer_id
LEFT JOIN credit cr
    ON c.customer_id = cr.customer_id
ORDER BY total_financial_spending DESC;
GO


PRINT '====================================================';
PRINT 'CUSTOMER 360 ANALYSIS COMPLETED SUCCESSFULLY';
PRINT '====================================================';
GO