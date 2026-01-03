-- Query 1: Top 20 products per store
SELECT s.name AS store, p.name AS product, SUM(pi.quantity) AS total_sold
FROM PurchaseItems pi
JOIN Purchases pu ON pi.purchase_id = pu.purchase_id
JOIN Products p ON pi.product_id = p.product_id
JOIN Stores s ON pu.store_id = s.store_id
GROUP BY pu.store_id, pi.product_id
ORDER BY pu.store_id, total_sold DESC
LIMIT 100;  -- Shows top products across all stores

-- Query 2: Top 20 products per state
SELECT s.state, p.name AS product, SUM(pi.quantity) AS total_sold
FROM PurchaseItems pi
JOIN Purchases pu ON pi.purchase_id = pu.purchase_id
JOIN Products p ON pi.product_id = p.product_id
JOIN Stores s ON pu.store_id = s.store_id
GROUP BY s.state, pi.product_id
ORDER BY s.state, total_sold DESC;

-- Query 3: Top 5 stores with most sales this year
SELECT s.name AS store, s.state, SUM(pu.total) AS total_sales
FROM Purchases pu
JOIN Stores s ON pu.store_id = s.store_id
WHERE YEAR(pu.purchase_date) = YEAR(CURDATE())
GROUP BY pu.store_id
ORDER BY total_sales DESC
LIMIT 5;

-- Query 4: Stores where Coke outsells Pepsi
SELECT s.store_id, s.name AS store, s.state,
       COALESCE(SUM(CASE WHEN p.name LIKE '%Coca-Cola%' OR p.name LIKE '%Coke%' THEN pi.quantity ELSE 0 END), 0) AS coke_sales,
       COALESCE(SUM(CASE WHEN p.name LIKE '%Pepsi%' THEN pi.quantity ELSE 0 END), 0) AS pepsi_sales
FROM Stores s
LEFT JOIN Purchases pu ON s.store_id = pu.store_id
LEFT JOIN PurchaseItems pi ON pu.purchase_id = pi.purchase_id
LEFT JOIN Products p ON pi.product_id = p.product_id
GROUP BY s.store_id
HAVING coke_sales > pepsi_sales
ORDER BY (coke_sales - pepsi_sales) DESC;

-- Query 5: Top 3 product types bought with milk (co-purchases)
SELECT pt.name AS product_type, COUNT(DISTINCT pu.purchase_id) AS co_purchases
FROM Purchases pu
JOIN PurchaseItems pi_milk ON pu.purchase_id = pi_milk.purchase_id
JOIN Products p_milk ON pi_milk.product_id = p_milk.product_id
JOIN PurchaseItems pi_other ON pu.purchase_id = pi_other.purchase_id
JOIN Products p_other ON pi_other.product_id = p_other.product_id
JOIN ProductTypeAssignments pta ON p_other.product_id = pta.product_id
JOIN ProductTypes pt ON pta.type_id = pt.type_id
WHERE p_milk.name LIKE '%Milk%' 
  AND p_other.product_id != p_milk.product_id
GROUP BY pt.type_id
ORDER BY co_purchases DESC
LIMIT 3;