-- =============================================================================
-- CAMPUS THRIFT MARKETPLACE - DBMS DEMONSTRATION QUERIES
-- Database Management Systems (DBMS) Project
-- Target Database: MySQL 8.0+
-- Demonstrates: WHERE, ORDER BY, GROUP BY, HAVING, Aggregations, Joins,
-- Subqueries (IN, EXISTS, Correlated), and MySQL 8 Window Functions.
-- =============================================================================

USE campus_thrift_db;

-- =============================================================================
-- QUERY 1: Catalog Search with Filtering and Multi-Column Sorting
-- Concept: WHERE (multiple conditions) + ORDER BY
-- Purpose: Find available textbooks and study guides priced under 600 INR,
-- sorted primarily by price (lowest first) and secondarily by newest listing.
-- =============================================================================
SELECT 
    p.product_id,
    p.title,
    p.price,
    p.item_condition,
    p.created_at
FROM products p
WHERE p.category_id = 1 
  AND p.status = 'available'
  AND p.price <= 600.00
ORDER BY p.price ASC, p.created_at DESC;

-- =============================================================================
-- QUERY 2: Multi-Table Inner Join
-- Concept: Multi-table INNER JOIN across 4 tables
-- Purpose: Display product listings along with the seller's full name, roll number,
-- academic department, and category name for the frontend catalog feed.
-- =============================================================================
SELECT 
    p.product_id,
    p.title AS product_name,
    c.category_name,
    sp.full_name AS seller_name,
    sp.roll_number,
    d.department_code,
    p.price,
    p.item_condition
FROM products p
JOIN categories c ON p.category_id = c.category_id
JOIN student_profiles sp ON p.seller_id = sp.user_id
JOIN departments d ON sp.department_id = d.department_id
WHERE p.status = 'available';

-- =============================================================================
-- QUERY 3: Category Price Statistics
-- Concept: GROUP BY with Aggregate Functions (COUNT, MIN, MAX, AVG)
-- Purpose: Analyze pricing trends per category to help students price their items.
-- =============================================================================
SELECT 
    c.category_id,
    c.category_name,
    COUNT(p.product_id) AS total_items_listed,
    MIN(p.price) AS min_price,
    ROUND(AVG(p.price), 2) AS average_price,
    MAX(p.price) AS max_price
FROM categories c
LEFT JOIN products p ON c.category_id = p.category_id
GROUP BY c.category_id, c.category_name
ORDER BY total_items_listed DESC;

-- =============================================================================
-- QUERY 4: High-Value Categories Filter
-- Concept: GROUP BY with HAVING Clause
-- Purpose: Find categories that have an average item price exceeding 400 INR
-- and contain at least 2 listed items.
-- =============================================================================
SELECT 
    c.category_name,
    COUNT(p.product_id) AS item_count,
    ROUND(AVG(p.price), 2) AS average_price
FROM categories c
JOIN products p ON c.category_id = p.category_id
GROUP BY c.category_id, c.category_name
HAVING COUNT(p.product_id) >= 2 AND AVG(p.price) > 400.00
ORDER BY average_price DESC;

-- =============================================================================
-- QUERY 5: Student Seller Activity Analysis
-- Concept: LEFT OUTER JOIN with Aggregation
-- Purpose: List every registered student and count their total active listings,
-- including students who have not yet listed any items for sale.
-- =============================================================================
SELECT 
    sp.user_id,
    sp.full_name,
    sp.roll_number,
    d.department_code,
    COUNT(p.product_id) AS active_listings_count
FROM student_profiles sp
JOIN departments d ON sp.department_id = d.department_id
LEFT JOIN products p ON sp.user_id = p.seller_id AND p.status = 'available'
GROUP BY sp.user_id, sp.full_name, sp.roll_number, d.department_code
ORDER BY active_listings_count DESC, sp.full_name ASC;

-- =============================================================================
-- QUERY 6: Subquery with IN Operator
-- Concept: Nested Subquery with IN
-- Purpose: Retrieve all student buyers who have reserved or purchased items
-- belonging to the 'Calculators & Electronics' category.
-- =============================================================================
SELECT 
    sp.user_id,
    sp.full_name,
    sp.roll_number,
    u.email
FROM student_profiles sp
JOIN users u ON sp.user_id = u.user_id
WHERE sp.user_id IN (
    SELECT DISTINCT o.buyer_id
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    WHERE p.category_id = (SELECT category_id FROM categories WHERE category_name = 'Calculators & Electronics')
);

