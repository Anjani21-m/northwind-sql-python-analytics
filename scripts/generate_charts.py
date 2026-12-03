import os
import pyodbc
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# 1. CONFIGURATION (Verify SERVER & DATABASE)
# ==========================================
SERVER = r"localhost\SQLEXPRESS"   # Change to r"DESKTOP-H7GQLEO\SQLEXPRESS" or "localhost" if needed
DATABASE = "Northwind"             # Change to "NORTHWND" if your DB is named NORTHWND
DRIVER = "ODBC Driver 17 for SQL Server"

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# Set consistent visual styling
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"


def get_connection():
    conn_str = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def plot_category_and_monthly_revenue(conn):
    """Chart 1: Category Revenue Share & Monthly Revenue Trend (from 01_revenue_analysis.sql)"""
    cat_query = """
    WITH product_rev AS (
        SELECT
            CategoryName,
            SUM(Quantity * t1.UnitPrice * (1 - Discount)) AS cat_rev
        FROM [Order Details] t1
        JOIN Products t2 ON t1.ProductID = t2.ProductID
        JOIN Categories t4 ON t4.CategoryID = t2.CategoryID
        GROUP BY CategoryName
    )
    SELECT
        CategoryName,
        cat_rev,
        (cat_rev * 100.0) / SUM(cat_rev) OVER() AS cat_percent
    FROM product_rev
    ORDER BY cat_rev DESC;
    """

    monthly_query = """
    SELECT
        YEAR(OrderDate) AS year,
        MONTH(OrderDate) AS month,
        SUM(Quantity * UnitPrice * (1 - Discount)) AS revenue
    FROM [Order Details] t1
    JOIN Orders t2 ON t1.OrderID = t2.OrderID
    GROUP BY YEAR(OrderDate), MONTH(OrderDate)
    ORDER BY year, month;
    """

    df_cat = pd.read_sql(cat_query, conn)
    df_mon = pd.read_sql(monthly_query, conn)
    df_mon["period"] = (
        df_mon["year"].astype(str) + "-" + df_mon["month"].astype(str).str.zfill(2)
    )

    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

    # Left subplot: Revenue by Category
    sns.barplot(
        data=df_cat,
        x="cat_rev",
        y="CategoryName",
        palette="Blues_r",
        ax=axes[0],
        hue="CategoryName",
        legend=False,
    )
    axes[0].set_title("Net Revenue & Share by Product Category", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Net Revenue ($)")
    axes[0].set_ylabel("")
    for idx, row in df_cat.iterrows():
        axes[0].text(
            row["cat_rev"] + 2500,
            idx,
            f"${row['cat_rev']:,.0f} ({row['cat_percent']:.1f}%)",
            va="center",
            fontsize=9,
        )
    axes[0].set_xlim(0, df_cat["cat_rev"].max() * 1.28)

    # Right subplot: Monthly Revenue Trend
    sns.lineplot(
        data=df_mon,
        x="period",
        y="revenue",
        marker="o",
        linewidth=2.5,
        color="#1f77b4",
        ax=axes[1],
    )
    axes[1].set_title("Monthly Net Revenue Trend", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("Year-Month")
    axes[1].set_ylabel("Net Revenue ($)")
    axes[1].tick_params(axis="x", rotation=45)

    plt.tight_layout()
    out_path = os.path.join(ASSETS_DIR, "01_revenue_overview.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def plot_customer_rfm_segments(conn):
    """Chart 2: Customer RFM Segmentation & Revenue Contribution (from 02_customer_rfm.sql)"""
    rfm_query = """
    WITH tiering AS (
        SELECT
            t1.CustomerID,
            COUNT(DISTINCT t2.OrderID) AS order_count,
            COALESCE(SUM(t3.Quantity * t3.UnitPrice * (1 - t3.Discount)), 0) AS net_spend,
            DATEDIFF(day, MAX(t2.OrderDate), (SELECT MAX(OrderDate) FROM Orders)) AS DaysDiff
        FROM Customers t1
        LEFT JOIN Orders t2 ON t1.CustomerID = t2.CustomerID
        LEFT JOIN [Order Details] t3 ON t2.OrderID = t3.OrderID
        GROUP BY t1.CustomerID
    ),
    segmented AS (
        SELECT
            CustomerID,
            net_spend,
            CASE
                WHEN order_count = 0 THEN 'Never Ordered'
                WHEN net_spend >= 20000 AND DaysDiff <= 90 THEN 'VIP'
                WHEN net_spend >= 20000 AND DaysDiff > 90 THEN 'At-Risk High Value'
                WHEN DaysDiff > 180 THEN 'Dormant'
                ELSE 'Regular'
            END AS customer_segment
        FROM tiering
    )
    SELECT
        customer_segment,
        COUNT(CustomerID) AS customer_count,
        ROUND(SUM(net_spend), 2) AS total_segment_revenue
    FROM segmented
    GROUP BY customer_segment
    ORDER BY total_segment_revenue DESC;
    """

    df_rfm = pd.read_sql(rfm_query, conn)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    sns.barplot(
        data=df_rfm,
        x="customer_segment",
        y="customer_count",
        palette="viridis",
        ax=axes[0],
        hue="customer_segment",
        legend=False,
    )
    axes[0].set_title("Customer Count by RFM Tier", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Number of Customers")
    axes[0].tick_params(axis="x", rotation=20)
    for idx, row in df_rfm.iterrows():
        axes[0].text(idx, row["customer_count"] + 0.8, str(int(row["customer_count"])), ha="center", fontsize=10)

    sns.barplot(
        data=df_rfm,
        x="customer_segment",
        y="total_segment_revenue",
        palette="magma",
        ax=axes[1],
        hue="customer_segment",
        legend=False,
    )
    axes[1].set_title("Total Revenue Contribution by RFM Tier", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Total Revenue ($)")
    axes[1].tick_params(axis="x", rotation=20)
    for idx, row in df_rfm.iterrows():
        axes[1].text(
            idx,
            row["total_segment_revenue"] + 8000,
            f"${row['total_segment_revenue']:,.0f}",
            ha="center",
            fontsize=9,
        )

    plt.tight_layout()
    out_path = os.path.join(ASSETS_DIR, "02_customer_rfm_tiers.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def plot_sales_team_performance(conn):
    """Chart 3: Sales Team Net Revenue vs. Average Discount Rate (from 03_sales_team_kpi.sql)"""
    sales_query = """
    SELECT
        t3.FirstName + ' ' + t3.LastName AS employee_name,
        SUM(Quantity * UnitPrice * (1 - Discount)) AS net_rev,
        COUNT(DISTINCT t1.OrderID) AS tot_orders,
        ROUND(AVG(Discount) * 100, 2) AS avg_discount_pct
    FROM Orders t1
    JOIN [Order Details] t2 ON t1.OrderID = t2.OrderID
    JOIN Employees t3 ON t1.EmployeeID = t3.EmployeeID
    GROUP BY t1.EmployeeID, t3.FirstName, t3.LastName
    ORDER BY net_rev DESC;
    """

    df_sales = pd.read_sql(sales_query, conn)

    fig, ax1 = plt.subplots(figsize=(11, 5.5))

    sns.barplot(
        data=df_sales,
        x="employee_name",
        y="net_rev",
        color="#2b5c8f",
        alpha=0.88,
        ax=ax1,
        label="Net Revenue ($)",
    )
    ax1.set_title("Sales Representative Net Revenue vs. Avg Discount %", fontsize=13, fontweight="bold")
    ax1.set_xlabel("Sales Representative")
    ax1.set_ylabel("Net Revenue ($)", color="#2b5c8f")
    ax1.tick_params(axis="x", rotation=25)

    ax2 = ax1.twinx()
    ax2.plot(
        df_sales["employee_name"],
        df_sales["avg_discount_pct"],
        color="#d95f02",
        marker="o",
        linewidth=2.5,
        label="Avg Discount (%)",
    )
    ax2.set_ylabel("Average Discount (%)", color="#d95f02")
    ax2.set_ylim(0, df_sales["avg_discount_pct"].max() * 1.35)
    ax2.grid(False)

    plt.tight_layout()
    out_path = os.path.join(ASSETS_DIR, "03_sales_team_kpis.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def plot_shipping_sla(conn):
    """Chart 4: Shipping Carrier Lead Time & Late Shipment Rate (from 04_shipping_ops.sql)"""
    shipping_query = """
    SELECT
        s.CompanyName AS shipper_name,
        COUNT(o.OrderID) AS total_shipped_orders,
        ROUND(AVG(CAST(DATEDIFF(day, o.OrderDate, o.ShippedDate) AS FLOAT)), 2) AS avg_lead_time_days,
        ROUND(100.0 * SUM(CASE WHEN o.ShippedDate > o.RequiredDate THEN 1 ELSE 0 END) / COUNT(o.OrderID), 2) AS late_shipment_pct
    FROM Orders o
    JOIN Shippers s ON o.ShipVia = s.ShipperID
    WHERE o.ShippedDate IS NOT NULL
    GROUP BY s.CompanyName
    ORDER BY late_shipment_pct ASC;
    """

    df_ship = pd.read_sql(shipping_query, conn)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))

    sns.barplot(
        data=df_ship,
        x="shipper_name",
        y="avg_lead_time_days",
        palette="crest",
        ax=axes[0],
        hue="shipper_name",
        legend=False,
    )
    axes[0].set_title("Average Shipping Lead Time (Days)", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Avg Days (Order to Ship)")
    for idx, row in df_ship.iterrows():
        axes[0].text(idx, row["avg_lead_time_days"] + 0.15, f"{row['avg_lead_time_days']:.2f}d", ha="center")

    sns.barplot(
        data=df_ship,
        x="shipper_name",
        y="late_shipment_pct",
        palette="flare",
        ax=axes[1],
        hue="shipper_name",
        legend=False,
    )
    axes[1].set_title("Late Shipment Percentage (%)", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Late Orders (%)")
    for idx, row in df_ship.iterrows():
        axes[1].text(idx, row["late_shipment_pct"] + 0.15, f"{row['late_shipment_pct']:.2f}%", ha="center")

    plt.tight_layout()
    out_path = os.path.join(ASSETS_DIR, "04_shipping_sla_ops.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    print("Connecting to SQL Server...")
    with get_connection() as connection:
        plot_category_and_monthly_revenue(connection)
        plot_customer_rfm_segments(connection)
        plot_sales_team_performance(connection)
        plot_shipping_sla(connection)
    print("All charts successfully generated in assets/!")