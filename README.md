\# Northwind Traders — SQL Business Analytics



End-to-end SQL analytics project exploring revenue performance, customer retention (RFM), sales team KPIs, and supply chain operations on the Microsoft Northwind database using T-SQL (SQL Server).



\## Repository Structure

\- `sql/01\_revenue\_analysis.sql` — Category revenue share, monthly revenue \& MoM growth, and top 3 products per category.

\- `sql/02\_customer\_rfm.sql` — Customer lifetime summary, RFM-style tier segmentation (`VIP`, `At-Risk High Value`, `Regular`, `Dormant`, `Never Ordered`), and #1 buyer per country.

\- `sql/03\_sales\_team\_kpi.sql` — Sales rep leaderboard (net revenue, distinct orders, AOV), territory \& region coverage, and discount impact analysis.

\- `sql/04\_shipping\_ops.sql` — Carrier SLA performance (average lead time \& late shipment rate), pending/unshipped orders audit, and inventory reorder alerts.



\## Key SQL Techniques Used

\- Common Table Expressions (CTEs) \& multi-step query pipelines

\- Window Functions (`DENSE\_RANK`, `LAG`, `SUM() OVER`)

\- Conditional segmentation (`CASE WHEN`) \& null handling (`COALESCE`)

\- Multi-table joins (`INNER JOIN`, `LEFT JOIN`) \& date calculations (`DATEDIFF`)

