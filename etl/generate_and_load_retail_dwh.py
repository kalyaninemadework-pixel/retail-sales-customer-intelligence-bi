"""
ETL Pipeline: Retail Sales Performance & Customer Intelligence Data Warehouse Generator
Generates enterprise-grade transactional retail data and structures it into a clean Star Schema:
- Dim_Date
- Dim_Customer
- Dim_Product
- Dim_Store
- Fact_Retail_Sales
Saves outputs to CSV and creates a local SQLite Data Warehouse (retail_dwh.db).
"""

import os
import random
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# Set random seed for reproducible enterprise dataset
random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "retail_dwh.db")

print("[INFO] Starting Enterprise ETL Pipeline for Retail Data Warehouse...")

# 1. GENERATE DIM_DATE (2024 to 2026)
start_date = datetime(2024, 1, 1)
end_date = datetime(2026, 9, 11)
date_list = [start_date + timedelta(days=x) for x in range((end_date - start_date).days + 1)]

dim_date_records = []
for d in date_list:
    dim_date_records.append({
        "DateKey": int(d.strftime("%Y%m%d")),
        "FullDate": d.strftime("%Y-%m-%d"),
        "Year": d.year,
        "Quarter": f"Q{((d.month - 1) // 3) + 1}",
        "MonthNum": d.month,
        "MonthName": d.strftime("%B"),
        "WeekNum": d.isocalendar()[1],
        "DayOfWeek": d.strftime("%A"),
        "IsWeekend": 1 if d.weekday() >= 5 else 0
    })

df_dim_date = pd.DataFrame(dim_date_records)
df_dim_date.to_csv(os.path.join(DATA_DIR, "Dim_Date.csv"), index=False)
print(f"[SUCCESS] Dim_Date generated: {len(df_dim_date)} rows")

# 2. GENERATE DIM_CUSTOMER (500 Customers)
regions = ["North", "South", "East", "West", "Central"]
segments = ["Consumer", "Corporate", "Home Office"]
cities = {
    "North": [("Delhi", "Delhi"), ("Jaipur", "Rajasthan"), ("Chandigarh", "Punjab")],
    "South": [("Bengaluru", "Karnataka"), ("Chennai", "Tamil Nadu"), ("Hyderabad", "Telangana")],
    "East": [("Kolkata", "West Bengal"), ("Patna", "Bihar"), ("Bhubaneswar", "Odisha")],
    "West": [("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Ahmedabad", "Gujarat")],
    "Central": [("Indore", "Madhya Pradesh"), ("Bhopal", "Madhya Pradesh"), ("Nagpur", "Maharashtra")]
}

first_names = ["Aarav", "Aditi", "Rohan", "Pooja", "Vikram", "Neha", "Rahul", "Ananya", "Siddharth", "Kavita", "Amit", "Sneha", "Kunal", "Priyanka", "Arjun", "Tanvi"]
last_names = ["Sharma", "Verma", "Patil", "Nemade", "Deshmukh", "Mehta", "Iyer", "Nair", "Reddy", "Gupta", "Kulkarni", "Joshi", "Bose", "Das"]

dim_customer_records = []
for i in range(1, 501):
    region = random.choice(regions)
    city_info = random.choice(cities[region])
    cust_name = f"{random.choice(first_names)} {random.choice(last_names)}"
    dim_customer_records.append({
        "CustomerKey": i,
        "CustomerID": f"CUST-{i:04d}",
        "CustomerName": cust_name,
        "Segment": random.choices(segments, weights=[0.6, 0.3, 0.1])[0],
        "City": city_info[0],
        "State": city_info[1],
        "Region": region,
        "SignupDate": (start_date + timedelta(days=random.randint(0, 300))).strftime("%Y-%m-%d")
    })

df_dim_customer = pd.DataFrame(dim_customer_records)
df_dim_customer.to_csv(os.path.join(DATA_DIR, "Dim_Customer.csv"), index=False)
print(f"[SUCCESS] Dim_Customer generated: {len(df_dim_customer)} rows")

