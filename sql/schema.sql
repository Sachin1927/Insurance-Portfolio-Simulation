-- ==============================================================================
-- SCRIPT: schema.sql (Polars Optimized)
-- PURPOSE: Defines the schema for Policy and Claims data [cite: 8, 30]
-- ==============================================================================

DROP TABLE IF EXISTS Policy_Sales_Data;

CREATE TABLE Policy_Sales_Data (
    Customer_ID TEXT NOT NULL,
    Vehicle_ID TEXT NOT NULL PRIMARY KEY,
    Vehicle_Value REAL NOT NULL, -- Fixed at 100,000 [cite: 24]
    Premium REAL NOT NULL,       -- 100 per year of tenure [cite: 25]
    Policy_Purchase_Date DATE NOT NULL,
    Policy_Start_Date DATE NOT NULL,
    Policy_End_Date DATE NOT NULL,
    Policy_Tenure INTEGER NOT NULL -- 1, 2, 3, or 4 years [cite: 29]
);

-- Optimize for large-scale joins
CREATE INDEX idx_policy_tenure ON Policy_Sales_Data(Policy_Tenure);

DROP TABLE IF EXISTS Claims_Data;

CREATE TABLE Claims_Data (
    Claim_ID TEXT NOT NULL PRIMARY KEY,
    Customer_ID TEXT NOT NULL,
    Vehicle_ID TEXT NOT NULL,
    Claim_Amount REAL NOT NULL, -- 10% of vehicle value [cite: 44]
    Claim_Date DATE NOT NULL,
    Claim_Type INTEGER NOT NULL, -- 1=First, 2=Second [cite: 46]
    FOREIGN KEY (Vehicle_ID) REFERENCES Policy_Sales_Data(Vehicle_ID)
);

CREATE INDEX idx_claim_date ON Claims_Data(Claim_Date);