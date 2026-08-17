USE Customer360DB;
GO

/* =========================================================
   1. CUSTOMERS
   ========================================================= */

IF OBJECT_ID('dbo.Customers', 'U') IS NOT NULL
    DROP TABLE dbo.Customers;
GO

CREATE TABLE dbo.Customers
(
    customer_id                 VARCHAR(20)    NOT NULL,
    gender                      VARCHAR(20)    NULL,
    age                         INT            NULL,
    date_of_birth               DATE           NULL,
    city                        VARCHAR(100)   NULL,
    state                       VARCHAR(100)   NULL,
    occupation                  VARCHAR(50)    NULL,
    monthly_income              DECIMAL(18,2)  NULL,
    credit_score                INT            NULL,
    customer_segment            VARCHAR(50)    NULL,
    join_date                   DATE           NULL,
    customer_status             VARCHAR(30)    NULL,
    digital_engagement_score    DECIMAL(10,2)  NULL,
    risk_score                  DECIMAL(10,2)  NULL,
    risk_segment                VARCHAR(30)    NULL,

    CONSTRAINT PK_Customers
        PRIMARY KEY (customer_id)
);
GO


/* =========================================================
   2. BANK TRANSACTIONS
   ========================================================= */

IF OBJECT_ID('dbo.BankTransactions', 'U') IS NOT NULL
    DROP TABLE dbo.BankTransactions;
GO

CREATE TABLE dbo.BankTransactions
(
    transaction_id              VARCHAR(30)    NOT NULL,
    customer_id                 VARCHAR(20)    NOT NULL,
    transaction_date            DATETIME2      NULL,
    amount                      DECIMAL(18,2)  NULL,
    transaction_type            VARCHAR(50)    NULL,
    merchant_category           VARCHAR(50)    NULL,
    channel                     VARCHAR(30)    NULL,
    device_type                 VARCHAR(30)    NULL,
    transaction_status          VARCHAR(30)    NULL,
    balance_after               DECIMAL(18,2)  NULL,
    branch_city                 VARCHAR(100)   NULL,
    branch_state                VARCHAR(100)   NULL,
    transaction_hour            INT            NULL,
    is_night                    BIT            NULL,
    customer_risk_score         DECIMAL(10,2)  NULL,
    high_customer_risk          BIT            NULL,
    fraud_flag                  BIT            NULL,
    risk_level                  VARCHAR(20)    NULL,

    CONSTRAINT PK_BankTransactions
        PRIMARY KEY (transaction_id),

    CONSTRAINT FK_BankTransactions_Customers
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customers(customer_id)
);
GO


/* =========================================================
   3. UPI TRANSACTIONS
   ========================================================= */

IF OBJECT_ID('dbo.UPITransactions', 'U') IS NOT NULL
    DROP TABLE dbo.UPITransactions;
GO

CREATE TABLE dbo.UPITransactions
(
    transaction_id              VARCHAR(30)    NOT NULL,
    customer_id                 VARCHAR(20)    NOT NULL,
    transaction_datetime        DATETIME2      NULL,
    amount                      DECIMAL(18,2)  NULL,
    transaction_type            VARCHAR(50)    NULL,
    merchant_id                 VARCHAR(30)    NULL,
    merchant_category           VARCHAR(50)    NULL,
    upi_app                     VARCHAR(50)    NULL,
    device_type                 VARCHAR(30)    NULL,
    network_type                VARCHAR(20)    NULL,
    city                        VARCHAR(100)   NULL,
    state                       VARCHAR(100)   NULL,
    transaction_hour            INT            NULL,
    is_night                    BIT            NULL,
    business_hour_flag          BIT            NULL,
    weekend_flag                BIT            NULL,
    customer_risk_score         DECIMAL(10,2)  NULL,
    high_risk_customer          BIT            NULL,
    high_amount_flag            BIT            NULL,
    very_high_amount_flag       BIT            NULL,
    transaction_status          VARCHAR(30)    NULL,
    fraud_flag                  BIT            NULL,
    risk_level                  VARCHAR(20)    NULL,

    CONSTRAINT PK_UPITransactions
        PRIMARY KEY (transaction_id),

    CONSTRAINT FK_UPITransactions_Customers
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customers(customer_id)
);
GO


/* =========================================================
   4. CREDIT CARD ACCOUNTS
   ========================================================= */

IF OBJECT_ID('dbo.CreditCardAccounts', 'U') IS NOT NULL
    DROP TABLE dbo.CreditCardAccounts;