# 3. GENERATE DIM_PRODUCT (50 Products)
product_catalog = [
    ("Technology", "Laptops & Desktops", "Enterprise ThinkPad Laptop", 85000, 62000),
    ("Technology", "Laptops & Desktops", "UltraBook Pro 14", 115000, 84000),
    ("Technology", "Accessories", "Wireless Ergonomic Mouse", 1800, 950),
    ("Technology", "Accessories", "Mechanical Gaming Keyboard", 4500, 2400),
    ("Technology", "Displays", "4K Ultra HD Monitor 27-inch", 28000, 19500),
    ("Technology", "Audio", "Noise-Cancelling Headphones", 14500, 9800),
    ("Furniture", "Office Chairs", "Ergonomic Mesh Chair", 12500, 7500),
    ("Furniture", "Office Desks", "Motorized Standing Desk", 32000, 21000),
    ("Furniture", "Storage", "Steel 3-Drawer File Cabinet", 8500, 5200),
    ("Furniture", "Bookcases", "Executive Wooden Bookshelf", 16000, 9500),
    ("Office Supplies", "Paper Products", "Premium Multipurpose A4 Paper", 350, 210),
    ("Office Supplies", "Storage & Binders", "Heavy-Duty Ring Binder Box", 450, 260),
    ("Office Supplies", "Stationery", "Gel Pen Luxury Executive Set", 850, 420),
    ("Office Supplies", "Organization", "Desk Organizer Acrylic Tray", 1200, 680)
]

dim_product_records = []
prod_key = 1
for cat, subcat, name, price, cost in product_catalog:
    # Variations to create 50 items
    for var in range(1, 4):
        item_name = f"{name} (Model-{chr(64+var)})" if var > 1 else name
        adj_price = round(price * (1 + (var-1)*0.15), 2)
        adj_cost = round(cost * (1 + (var-1)*0.15), 2)
        dim_product_records.append({
            "ProductKey": prod_key,
            "ProductID": f"PROD-{prod_key:03d}",
            "ProductName": item_name,
            "Category": cat,
            "SubCategory": subcat,
            "UnitPrice": adj_price,
            "UnitCost": adj_cost
        })
        prod_key += 1
        if prod_key > 50:
            break
    if prod_key > 50:
        break

df_dim_product = pd.DataFrame(dim_product_records)
df_dim_product.to_csv(os.path.join(DATA_DIR, "Dim_Product.csv"), index=False)
print(f"[SUCCESS] Dim_Product generated: {len(df_dim_product)} rows")

# 4. GENERATE DIM_STORE (15 Stores across India)
stores = [
    (1, "STORE-01", "Phoenix Marketcity Store", "West", "Pune", "Flagship Superstore", "Sanjay Rao"),
    (2, "STORE-02", "Inorbit Mall Store", "West", "Mumbai", "Express Hub", "Meera Kulkarni"),
    (3, "STORE-03", "Koramangala Tech Store", "South", "Bengaluru", "Flagship Superstore", "Arun Nair"),
    (4, "STORE-04", "HITEC City Experience Center", "South", "Hyderabad", "Express Hub", "Divya Reddy"),
    (5, "STORE-05", "Express Avenue Store", "South", "Chennai", "Standard Store", "Karthik Sundaram"),
    (6, "STORE-06", "Select Citywalk Store", "North", "Delhi", "Flagship Superstore", "Rajesh Khanna"),
    (7, "STORE-07", "Elante Mall Store", "North", "Chandigarh", "Standard Store", "Simran Kaur"),
    (8, "STORE-08", "World Trade Park Store", "North", "Jaipur", "Standard Store", "Amit Chauhan"),
    (9, "STORE-09", "South City Mall Store", "East", "Kolkata", "Flagship Superstore", "Subhashish Roy"),
    (10, "STORE-10", "Esplanade One Store", "East", "Bhubaneswar", "Standard Store", "Manoj Mohanty"),
    (11, "STORE-11", "Treasure Island Store", "Central", "Indore", "Express Hub", "Sunil Malviya"),
    (12, "STORE-12", "DB City Mall Store", "Central", "Bhopal", "Standard Store", "Anil Saxena"),
    (13, "STORE-13", "Empress Mall Store", "Central", "Nagpur", "Standard Store", "Pravin Patil"),
    (14, "STORE-14", "Alpha One Store", "West", "Ahmedabad", "Flagship Superstore", "Hiren Patel"),
    (15, "STORE-15", "Amanora Town Centre", "West", "Pune", "Express Hub", "Kavita Nemade")
]

