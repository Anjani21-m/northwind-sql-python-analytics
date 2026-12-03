--Ticket 3: Sales Team & Discounting KPIs (sql/03_sales_team_kpi.sql)
--Tables: Employees, Orders, [Order Details], EmployeeTerritories, Territories, Region

--Tasks to Write:

--Employee Sales Leaderboard: 
--Rank employees by total net revenue generated, total orders handled, and average order value (AOV).

select 
t3.FirstName + ' ' + t3.LastName AS employee_name,
t1.EmployeeID,sum(Quantity*UnitPrice*(1-Discount)) as net_rev,
count(distinct t1.OrderID) as tot_orders,
(sum(Quantity*UnitPrice*(1-Discount))/count(distinct t1.OrderID)) as AOV,
DENSE_RANK() OVER (ORDER BY SUM(Quantity * UnitPrice * (1 - Discount)) DESC) AS sales_rank
from Orders t1 
join [Order Details] t2 on t1.OrderID=t2.OrderID
join Employees t3 on t1.EmployeeID=t3.EmployeeID
group by t1.EmployeeID,t3.FirstName, t3.LastName
order by net_rev desc;



--Discount Impact Check: 
--Calculate each employee's average discount percentage given (AVG(Discount)) alongside their net revenue to see whether top sellers rely on 
--heavy discounting or full-price sales.

select 
t3.FirstName + ' ' + t3.LastName AS employee_name,
t1.EmployeeID,
sum(Quantity*UnitPrice*(1-Discount)) as net_rev,
ROUND(AVG(Discount) * 100, 2) AS avg_discount_pct
from Orders t1 
join [Order Details] t2 on t1.OrderID=t2.OrderID
join Employees t3 on t1.EmployeeID=t3.EmployeeID
group by t1.EmployeeID,t3.FirstName, t3.LastName
order by net_rev desc;



--Regional Coverage: 
--Join through EmployeeTerritories → Territories → Region to count how many distinct territories and regions each employee covers.

select 
EmployeeID,
count(distinct t1.TerritoryID) as territory_count,
count(distinct t3.RegionID) as region_count 
from EmployeeTerritories t1
join Territories t2 on t1.TerritoryID=t2.TerritoryID
join Region t3 on t2.RegionID=t3.RegionID
group by EmployeeID;