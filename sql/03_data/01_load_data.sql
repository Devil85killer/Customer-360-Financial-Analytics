USE Customer360DB;
GO

PRINT '====================================================';
PRINT 'CUSTOMER 360 - DATA LOADING';
PRINT '====================================================';
GO


/* =========================================================
   1. LOAD CUSTOMERS
   ========================================================= */

BULK INSERT dbo.Customers
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\data\raw\customers.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    CODEPAGE = '65001'
);
GO

PRINT 'Customers loaded';
GO


/* =========================================================
   2. LOAD BANK TRANSACTIONS
   ========================================================= */

BULK INSERT dbo.BankTransactions
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\data\raw\bank_transactions.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    CODEPAGE = '65001'
);
GO

PRINT 'Bank transactions loaded';
GO


/* =========================================================
   3. LOAD UPI TRANSACTIONS
   ========================================================= */

BULK INSERT dbo.UPITransactions
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\data\raw\upi_transactions.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    CODEPAGE = '65001'
);
GO

PRINT 'UPI transactions loaded';
GO


/* =========================================================
   4. LOAD CREDIT CARD ACCOUNTS
   ========================================================= */

BULK INSERT dbo.CreditCardAccounts
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\data\raw\credit_card_accounts.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    CODEPAGE = '65001'
);
GO

PRINT 'Credit card accounts loaded';
GO


/* =========================================================
   5. LOAD CREDIT CARD TRANSACTIONS
   ========================================================= */

BULK INSERT dbo.CreditCardTransactions
FROM 'C:\Users\sahuj\Documents\Customer-360-Financial-Analytics\data\raw\credit_card_transactions.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    CODEPAGE = '65001'
);
GO

PRINT 'Credit card transactions loaded';
GO


/* =========================================================
   ROW COUNT VALIDATION
   ========================================================= */

PRINT '====================================================';
PRINT 'ROW COUNT VALIDATION';
PRINT '====================================================';

SELECT 'Customers' AS table_name, COUNT(*) AS row_count
FROM dbo.Customers

UNION ALL

SELECT 'BankTransactions', COUNT(*)
FROM dbo.BankTransactions

UNION ALL

SELECT 'UPITransactions', COUNT(*)
FROM dbo.UPITransactions

UNION ALL

SELECT 'CreditCardAccounts', COUNT(*)
FROM dbo.CreditCardAccounts

UNION ALL

SELECT 'CreditCardTransactions', COUNT(*)
FROM dbo.CreditCardTransactions;
GO


/* =========================================================
   CUSTOMER ID ORPHAN CHECKS
   ========================================================= */

PRINT '====================================================';
PRINT 'ORPHAN CUSTOMER CHECK';
PRINT '====================================================';

SELECT
    'BankTransactions' AS table_name,
    COUNT(*) AS orphan_rows
FROM dbo.BankTransactions b
LEFT JOIN dbo.Customers c
    ON b.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL

SELECT
    'UPITransactions',
    COUNT(*)
FROM dbo.UPITransactions u
LEFT JOIN dbo.Customers c
    ON u.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL

SELECT
    'CreditCardAccounts',
    COUNT(*)
FROM dbo.CreditCardAccounts cc
LEFT JOIN dbo.Customers c
    ON cc.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL

SELECT
    'CreditCardTransactions',
    COUNT(*)
FROM dbo.CreditCardTransactions ct
LEFT JOIN dbo.Customers c
    ON ct.customer_id = c.customer_id
WHERE c.customer_id IS NULL;
GO


/* =========================================================
   CREDIT CARD ACCOUNT RELATIONSHIP CHECK
   ========================================================= */

PRINT '====================================================';
PRINT 'CREDIT CARD ACCOUNT RELATIONSHIP CHECK';
PRINT '====================================================';

SELECT COUNT(*) AS orphan_credit_card_accounts
FROM dbo.CreditCardTransactions ct
LEFT JOIN dbo.CreditCardAccounts ca
    ON ct.credit_card_account_id = ca.credit_card_account_id
WHERE ca.credit_card_account_id IS NULL;
GO


PRINT '====================================================';
PRINT 'CUSTOMER 360 DATA LOADING COMPLETED';
PRINT '====================================================';
GO