dim_store_records = []
for s in stores:
    dim_store_records.append({
        "StoreKey": s[0],
        "StoreID": s[1],
        "StoreName": s[2],
        "Region": s[3],
        "City": s[4],
        "StoreType": s[5],
        "StoreManager": s[6]
    })

df_dim_store = pd.DataFrame(dim_store_records)
df_dim_store.to_csv(os.path.join(DATA_DIR, "Dim_Store.csv"), index=False)
print(f"[SUCCESS] Dim_Store generated: {len(df_dim_store)} rows")

# 5. GENERATE FACT_RETAIL_SALES (12,000 Transactions)
fact_sales_records = []
num_transactions = 12000

for i in range(1, num_transactions + 1):
    chosen_date = random.choice(date_list)
    date_key = int(chosen_date.strftime("%Y%m%d"))
    
    cust_row = df_dim_customer.sample(1).iloc[0]
    prod_row = df_dim_product.sample(1).iloc[0]
    
    store_pool = df_dim_store[df_dim_store["Region"] == cust_row["Region"]]
    if store_pool.empty:
        store_row = df_dim_store.sample(1).iloc[0]
    else:
        store_row = store_pool.sample(1).iloc[0]
        
    quantity = random.choices([1, 2, 3, 4, 5, 8, 10], weights=[0.45, 0.25, 0.15, 0.08, 0.04, 0.02, 0.01])[0]
    unit_price = prod_row["UnitPrice"]
    unit_cost = prod_row["UnitCost"]
    
    discount_rate = random.choices([0.0, 0.05, 0.10, 0.15, 0.20], weights=[0.4, 0.25, 0.2, 0.1, 0.05])[0]
    
    gross_sales = round(quantity * unit_price, 2)
    discount_amount = round(gross_sales * discount_rate, 2)
    net_sales = round(gross_sales - discount_amount, 2)
    cost_amount = round(quantity * unit_cost, 2)
    net_profit = round(net_sales - cost_amount, 2)
    
    fact_sales_records.append({
        "SalesID": i,
        "OrderNumber": f"ORD-2024-{(i*7 % 999999):06d}",
        "DateKey": date_key,
        "CustomerKey": int(cust_row["CustomerKey"]),
        "ProductKey": int(prod_row["ProductKey"]),
        "StoreKey": int(store_row["StoreKey"]),
        "OrderQuantity": quantity,
        "UnitPrice": unit_price,
        "UnitCost": unit_cost,
        "GrossSales": gross_sales,
        "DiscountAmount": discount_amount,
        "SalesAmount": net_sales,
        "CostAmount": cost_amount,
        "NetProfit": net_profit,
        "PaymentMethod": random.choices(["Credit Card", "UPI", "Net Banking", "Corporate PO", "Debit Card"], weights=[0.35, 0.35, 0.15, 0.1, 0.05])[0]
    })

df_fact_sales = pd.DataFrame(fact_sales_records)
df_fact_sales.to_csv(os.path.join(DATA_DIR, "Fact_Retail_Sales.csv"), index=False)
print(f"[SUCCESS] Fact_Retail_Sales generated: {len(df_fact_sales)} rows")

# 6. LOAD INTO SQLITE DATA WAREHOUSE (retail_dwh.db)
print("[INFO] Loading into SQLite Data Warehouse...")
conn = sqlite3.connect(DB_PATH)

df_dim_date.to_sql("Dim_Date", conn, if_exists="replace", index=False)
df_dim_customer.to_sql("Dim_Customer", conn, if_exists="replace", index=False)
df_dim_product.to_sql("Dim_Product", conn, if_exists="replace", index=False)
df_dim_store.to_sql("Dim_Store", conn, if_exists="replace", index=False)
df_fact_sales.to_sql("Fact_Retail_Sales", conn, if_exists="replace", index=False)

# Create Indexes in SQLite for ultra-fast queries
cursor = conn.cursor()
cursor.execute("CREATE INDEX IF NOT EXISTS idx_fact_date ON Fact_Retail_Sales(DateKey);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_fact_cust ON Fact_Retail_Sales(CustomerKey);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_fact_prod ON Fact_Retail_Sales(ProductKey);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_fact_store ON Fact_Retail_Sales(StoreKey);")
conn.commit()
conn.close()

print(f"[SUCCESS] Enterprise Data Warehouse Created Successfully at: {DB_PATH}")
