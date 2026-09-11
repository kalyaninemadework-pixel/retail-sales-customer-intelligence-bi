-- =====================================================================
-- ADVANCED ANALYTICAL SQL SCRIPTS & KPI QUERIES
-- Role: Business Intelligence Analyst (Synechron Technical Benchmark)
-- Concepts: CTEs, Window Functions (LAG, DENSE_RANK, NTILE, SUM OVER),
--           Customer RFM Segmentation, MoM Velocity, Margin Drift
-- =====================================================================

-- ---------------------------------------------------------------------
-- QUERY 1: Regional Month-over-Month (MoM) Sales Velocity & Profit Ranking
-- Technique: Multi-level CTE, Window Functions (LAG, DENSE_RANK)
-- ---------------------------------------------------------------------
WITH RegionalMonthlyMetrics AS (
    SELECT 
        d.Year,
        d.MonthNum,
        d.MonthName,
        s.Region,
        SUM(f.SalesAmount) AS TotalRevenue,
        SUM(f.NetProfit) AS TotalProfit,
        COUNT(DISTINCT f.SalesID) AS TotalOrders,
        ROUND((SUM(f.NetProfit) / NULLIF(SUM(f.SalesAmount), 0)) * 100, 2) AS ProfitMarginPct
    FROM Fact_Retail_Sales f
    INNER JOIN Dim_Date d ON f.DateKey = d.DateKey
    INNER JOIN Dim_Store s ON f.StoreKey = s.StoreKey
    GROUP BY d.Year, d.MonthNum, d.MonthName, s.Region
),
GrowthCalculations AS (
    SELECT 
        Year,
        MonthNum,
        MonthName,
        Region,
        TotalRevenue,
        TotalProfit,
        ProfitMarginPct,
        -- Prior Month Revenue using LAG
        LAG(TotalRevenue, 1) OVER (PARTITION BY Region ORDER BY Year, MonthNum) AS PrevMonthRevenue,
        -- Dense Rank by Revenue across regions for that month
        DENSE_RANK() OVER (PARTITION BY Year, MonthNum ORDER BY TotalRevenue DESC) AS MonthlyRegionalRank
    FROM RegionalMonthlyMetrics
)
SELECT 
    Year,
    MonthName,
    Region,
    ROUND(TotalRevenue, 2) AS CurrentRevenue,
    ROUND(PrevMonthRevenue, 2) AS PriorMonthRevenue,
    ROUND(((TotalRevenue - PrevMonthRevenue) / NULLIF(PrevMonthRevenue, 0)) * 100, 2) AS MoM_Growth_Pct,
    ROUND(TotalProfit, 2) AS CurrentProfit,
    ProfitMarginPct,
    MonthlyRegionalRank
FROM GrowthCalculations
ORDER BY Region, Year, MonthNum;


-- ---------------------------------------------------------------------
-- QUERY 2: Customer RFM (Recency, Frequency, Monetary) Segmentation
-- Technique: CTEs, NTILE(4) Quartile Window Functions, CASE Statements
-- ---------------------------------------------------------------------
WITH CustomerRawRFM AS (
    SELECT 
        c.CustomerKey,
        c.CustomerID,
        c.CustomerName,
        c.Segment,
        c.Region,
        -- Recency: Days between reference date (2026-09-11) and last purchase
        JULIANDAY('2026-09-11') - JULIANDAY(MAX(d.FullDate)) AS RecencyDays,
        -- Frequency: Count of distinct orders
        COUNT(DISTINCT f.SalesID) AS Frequency,
        -- Monetary: Total Net Sales spend
        SUM(f.SalesAmount) AS MonetaryValue
    FROM Fact_Retail_Sales f
    INNER JOIN Dim_Customer c ON f.CustomerKey = c.CustomerKey
    INNER JOIN Dim_Date d ON f.DateKey = d.DateKey
    GROUP BY c.CustomerKey, c.CustomerID, c.CustomerName, c.Segment, c.Region
),
RFM_Scores AS (
    SELECT 
        CustomerKey,
        CustomerID,
        CustomerName,
        Segment,
        Region,
        ROUND(RecencyDays, 0) AS RecencyDays,
        Frequency,
        ROUND(MonetaryValue, 2) AS MonetaryValue,
        -- NTILE divides distribution into 4 quartiles
        NTILE(4) OVER (ORDER BY RecencyDays DESC) AS R_Score,  -- Lower days = higher score
        NTILE(4) OVER (ORDER BY Frequency ASC) AS F_Score,     -- Higher freq = higher score
        NTILE(4) OVER (ORDER BY MonetaryValue ASC) AS M_Score   -- Higher spend = higher score
    FROM CustomerRawRFM
)
SELECT 
    CustomerID,
    CustomerName,
    Segment,
    Region,
    RecencyDays,
    Frequency,
    MonetaryValue,
    R_Score,
    F_Score,
    M_Score,
    CASE 
        WHEN (R_Score + F_Score + M_Score) >= 10 THEN 'Champions (VIP)'
        WHEN (R_Score >= 3 AND F_Score >= 3) THEN 'Loyal Customers'
        WHEN (R_Score <= 2 AND M_Score >= 3) THEN 'At-Risk Big Spenders'
        WHEN (R_Score <= 2 AND F_Score <= 2) THEN 'Hibernating / Churned'
        ELSE 'Potential Loyalist'
    END AS CustomerPersona
FROM RFM_Scores
ORDER BY MonetaryValue DESC;


-- ---------------------------------------------------------------------
-- QUERY 3: Product Category Margin & Running Total Revenue
-- Technique: Window Function Running Total (SUM() OVER (ORDER BY...))
-- ---------------------------------------------------------------------
WITH ProductSalesSummary AS (
    SELECT 
        p.Category,
        p.SubCategory,
        SUM(f.SalesAmount) AS SubCategoryRevenue,
        SUM(f.NetProfit) AS SubCategoryProfit,
        SUM(f.OrderQuantity) AS UnitsSold,
        ROUND((SUM(f.NetProfit) / NULLIF(SUM(f.SalesAmount), 0)) * 100, 2) AS MarginPct
    FROM Fact_Retail_Sales f
    INNER JOIN Dim_Product p ON f.ProductKey = p.ProductKey
    GROUP BY p.Category, p.SubCategory
)
SELECT 
    Category,
    SubCategory,
    ROUND(SubCategoryRevenue, 2) AS SubCategoryRevenue,
    ROUND(SubCategoryProfit, 2) AS SubCategoryProfit,
    MarginPct,
    UnitsSold,
    -- Running Cumulative Total Revenue per Category
    ROUND(SUM(SubCategoryRevenue) OVER (
        PARTITION BY Category 
        ORDER BY SubCategoryRevenue DESC 
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2) AS CumulativeCategoryRevenue,
    -- Contribution % to Parent Category
    ROUND((SubCategoryRevenue / SUM(SubCategoryRevenue) OVER (PARTITION BY Category)) * 100, 2) AS PctContributionToCategory
FROM ProductSalesSummary
ORDER BY Category, SubCategoryRevenue DESC;
