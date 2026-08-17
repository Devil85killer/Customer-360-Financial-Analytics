USE master;
GO

IF DB_ID('Customer360DB') IS NULL
BEGIN
    CREATE DATABASE Customer360DB;
END
GO

PRINT 'Customer360DB created successfully';
GO