GO

CREATE TABLE dbo.CreditCardAccounts
(
    credit_card_account_id      VARCHAR(30)    NOT NULL,
    customer_id                 VARCHAR(20)    NOT NULL,
    card_network                VARCHAR(30)    NULL,
    card_type                   VARCHAR(30)    NULL,
    credit_limit                DECIMAL(18,2)  NULL,
    current_balance             DECIMAL(18,2)  NULL,
    available_credit             DECIMAL(18,2)  NULL,
    utilization_rate            DECIMAL(10,4)  NULL,
    card_open_date              DATE           NULL,
    account_status              VARCHAR(30)    NULL,
    billing_day                 INT            NULL,
    minimum_payment             DECIMAL(18,2)  NULL,
    annual_interest_rate        DECIMAL(10,2)  NULL,
    reward_points               BIGINT         NULL,
    overdue_flag                BIT            NULL,

    CONSTRAINT PK_CreditCardAccounts
        PRIMARY KEY (credit_card_account_id),

    CONSTRAINT FK_CreditCardAccounts_Customers
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customers(customer_id)
);
GO


/* =========================================================
   5. CREDIT CARD TRANSACTIONS
   ========================================================= */

IF OBJECT_ID('dbo.CreditCardTransactions', 'U') IS NOT NULL
    DROP TABLE dbo.CreditCardTransactions;
GO

CREATE TABLE dbo.CreditCardTransactions
(
    transaction_id              VARCHAR(30)    NOT NULL,
    customer_id                 VARCHAR(20)    NOT NULL,
    credit_card_account_id      VARCHAR(30)    NOT NULL,
    transaction_datetime        DATETIME2      NULL,
    amount                      DECIMAL(18,2)  NULL,
    transaction_type            VARCHAR(50)    NULL,
    merchant_id                 VARCHAR(30)    NULL,
    merchant_category           VARCHAR(50)    NULL,
    channel                     VARCHAR(30)    NULL,
    device_type                 VARCHAR(30)    NULL,
    city                        VARCHAR(100)   NULL,
    state                       VARCHAR(100)   NULL,
    transaction_hour            INT            NULL,
    transaction_day_of_week     INT            NULL,
    is_weekend                  BIT            NULL,
    is_night                    BIT            NULL,
    customer_credit_score       DECIMAL(10,2)  NULL,
    customer_risk_score         DECIMAL(10,2)  NULL,
    high_risk_customer          BIT            NULL,
    credit_utilization_rate     DECIMAL(10,4)  NULL,
    high_utilization_flag       BIT            NULL,
    high_amount_flag            BIT            NULL,
    very_high_amount_flag       BIT            NULL,
    transaction_status          VARCHAR(30)    NULL,
    fraud_flag                  BIT            NULL,
    risk_level                  VARCHAR(20)    NULL,

    CONSTRAINT PK_CreditCardTransactions
        PRIMARY KEY (transaction_id),

    CONSTRAINT FK_CreditCardTransactions_Customers
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customers(customer_id),

    CONSTRAINT FK_CreditCardTransactions_Accounts
        FOREIGN KEY (credit_card_account_id)
        REFERENCES dbo.CreditCardAccounts(credit_card_account_id)
);
GO


/* =========================================================
   INDEXES
   ========================================================= */

CREATE INDEX IX_BankTransactions_Customer
ON dbo.BankTransactions(customer_id);
GO

CREATE INDEX IX_UPITransactions_Customer
ON dbo.UPITransactions(customer_id);
GO

CREATE INDEX IX_CreditCardAccounts_Customer
ON dbo.CreditCardAccounts(customer_id);
GO

CREATE INDEX IX_CreditCardTransactions_Customer
ON dbo.CreditCardTransactions(customer_id);
GO

CREATE INDEX IX_CreditCardTransactions_Account
ON dbo.CreditCardTransactions(credit_card_account_id);
GO


/* =========================================================
   VALIDATION
   ========================================================= */

SELECT
    TABLE_SCHEMA,
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'dbo'
  AND TABLE_NAME IN
  (
      'Customers',
      'BankTransactions',
      'UPITransactions',
      'CreditCardAccounts',
      'CreditCardTransactions'
  )
ORDER BY TABLE_NAME;
GO

PRINT '====================================================';
PRINT 'CUSTOMER 360 TABLE CREATION SUCCESS';
PRINT '====================================================';
GO