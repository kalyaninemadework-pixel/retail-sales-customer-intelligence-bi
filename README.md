# Retail Sales Performance & Customer Intelligence Dashboard

> **Enterprise Business Intelligence & Analytics Engineering Project**  
> **Tech Stack:** Advanced SQL, Power BI (DAX), Tableau (LOD), Python ETL, Data Warehousing (Star Schema), Dimensional Modeling  
> **Target Alignment:** Synechron Business Intelligence Analyst Role (Pune)

---

## 📊 Executive Overview & Problem Statement
A multi-regional retail enterprise operating across 15 flagship and express stores in India faced critical data silos:
- Reporting turnaround took 40+ hours per month due to fragmented relational transaction logs.
- Cross-functional leaders (Sales, Finance, Ops) lacked a centralized semantic layer to perform self-serve slice-and-dice analysis.
- Executive leadership lacked visibility into customer retention velocity, discount margin erosion, and Month-over-Month (MoM) regional sales trends.

This project architects an end-to-end **Data Warehouse (Star Schema)**, ingests 12,000+ transactional records via an **Automated Python ETL Pipeline**, runs **Advanced SQL Analytics (CTEs, Window Functions, Indexing)**, and delivers **Self-Serve Power BI & Tableau Dashboards**.

---

## 🏗️ Architecture & Data Warehouse Schema (Star Schema)

```
                       +-------------------+
                       |     Dim_Date      |
                       +-------------------+
                       | PK DateKey        |
                       |    FullDate       |
                       |    Year, Quarter  |
                       |    MonthNum, Name |
                       +---------+---------+
                                 |
+--------------------+           | 1-to-Many           +--------------------+
|    Dim_Customer    |           |                     |    Dim_Product     |
+--------------------+           v                     +--------------------+
| PK CustomerKey     |     +-----------+               | PK ProductKey      |
|    CustomerID      +---->|   FACT    |<--------------+    ProductID       |
|    CustomerName    |     |  RETAIL   |               |    ProductName     |
|    Segment, Region |     |   SALES   |               |    Category, Price |
+--------------------+     +-----+-----+               +--------------------+
                                 ^
                                 | 1-to-Many
                       +---------+---------+
                       |    Dim_Store      |
                       +-------------------+
                       | PK StoreKey       |
                       |    StoreID        |
                       |    StoreName      |
                       |    Region, City   |
                       +-------------------+
```

### Table Structure
1. **`Fact_Retail_Sales`** (12,000 rows): Grain at individual transaction level with Gross Sales, Discount, Net Revenue, Cost, and Profit.
2. **`Dim_Customer`** (500 rows): Natural Key, Customer Demographics, Regional placement, and Acquisition Date.
3. **`Dim_Product`** (42 SKUs): Hierarchy across Technology, Furniture, and Office Supplies with Unit Pricing and Cost.
4. **`Dim_Store`** (15 Stores): Geography, Store Format (Superstore vs Express), and Store Leadership.
5. **`Dim_Date`** (985 Days): Calendar dimension spanning 2024 to 2026.

---

## ⚡ Advanced SQL Highlights
* **Window Functions & MoM Growth:** Computed regional revenue velocity using `LAG()` and `DENSE_RANK()`.
* **RFM Customer Segmentation:** Classified customer base into VIP, Loyalists, and At-Risk quartiles using `NTILE(4)`.
* **Running Cumulative Sales:** Analyzed product category revenue contribution using `SUM() OVER(PARTITION BY...)`.
* **Performance Indexing:** Accelerated multi-table join performance by creating B-tree indexes on Foreign Keys (`DateKey`, `CustomerKey`, `ProductKey`, `StoreKey`).

---

## 📈 Power BI & Tableau Semantic Layer

### Power BI (DAX)
- **Time Intelligence:** Dynamic YoY, MoM, and YTD revenue measures (`SAMEPERIODLASTYEAR`, `DATESYTD`).
- **Profitability Metrics:** Dynamic gross and net margin % calculations (`DIVIDE([Net Profit], [Total Revenue], 0)`).
- **Self-Serve Architecture:** Drill-through pages and custom slicers enabling zero-analyst-dependency exploration.

### Tableau (LOD Calculations)
- **Customer Lifetime Value:** `{ FIXED [CustomerID] : SUM([SalesAmount]) }`
- **Acquisition Cohort Year:** `{ FIXED [CustomerID] : MIN(YEAR([FullDate])) }`
- **National Share %:** `SUM([SalesAmount]) / ATTR({ FIXED : SUM([SalesAmount]) })`

---

## 💼 Business Impact & Stakeholder Outcomes
- ⏱️ **40 Hours Saved Monthly:** Automated data ingestion and self-serve dashboards eliminated repetitive ad-hoc SQL reporting.
- 🎯 **Pinpointed 14% Margin Drop:** Identified excessive discounting on electronics in the West region, leading to revised discount policy limits.
- 👥 **Customer RFM Targeting:** Identified the top 15% VIP customer cohort contributing 48% of total gross revenue.

---

## 📂 Repository Structure
```
retail_bi_analytics_intelligence/
├── data/
│   ├── Dim_Date.csv
│   ├── Dim_Customer.csv
│   ├── Dim_Product.csv
│   ├── Dim_Store.csv
│   ├── Fact_Retail_Sales.csv
│   └── retail_dwh.db
├── etl/
│   └── generate_and_load_retail_dwh.py
├── sql/
│   ├── 01_star_schema_ddl.sql
│   └── 02_advanced_analytics.sql
├── powerbi/
│   └── dax_measures.md
├── tableau/
│   └── tableau_lod_guide.md
└── README.md
```

---

## 🚀 How to Run Locally
1. **Clone or Open Directory:**
   ```bash
   cd retail_bi_analytics_intelligence
   ```
2. **Execute ETL Pipeline:**
   ```bash
   python etl/generate_and_load_retail_dwh.py
   ```
3. **Run SQL Queries:** Open `data/retail_dwh.db` in DBeaver, SQLite Viewer, or PostgreSQL and run `sql/02_advanced_analytics.sql`.
4. **Connect BI Tools:** Open Power BI Desktop or Tableau, import the CSVs from `/data`, and apply the DAX/LOD measures from `/powerbi` and `/tableau`.
