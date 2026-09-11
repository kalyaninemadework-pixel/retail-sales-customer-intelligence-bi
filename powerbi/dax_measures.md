# Power BI Semantic Layer & DAX Formulas Guide
**Project:** Retail Sales Performance & Customer Intelligence Dashboard  
**Architecture:** Star Schema (`Fact_Retail_Sales` connected to 4 Dimensions)

---

## 1. Data Model Relationships (Star Schema)
Ensure the following single-direction ($1:*$) relationships are configured in Power BI Model View:
- `Dim_Date[DateKey]` $\rightarrow$ `Fact_Retail_Sales[DateKey]` (1 to Many, Single Direction)
- `Dim_Customer[CustomerKey]` $\rightarrow$ `Fact_Retail_Sales[CustomerKey]` (1 to Many, Single Direction)
- `Dim_Product[ProductKey]` $\rightarrow$ `Fact_Retail_Sales[ProductKey]` (1 to Many, Single Direction)
- `Dim_Store[StoreKey]` $\rightarrow$ `Fact_Retail_Sales[StoreKey]` (1 to Many, Single Direction)

---

## 2. Core Financial & Volume DAX Measures

### Total Gross Sales
```dax
Total Gross Sales = SUM(Fact_Retail_Sales[GrossSales])
```

### Total Discount Given
```dax
Total Discount = SUM(Fact_Retail_Sales[DiscountAmount])
```

### Total Net Revenue
```dax
Total Revenue = SUM(Fact_Retail_Sales[SalesAmount])
```

### Total Cost
```dax
Total Cost = SUM(Fact_Retail_Sales[CostAmount])
```

### Total Net Profit
```dax
Total Net Profit = SUM(Fact_Retail_Sales[NetProfit])
```

### Profit Margin %
```dax
Profit Margin % = 
DIVIDE([Total Net Profit], [Total Revenue], 0)
```

### Total Orders Count
```dax
Total Orders = DISTINCTCOUNT(Fact_Retail_Sales[OrderNumber])
```

### Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE([Total Revenue], [Total Orders], 0)
```

---

## 3. Time Intelligence Measures (MoM & YoY)

### Revenue Prior Year (LY)
```dax
Revenue LY = 
CALCULATE(
    [Total Revenue], 
    SAMEPERIODLASTYEAR(Dim_Date[FullDate])
)
```

### Year-over-Year (YoY) Revenue Growth %
```dax
YoY Revenue Growth % = 
DIVIDE([Total Revenue] - [Revenue LY], [Revenue LY], 0)
```

### Revenue Year-to-Date (YTD)
```dax
Revenue YTD = 
CALCULATE(
    [Total Revenue], 
    DATESYTD(Dim_Date[FullDate])
)
```

### Revenue Previous Month (PM)
```dax
Revenue PM = 
CALCULATE(
    [Total Revenue], 
    DATEADD(Dim_Date[FullDate], -1, MONTH)
)
```

### Month-over-Month (MoM) Growth %
```dax
MoM Growth % = 
DIVIDE([Total Revenue] - [Revenue PM], [Revenue PM], 0)
```

---

## 4. Customer Intelligence & RFM Tier Segmentation

### Customer Total Spend (LOD-equivalent in DAX)
```dax
Customer Total Spend = 
CALCULATE(
    [Total Revenue], 
    ALLEXCEPT(Dim_Customer, Dim_Customer[CustomerKey])
)
```

### Customer Tier Classification
```dax
Customer Segment Tier = 
SWITCH(
    TRUE(),
    [Customer Total Spend] >= 3000000, "Platinum VIP",
    [Customer Total Spend] >= 1500000, "Gold Loyal",
    [Customer Total Spend] >= 500000, "Silver Regular",
    "Bronze New/At Risk"
)
```

---

## 5. Self-Serve Dashboard Page Layout Blueprint

1. **Page 1: Executive KPI Overview (C-Suite & Finance)**
   - Top Cards: Total Revenue, Net Profit, Profit Margin %, YoY Growth %.
   - Main Chart: Monthly Revenue vs. Target Line & Area Chart.
   - Breakdown: Revenue & Profit Margin by Category & Sub-Category.
   - Slicers: Year, Quarter, Region, Store Type.

2. **Page 2: Regional & Store Intelligence (Operations & Sales Leads)**
   - Map Visual: Store Performance across India with bubble sizes mapped to Profit.
   - Matrix: Store-level Drilldown (Store $\rightarrow$ Manager $\rightarrow$ Product).
   - Variance Waterfall: Discount impact on Margin % by Region.

3. **Page 3: Customer Intelligence & RFM Segmentation (Marketing & Strategy)**
   - Scatter Plot: Frequency (Orders) vs. Monetary (Total Spend) with Customer Tier colors.
   - Top 10 VIP Customers Leaderboard table.
   - Payment Method Preference Breakdown.
