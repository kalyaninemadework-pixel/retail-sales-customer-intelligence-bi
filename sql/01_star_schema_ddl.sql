-- =====================================================================
-- RETAIL ENTERPRISE DATA WAREHOUSE: STAR SCHEMA DDL & ARCHITECTURE
-- Target System: PostgreSQL / SQL Server / SQLite / Snowflake
-- Focus: Dimensional Modeling, Fact & Dimension Tables, Surrogate Keys
-- =====================================================================

-- 1. DROP EXISTING TABLES IF ANY
DROP TABLE IF EXISTS Fact_Retail_Sales;
DROP TABLE IF EXISTS Dim_Customer;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Store;
DROP TABLE IF EXISTS Dim_Date;

-- 2. DIM_DATE (Time Dimension)
CREATE TABLE Dim_Date (
    DateKey INT PRIMARY KEY,               -- Format: YYYYMMDD (Surrogate Key)
    FullDate DATE NOT NULL,
    Year INT NOT NULL,
    Quarter VARCHAR(5) NOT NULL,          -- Q1, Q2, Q3, Q4
    MonthNum INT NOT NULL,
    MonthName VARCHAR(20) NOT NULL,
    WeekNum INT NOT NULL,
    DayOfWeek VARCHAR(15) NOT NULL,
    IsWeekend INT NOT NULL                -- 1 = Yes, 0 = No
);

-- 3. DIM_CUSTOMER (Customer Dimension)
CREATE TABLE Dim_Customer (
    CustomerKey INT PRIMARY KEY,           -- Surrogate Key
    CustomerID VARCHAR(20) NOT NULL,       -- Natural Business Key
    CustomerName VARCHAR(100) NOT NULL,
    Segment VARCHAR(50) NOT NULL,          -- Consumer, Corporate, Home Office
    City VARCHAR(50) NOT NULL,
    State VARCHAR(50) NOT NULL,
    Region VARCHAR(30) NOT NULL,           -- North, South, East, West, Central
    SignupDate DATE NOT NULL
);

-- 4. DIM_PRODUCT (Product Dimension)
CREATE TABLE Dim_Product (
    ProductKey INT PRIMARY KEY,            -- Surrogate Key
    ProductID VARCHAR(20) NOT NULL,        -- Natural Business Key
    ProductName VARCHAR(150) NOT NULL,
    Category VARCHAR(50) NOT NULL,         -- Technology, Furniture, Office Supplies
    SubCategory VARCHAR(50) NOT NULL,
    UnitPrice DECIMAL(12,2) NOT NULL,
    UnitCost DECIMAL(12,2) NOT NULL
);

-- 5. DIM_STORE (Store / Location Dimension)
CREATE TABLE Dim_Store (
    StoreKey INT PRIMARY KEY,              -- Surrogate Key
    StoreID VARCHAR(20) NOT NULL,          -- Natural Business Key
    StoreName VARCHAR(100) NOT NULL,
    Region VARCHAR(30) NOT NULL,
    City VARCHAR(50) NOT NULL,
    StoreType VARCHAR(50) NOT NULL,        -- Flagship Superstore, Express Hub, Standard
    StoreManager VARCHAR(100) NOT NULL
);

-- 6. FACT_RETAIL_SALES (Central Fact Table)
-- Grain: One record per individual transaction line item
CREATE TABLE Fact_Retail_Sales (
    SalesID INT PRIMARY KEY,               -- Transaction ID
    OrderNumber VARCHAR(50) NOT NULL,
    DateKey INT NOT NULL,
    CustomerKey INT NOT NULL,
    ProductKey INT NOT NULL,
    StoreKey INT NOT NULL,
    OrderQuantity INT NOT NULL,
    UnitPrice DECIMAL(12,2) NOT NULL,
    UnitCost DECIMAL(12,2) NOT NULL,
    GrossSales DECIMAL(12,2) NOT NULL,
    DiscountAmount DECIMAL(12,2) DEFAULT 0.00,
    SalesAmount DECIMAL(12,2) NOT NULL,    -- Net Sales after Discount
    CostAmount DECIMAL(12,2) NOT NULL,
    NetProfit DECIMAL(12,2) NOT NULL,
    PaymentMethod VARCHAR(30) NOT NULL,
    
    -- Foreign Key Constraints
    FOREIGN KEY (DateKey) REFERENCES Dim_Date(DateKey),
    FOREIGN KEY (CustomerKey) REFERENCES Dim_Customer(CustomerKey),
    FOREIGN KEY (ProductKey) REFERENCES Dim_Product(ProductKey),
    FOREIGN KEY (StoreKey) REFERENCES Dim_Store(StoreKey)
);

-- 7. PERFORMANCE INDEXING STRATEGY
-- Accelerates analytical queries, Power BI DirectQuery, and multi-table joins
CREATE INDEX idx_fact_date ON Fact_Retail_Sales(DateKey);
CREATE INDEX idx_fact_cust ON Fact_Retail_Sales(CustomerKey);
CREATE INDEX idx_fact_prod ON Fact_Retail_Sales(ProductKey);
CREATE INDEX idx_fact_store ON Fact_Retail_Sales(StoreKey);
CREATE INDEX idx_dim_cust_region ON Dim_Customer(Region);
CREATE INDEX idx_dim_prod_cat ON Dim_Product(Category, SubCategory);
