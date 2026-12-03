--Ticket 4: Supply Chain & Shipping Operations (sql/04_shipping_ops.sql)
--Tables: Orders, Shippers, Suppliers, Products

--Tasks to Write:

--Carrier SLA Performance: 
--For each shipper (ShipVia), calculate total shipped orders, average shipping lead time in days (OrderDate to ShippedDate),
--and the percentage of orders shipped late (ShippedDate > RequiredDate).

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


--Unshipped / Pending Orders Audit: 
--Find any orders where ShippedDate IS NULL and inspect their customer, order date, and freight cost.

SELECT 
    o.OrderID,
    c.CompanyName AS customer_name,
    o.OrderDate,
    o.Freight
FROM Orders o
JOIN Customers c ON o.CustomerID = c.CustomerID
WHERE o.ShippedDate IS NULL
ORDER BY o.OrderDate ASC;


--Inventory Reorder Alert: 
--Check Products to identify items where UnitsInStock + UnitsOnOrder <= ReorderLevel (and Discontinued = 0), 
--listing their Supplier contact info for restocking.

SELECT 
    p.ProductName,
    p.UnitsInStock,
    p.UnitsOnOrder,
    p.ReorderLevel,
    s.CompanyName AS supplier_name,
    s.ContactName,
    s.Phone
FROM Products p
JOIN Suppliers s ON p.SupplierID = s.SupplierID
WHERE (p.UnitsInStock + p.UnitsOnOrder) <= p.ReorderLevel
  AND p.Discontinued = 0
ORDER BY p.UnitsInStock ASC;