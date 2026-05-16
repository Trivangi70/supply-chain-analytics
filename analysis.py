import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")
os.makedirs("reports", exist_ok=True)

plt.rcParams.update({
    "font.family":     "DejaVu Sans",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":          True,
    "grid.alpha":         0.3,
    "axes.titlesize":     13,
    "axes.titleweight":   "bold",
    "axes.labelsize":     11,
})
PALETTE = ["#2E75B6", "#1F4E79", "#70AD47", "#ED7D31", "#FF0000", "#A9D18E"]

print("=" * 60)
print(" Enterprise Supply Chain Analytics System")
print("=" * 60)

print("\n[1/7] Loading datasets...")
products  = pd.read_csv("data/products.csv")
suppliers = pd.read_csv("data/suppliers.csv")
sales     = pd.read_csv("data/sales.csv",     parse_dates=["date"])
inventory = pd.read_csv("data/inventory.csv", parse_dates=["date"])
orders    = pd.read_csv("data/supplier_orders.csv", parse_dates=["order_date", "delivery_date"])
print(f"   Products: {len(products)} | Suppliers: {len(suppliers)}")
print(f"   Sales records: {len(sales):,} | Inventory snapshots: {len(inventory):,}")
print(f"   Supplier orders: {len(orders)}")

print("\n[2/7] Monthly revenue trend...")
sales["month"] = sales["date"].dt.to_period("M")
monthly = sales.groupby("month").agg(total_revenue=("revenue","sum"),total_units=("units_sold","sum")).reset_index()
monthly["month_str"] = monthly["month"].astype(str)
fig, ax1 = plt.subplots(figsize=(14, 5))
ax2 = ax1.twinx()
ax1.bar(monthly["month_str"], monthly["total_revenue"]/1e6, color=PALETTE[0], alpha=0.8, label="Revenue (M)")
ax2.plot(monthly["month_str"], monthly["total_units"], color=PALETTE[2], lw=2.5, marker="o", markersize=4, label="Units Sold")
ax1.set_xlabel("Month"); ax1.set_ylabel("Revenue (Millions)"); ax2.set_ylabel("Units Sold")
ax1.set_title("Monthly Revenue & Units Sold Trend")
ax1.tick_params(axis="x", rotation=45)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, labels1+labels2, loc="upper left")
plt.tight_layout(); plt.savefig("reports/01_monthly_revenue_trend.png", dpi=150); plt.close()
print("   Saved: reports/01_monthly_revenue_trend.png")

print("\n[3/7] Revenue by category...")
cat_sales = sales.merge(products[["product_id","category"]], on="product_id")
cat_rev = cat_sales.groupby("category")["revenue"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(cat_rev.index, cat_rev.values/1e6, color=PALETTE[:len(cat_rev)])
ax.set_xlabel("Total Revenue (Millions)"); ax.set_title("Total Revenue by Product Category")
for bar, val in zip(bars, cat_rev.values):
    ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2, f"{val/1e6:.1f}M", va="center", fontsize=10)
plt.tight_layout(); plt.savefig("reports/02_revenue_by_category.png", dpi=150); plt.close()
print("   Saved: reports/02_revenue_by_category.png")

print("\n[4/7] Inventory risk...")
inv_risk = inventory.groupby("product_id").agg(
    stockout_days=("stockout_flag","sum"),
    overstock_days=("overstock_flag","sum"),
    avg_stock=("stock_level","mean")
).reset_index().merge(products[["product_id","product_name","category"]], on="product_id")
top_stockout = inv_risk.nlargest(15, "stockout_days")
fig, ax = plt.subplots(figsize=(12, 6))
colors = [PALETTE[3] if d > 20 else PALETTE[0] for d in top_stockout["stockout_days"]]
ax.barh(top_stockout["product_name"], top_stockout["stockout_days"], color=colors)
ax.set_xlabel("Stockout Days"); ax.set_title("Top 15 High-Risk Products by Stockout Frequency")
plt.tight_layout(); plt.savefig("reports/03_stockout_risk_ranking.png", dpi=150); plt.close()
cat_risk = inv_risk.groupby("category")[["stockout_days","overstock_days"]].sum()
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(cat_risk)); w = 0.35
ax.bar(x-w/2, cat_risk["stockout_days"],  w, label="Stockout Days",  color=PALETTE[3])
ax.bar(x+w/2, cat_risk["overstock_days"], w, label="Overstock Days", color=PALETTE[0])
ax.set_xticks(x); ax.set_xticklabels(cat_risk.index, rotation=15)
ax.set_ylabel("Total Risk Days"); ax.set_title("Inventory Risk Matrix by Category"); ax.legend()
plt.tight_layout(); plt.savefig("reports/04_inventory_risk_matrix.png", dpi=150); plt.close()
print("   Saved: reports/03 and 04")

