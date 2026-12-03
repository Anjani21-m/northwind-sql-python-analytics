--Ticket 1: Revenue & Product Performance

--Category Revenue Share: Calculate total net revenue (Quantity * UnitPrice * (1 - Discount)) for each category, 
--along with what percentage of total company revenue each category represents. (Hint: window SUM(...) OVER())
 
with product_rev as (
select 
CategoryName,
sum(Quantity*t1.UnitPrice*(1-Discount)) as cat_rev
from [Order Details] t1
join Products t2 on t1.ProductID=t2.ProductID
join Categories t4 on t4.CategoryID=t2.CategoryID
group by CategoryName
)
select 
CategoryName ,cat_rev,
(cat_rev *100)/sum(cat_rev)over() as cat_percent
from product_rev;


--Monthly Revenue & MoM Growth: Group net revenue by Year and Month, and
--calculate the Month-over-Month percentage change compared to the previous month. (Hint: CTE + LAG())

with rev_growth as (
select 
month(OrderDate) as month,
year(OrderDate) as year, 
sum(Quantity*UnitPrice*(1-Discount)) as revenue
from [Order Details] t1 
join Orders t2 on t1.OrderID= t2.OrderID
group by month(OrderDate),year(OrderDate) 
),
lagged_rev as (
select month,year,revenue,
lag(revenue) over(order by year asc,month asc ) as prev_month_rev
from rev_growth
)
select 
month ,year,
round(revenue,2) as revenue, 
ROUND(prev_month_rev,2) AS prev_month_rev,
round(((revenue-prev_month_rev)*100.0/prev_month_rev),2) as mom_growth
from lagged_rev
ORDER BY year, month;



--Top 3 Products per Category: 
--Rank products within each category by net revenue and filter down to only the top 3 per category. (Hint: CTE + DENSE_RANK())

with product_per_cat as (
select 
ProductName,
CategoryName,
sum(Quantity*t3.UnitPrice*(1-Discount)) as product_sales,
DENSE_RANK()over(partition by CategoryName order by sum(Quantity*t3.UnitPrice*(1-Discount)) desc) ranked_prod
from Products t1 
join Categories  t2 on t1.CategoryID=t2.CategoryID
join [Order Details] t3 on t1.ProductID=t3.ProductID
group by ProductName,CategoryName
)
select * from product_per_cat
where ranked_prod<=3