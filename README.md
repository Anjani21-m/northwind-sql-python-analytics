# Northwind Traders — SQL & Python Business Analytics

End-to-end business analytics project exploring revenue performance, customer retention (RFM), sales team KPIs, and supply chain operations on the Microsoft Northwind database using **T-SQL (SQL Server)** and **Python (`pyodbc`, `pandas`, `matplotlib`, `seaborn`)**.

---

## Repository Structure

```text
northwind-sql-python-analytics/
├── sql/
│   ├── 01_revenue_analysis.sql     # Category share, monthly revenue & MoM growth, top 3 products/category
│   ├── 02_customer_rfm.sql         # Customer lifetime summary, RFM segmentation, #1 buyer per country
│   ├── 03_sales_team_kpi.sql       # Employee sales leaderboard, discount impact, territory/region coverage
│   └── 04_shipping_ops.sql         # Carrier SLA lead time & late %, pending orders audit, reorder alerts
├── scripts/
│   └── generate_charts.py          # Connects to SQL Server via pyodbc and exports charts to assets/
├── assets/
│   ├── 01_revenue_overview.png
│   ├── 02_customer_rfm_tiers.png
│   ├── 03_sales_team_kpis.png
│   └── 04_shipping_sla_ops.png
├── requirements.txt
└── README.md