print("\n[5/7] Supplier reliability...")
sup_perf = orders.groupby("supplier_id").agg(
    total_orders=("order_id","count"),
    delayed_orders=("delayed_flag","sum"),
    avg_actual_lead=("actual_lead_days","mean"),
    avg_promised_lead=("promised_lead_days","mean")
).reset_index()
sup_perf["delay_rate"] = sup_perf["delayed_orders"]/sup_perf["total_orders"]*100
sup_perf = sup_perf.merge(suppliers[["supplier_id","supplier_name","region","reliability_score"]], on="supplier_id")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sup_sorted = sup_perf.sort_values("delay_rate", ascending=False)
clrs = [PALETTE[4] if r>40 else PALETTE[3] if r>25 else PALETTE[0] for r in sup_sorted["delay_rate"]]
axes[0].bar(sup_sorted["supplier_name"], sup_sorted["delay_rate"], color=clrs)
axes[0].set_ylabel("Delay Rate (%)"); axes[0].set_title("Supplier Delay Rate")
axes[0].tick_params(axis="x", rotation=30)
axes[1].scatter(sup_perf["reliability_score"], sup_perf["delay_rate"], s=sup_perf["total_orders"]*4, color=PALETTE[0], alpha=0.75)
for _, row in sup_perf.iterrows():
    axes[1].annotate(row["supplier_name"], (row["reliability_score"], row["delay_rate"]), textcoords="offset points", xytext=(5,3), fontsize=8)
axes[1].set_xlabel("Reliability Score"); axes[1].set_ylabel("Delay Rate (%)"); axes[1].set_title("Reliability vs Delay Rate")
plt.tight_layout(); plt.savefig("reports/05_supplier_reliability.png", dpi=150); plt.close()
print("   Saved: reports/05_supplier_reliability.png")

print("\n[6/7] Demand seasonality...")
sales["month_num"]  = sales["date"].dt.month
sales["month_name"] = sales["date"].dt.strftime("%b")
season = sales.groupby(["month_num","month_name"])["units_sold"].sum().reset_index().sort_values("month_num")
fig, ax = plt.subplots(figsize=(12, 5))
ax.fill_between(season["month_name"], season["units_sold"], color=PALETTE[0], alpha=0.25)
ax.plot(season["month_name"], season["units_sold"], color=PALETTE[0], lw=2.5, marker="o", markersize=7)
peak = season.loc[season["units_sold"].idxmax()]
ax.annotate(f'Peak: {peak["month_name"]}', xy=(peak["month_name"], peak["units_sold"]),
            xytext=(0,18), textcoords="offset points", ha="center", fontweight="bold", color=PALETTE[1],
            arrowprops=dict(arrowstyle="->", color=PALETTE[1]))
ax.set_xlabel("Month"); ax.set_ylabel("Units Sold"); ax.set_title("Demand Seasonality")
plt.tight_layout(); plt.savefig("reports/06_demand_seasonality.png", dpi=150); plt.close()
print("   Saved: reports/06_demand_seasonality.png")

print("\n[7/7] Restock recommendations...")
latest_inv = inventory.sort_values("date").groupby("product_id").last().reset_index()
avg_daily  = sales.groupby("product_id")["units_sold"].mean().reset_index()
avg_daily.columns = ["product_id","avg_daily_demand"]
restock = latest_inv.merge(avg_daily, on="product_id").merge(
    products[["product_id","product_name","category","unit_cost","reorder_point"]], on="product_id")
restock["days_until_stockout"] = (restock["stock_level"]/restock["avg_daily_demand"]).round(1)
restock["restock_urgency"] = pd.cut(restock["days_until_stockout"],
    bins=[-1,3,7,14,9999], labels=["Critical (<3d)","High (3-7d)","Medium (7-14d)","Safe (>14d)"])
restock["recommended_order_qty"] = (restock["avg_daily_demand"]*30).round(0).astype(int)
restock["estimated_cost"] = (restock["recommended_order_qty"]*restock["unit_cost"]).round(2)
cols_out = ["product_id","product_name","category","stock_level","days_until_stockout","restock_urgency","recommended_order_qty","estimated_cost"]
restock[cols_out].sort_values("days_until_stockout").to_csv("reports/restock_recommendations.csv", index=False)
urgency_counts = restock["restock_urgency"].value_counts().reindex(["Critical (<3d)","High (3-7d)","Medium (7-14d)","Safe (>14d)"])
fig, ax = plt.subplots(figsize=(9, 5))
colors_u = [PALETTE[4], PALETTE[3], "#FFD700", PALETTE[2]]
ax.bar(urgency_counts.index, urgency_counts.values, color=colors_u, edgecolor="white")
ax.set_ylabel("Number of Products"); ax.set_title("Restock Urgency Dashboard")
for i, v in enumerate(urgency_counts.values):
    ax.text(i, v+0.3, str(v), ha="center", fontweight="bold")
plt.tight_layout(); plt.savefig("reports/07_restock_urgency_dashboard.png", dpi=150); plt.close()
print("   Saved: reports/07_restock_urgency_dashboard.png")

print("\n" + "="*60)
print(" ANALYSIS COMPLETE")
print("="*60)
total_rev = sales["revenue"].sum()
critical  = (restock["restock_urgency"] == "Critical (<3d)").sum()
worst_sup = sup_perf.loc[sup_perf["delay_rate"].idxmax(), "supplier_name"]
print(f"  Total Revenue    : {total_rev:,.0f}")
print(f"  Critical Restock : {critical} products")
print(f"  Worst Supplier   : {worst_sup}")
print("="*60)