-- =============================================================================
-- QUERY 7: Correlated Subquery
-- Concept: Correlated Subquery (Row-by-row comparison against category average)
-- Purpose: Find products that are priced higher than the average price
-- of all products within their own respective category.
-- =============================================================================
SELECT 
    p1.product_id,
    p1.title,
    p1.category_id,
    p1.price,
    (SELECT ROUND(AVG(p2.price), 2) 
     FROM products p2 
     WHERE p2.category_id = p1.category_id) AS category_average_price
FROM products p1
WHERE p1.price > (
    SELECT AVG(p2.price)
    FROM products p2
    WHERE p2.category_id = p1.category_id
)
ORDER BY p1.category_id, p1.price DESC;

-- =============================================================================
-- QUERY 8: Subquery with EXISTS Operator
-- Concept: Subquery with EXISTS
-- Purpose: Find all student sellers who have received at least one formal
-- price negotiation offer on their posted products.
-- =============================================================================
SELECT 
    sp.user_id,
    sp.full_name,
    sp.roll_number,
    u.email
FROM student_profiles sp
JOIN users u ON sp.user_id = u.user_id
WHERE EXISTS (
    SELECT 1 
    FROM price_negotiations pn 
    WHERE pn.seller_id = sp.user_id
);

-- =============================================================================
-- QUERY 9: Campus Pickup Coordination Manifest
-- Concept: Multi-table JOIN combining Orders, Users, Schedules, and Locations
-- Purpose: Display upcoming confirmed or scheduled in-person handoffs with
-- exact campus meeting spot and landmark description.
-- =============================================================================
SELECT 
    ps.schedule_id,
    o.order_number,
    ps.scheduled_time,
    ps.status AS schedule_status,
    pl.location_name,
    pl.landmark_description,
    b_prof.full_name AS buyer_name,
    b_prof.roll_number AS buyer_roll,
    s_prof.full_name AS seller_name,
    s_prof.roll_number AS seller_roll
FROM pickup_schedules ps
JOIN orders o ON ps.order_id = o.order_id
JOIN pickup_locations pl ON ps.location_id = pl.location_id
JOIN student_profiles b_prof ON o.buyer_id = b_prof.user_id
JOIN student_profiles s_prof ON o.seller_id = s_prof.user_id
WHERE ps.status IN ('confirmed', 'proposed')
ORDER BY ps.scheduled_time ASC;

-- =============================================================================
-- QUERY 10: Dual-Role Student Verification
-- Concept: Self-Referential Analysis / Subqueries to enforce Requirement 8
-- Purpose: Identify all active students who have engaged as both a Buyer
-- (placed an order) and a Seller (received an order).
-- =============================================================================
SELECT 
    sp.user_id,
    sp.full_name,
    sp.roll_number,
    d.department_code,
    (SELECT COUNT(*) FROM orders WHERE buyer_id = sp.user_id) AS orders_placed_as_buyer,
    (SELECT COUNT(*) FROM orders WHERE seller_id = sp.user_id) AS orders_fulfilled_as_seller
FROM student_profiles sp
JOIN departments d ON sp.department_id = d.department_id
WHERE sp.user_id IN (SELECT DISTINCT buyer_id FROM orders)
  AND sp.user_id IN (SELECT DISTINCT seller_id FROM orders);

-- =============================================================================
-- QUERY 11: Department-Wise Thrift Exchange Summary
-- Concept: Aggregate functions with conditional CASE statements and SUM
-- Purpose: Provide college administration with total transaction value generated
-- by each academic department's sellers.
-- =============================================================================
SELECT 
    d.department_name,
    COUNT(DISTINCT p.product_id) AS total_department_listings,
    COUNT(DISTINCT CASE WHEN o.order_status = 'completed' THEN o.order_id END) AS completed_sales,
    COALESCE(SUM(CASE WHEN o.order_status = 'completed' THEN oi.agreed_price ELSE 0 END), 0.00) AS total_money_saved_or_traded
FROM departments d
JOIN student_profiles sp ON d.department_id = sp.department_id
LEFT JOIN products p ON sp.user_id = p.seller_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.order_id
GROUP BY d.department_id, d.department_name
ORDER BY total_money_saved_or_traded DESC;

-- =============================================================================
-- QUERY 12: Window Function - Price Ranking within Category
-- Concept: MySQL 8 Window Function (DENSE_RANK() OVER PARTITION BY)
-- Purpose: Ranks products by price within each category from most affordable to
-- most expensive, enabling the UI to surface budget-friendly student items.
-- =============================================================================
SELECT 
    c.category_name,
    p.title AS product_name,
    p.price,
    p.item_condition,
    DENSE_RANK() OVER (
        PARTITION BY p.category_id 
        ORDER BY p.price ASC
    ) AS affordability_rank
FROM products p
JOIN categories c ON p.category_id = c.category_id
WHERE p.status = 'available'
ORDER BY c.category_name, affordability_rank ASC;
