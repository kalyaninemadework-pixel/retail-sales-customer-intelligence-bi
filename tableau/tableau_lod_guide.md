# Tableau Level of Detail (LOD) & Calculation Guide
**Project:** Retail Sales Performance & Customer Intelligence Dashboard  
**Tools:** Tableau Desktop / Tableau Public

---

## 1. Level of Detail (LOD) Expressions

### 1. Customer Lifetime Value (CLV) - FIXED LOD
*Calculates total historical sales per customer, irrespective of dimension filters on the view.*
```tableau
{ FIXED [CustomerID] : SUM([SalesAmount]) }
```

### 2. Customer Cohort Year (First Purchase Date) - FIXED LOD
*Categorizes each customer into an acquisition cohort.*
```tableau
{ FIXED [CustomerID] : MIN(YEAR([FullDate])) }
```

### 3. Customer Total Order Frequency - FIXED LOD
```tableau
{ FIXED [CustomerID] : COUNTD([OrderNumber]) }
```

### 4. Regional Contribution to Enterprise Revenue - FIXED LOD
*Calculates the percentage share of each region against national sales.*
```tableau
SUM([SalesAmount]) / ATTR({ FIXED : SUM([SalesAmount]) })
```

### 5. Average Order Value per Product Category - INCLUDE LOD
*Calculates category AOV while preserving order-level grain.*
```tableau
{ INCLUDE [OrderNumber] : SUM([SalesAmount]) }
```

---

## 2. Calculated Fields & KPI Flags

### Profit Margin %
```tableau
SUM([NetProfit]) / SUM([SalesAmount])
```

### Dynamic RFM Customer Tiering
```tableau
IF [Customer Lifetime Value] >= 3000000 THEN "Platinum VIP"
ELSEIF [Customer Lifetime Value] >= 1500000 THEN "Gold Loyal"
ELSEIF [Customer Lifetime Value] >= 500000 THEN "Silver Regular"
ELSE "Bronze New / At Risk"
END
```

---

## 3. Self-Serve Tableau Interactive Features to Implement
- **Parameter Action:** Dynamic Dimension Selector (Allow users to toggle chart by Region, Product Category, or Store Type).
- **Tooltips:** Embed a mini historical trend line inside the Customer tooltip.
- **Context Filters:** Add `Year` and `Region` to Context so that FIXED LOD recalculates when users change global time boundaries if required.
