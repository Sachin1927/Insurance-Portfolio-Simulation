-- ==============================================================================
-- SCRIPT: business_queries.sql
-- PURPOSE: Analytical Queries for Profitability and Risk [cite: 47]
-- ==============================================================================

-- 1. Total Premium Collected (2024) [cite: 48]
SELECT PRINTF('₹%,.2f', SUM(Premium)) AS Formatted_Total_Premium
FROM Policy_Sales_Data;

-- 2. Monthly Claim Cost Breakdown (2025-2026) [cite: 49]
SELECT 
    strftime('%Y', Claim_Date) AS Year,
    strftime('%m', Claim_Date) AS Month,
    PRINTF('₹%,.2f', SUM(Claim_Amount)) AS Monthly_Claim_Cost
FROM Claims_Data
GROUP BY Year, Month
ORDER BY Year, Month;

-- 3. Loss Ratio by Policy Tenure [cite: 50]
WITH Financials AS (
    SELECT 
        p.Policy_Tenure,
        SUM(p.Premium) as Total_Premium,
        SUM(COALESCE(c.Claim_Amount, 0)) as Total_Claims
    FROM Policy_Sales_Data p
    LEFT JOIN Claims_Data c ON p.Vehicle_ID = c.Vehicle_ID
    GROUP BY p.Policy_Tenure
)
SELECT 
    Policy_Tenure,
    PRINTF('₹%,.2f', Total_Premium) AS Premium,
    PRINTF('₹%,.2f', Total_Claims) AS Claims,
    ROUND(Total_Claims / Total_Premium, 4) AS Loss_Ratio
FROM Financials;

-- 4. Potential Liability for Unclaimed Vehicles [cite: 52]
-- Assumes 10% of 100,000 for each vehicle that hasn't claimed yet [cite: 44]
SELECT 
    COUNT(Vehicle_ID) AS Unclaimed_Count,
    PRINTF('₹%,.2f', COUNT(Vehicle_ID) * 10000.0) AS Potential_Liability
FROM Policy_Sales_Data
WHERE Vehicle_ID NOT IN (SELECT Vehicle_ID FROM Claims_Data);