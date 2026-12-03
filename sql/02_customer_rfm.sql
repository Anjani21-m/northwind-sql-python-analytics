--Ticket 2: Customer Segmentation & Retention (sql/02_customer_rfm.sql)

--Tasks to Write:

--Customer Lifetime Summary: 
--List every customer (including any who have never placed an order), their total order count, total net spend, 
--and days elapsed since their last order relative to the latest OrderDate in the database. (Hint: LEFT JOIN + DATEDIFF)

select 
t1.CustomerID,
count(distinct t2.OrderID) as order_count, 
COALESCE(sum(Quantity*UnitPrice*(1-Discount)),0) as net_spend,
DATEDIFF(day, max(OrderDate), (SELECT MAX(OrderDate) FROM Orders)) AS DaysDiff
from Customers t1
left join Orders t2 on t1.CustomerID=t2.CustomerID
left join [Order Details] t3 on t2.OrderID=t3.OrderID
group by t1.CustomerID
order by order_count;


--Customer Tiering: 
--Group customers into custom segments(VIP, At-Risk High Value, Regular, Dormant, Never Ordered) using 
--conditional logic (CASE WHEN), and count how many customers fall into each tier.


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
        order_count,
        net_spend,
        DaysDiff,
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
ORDER BY customer_count DESC;



--Top Spending Country per Region/Market: Rank customers within each Country by total spend to identify the #1 buyer in every country.

with ranked_country as(
select 
t1.CustomerID,
Country,
sum(Quantity*UnitPrice*(1-Discount)) as total,
DENSE_RANK()over(partition by country order by sum(Quantity*UnitPrice*(1-Discount)) desc) as ranked_country
from Orders t1 
join [Order Details] t2 on t1.OrderID=t2.OrderID
join Customers t3 on t1.CustomerID=t3.CustomerID
group by t1.CustomerID,Country
) 
select * from ranked_country
where ranked_country =1
order by total desc;
