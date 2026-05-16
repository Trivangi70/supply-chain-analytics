import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

N_PRODUCTS   = 50
N_SUPPLIERS  = 10
N_DAYS       = 365
START_DATE   = datetime(2023, 1, 1)

categories = ["Electronics", "Apparel", "Food & Beverage", "Industrial", "Pharmaceuticals"]
products = pd.DataFrame({
    "product_id":   [f"PRD{str(i).zfill(3)}" for i in range(1, N_PRODUCTS + 1)],
    "product_name": [f"Product_{i}" for i in range(1, N_PRODUCTS + 1)],
    "category":     np.random.choice(categories, N_PRODUCTS),
    "unit_cost":    np.round(np.random.uniform(5, 500, N_PRODUCTS), 2),
    "reorder_point":np.random.randint(50, 200, N_PRODUCTS),
    "max_stock":    np.random.randint(500, 2000, N_PRODUCTS),
})
products.to_csv("data/products.csv", index=False)

regions = ["North America", "Europe", "Asia", "South America", "Middle East"]
suppliers = pd.DataFrame({
    "supplier_id":      [f"SUP{str(i).zfill(2)}" for i in range(1, N_SUPPLIERS + 1)],
    "supplier_name":    [f"Supplier_{chr(64+i)}" for i in range(1, N_SUPPLIERS + 1)],
    "region":           np.random.choice(regions, N_SUPPLIERS),
    "reliability_score":np.round(np.random.uniform(0.60, 0.99, N_SUPPLIERS), 2),
    "avg_lead_days":    np.random.randint(3, 21, N_SUPPLIERS),
    "contract_value":   np.round(np.random.uniform(50000, 500000, N_SUPPLIERS), 2),
})
suppliers.to_csv("data/suppliers.csv", index=False)

sales_rows = []
for day_offset in range(N_DAYS):
    date = START_DATE + timedelta(days=day_offset)
    for _, prod in products.iterrows():
        season_factor = 1 + 0.3 * np.sin(2 * np.pi * day_offset / 365)
        base_demand = np.random.randint(10, 80)
        units_sold = max(0, int(base_demand * season_factor + np.random.randn() * 5))
        revenue = round(units_sold * prod["unit_cost"] * np.random.uniform(1.2, 1.8), 2)
        sales_rows.append({
            "date":       date.strftime("%Y-%m-%d"),
            "product_id": prod["product_id"],
            "units_sold": units_sold,
            "revenue":    revenue,
            "region":     np.random.choice(regions),
        })
sales = pd.DataFrame(sales_rows)
sales.to_csv("data/sales.csv", index=False)

inv_rows = []
for _, prod in products.iterrows():
    stock = np.random.randint(prod["reorder_point"], prod["max_stock"])
    for day_offset in range(N_DAYS):
        date = START_DATE + timedelta(days=day_offset)
        daily_sold = sales[(sales["product_id"] == prod["product_id"]) &
                           (sales["date"] == date.strftime("%Y-%m-%d"))]["units_sold"].sum()
        stock = max(0, stock - daily_sold)
        if stock < prod["reorder_point"]:
            restock_qty = int(prod["max_stock"] * np.random.uniform(0.4, 0.7))
            stock += restock_qty
        stock = min(stock, int(prod["max_stock"]))
        inv_rows.append({
            "date":            date.strftime("%Y-%m-%d"),
            "product_id":      prod["product_id"],
            "stock_level":     stock,
            "reorder_point":   prod["reorder_point"],
            "stockout_flag":   1 if stock == 0 else 0,
            "overstock_flag":  1 if stock >= prod["max_stock"] * 0.9 else 0,
        })
inventory = pd.DataFrame(inv_rows)
inventory.to_csv("data/inventory.csv", index=False)

order_rows = []
order_id = 1
for _ in range(500):
    sup = suppliers.sample(1).iloc[0]
    prod = products.sample(1).iloc[0]
    order_date = START_DATE + timedelta(days=np.random.randint(0, N_DAYS - 30))
    promised_lead = int(sup["avg_lead_days"])
    actual_lead   = max(1, promised_lead + int(np.random.randn() * 3))
    delivery_date = order_date + timedelta(days=actual_lead)
    delayed = 1 if actual_lead > promised_lead + 2 else 0
    order_rows.append({
        "order_id":           f"ORD{str(order_id).zfill(4)}",
        "supplier_id":        sup["supplier_id"],
        "product_id":         prod["product_id"],
        "order_date":         order_date.strftime("%Y-%m-%d"),
        "delivery_date":      delivery_date.strftime("%Y-%m-%d"),
        "promised_lead_days": promised_lead,
        "actual_lead_days":   actual_lead,
        "delayed_flag":       delayed,
        "quantity_ordered":   np.random.randint(100, 1000),
        "total_cost":         round(np.random.randint(100, 1000) * prod["unit_cost"], 2),
    })
    order_id += 1
orders = pd.DataFrame(order_rows)
orders.to_csv("data/supplier_orders.csv", index=False)

print("All datasets generated successfully:")
print(f"  products.csv        -> {len(products)} rows")
print(f"  suppliers.csv       -> {len(suppliers)} rows")
print(f"  sales.csv           -> {len(sales)} rows")
print(f"  inventory.csv       -> {len(inventory)} rows")
print(f"  supplier_orders.csv -> {len(orders)} rows")
