-- =============================================================================
-- CAMPUS THRIFT MARKETPLACE - DATABASE VIEWS
-- Database Management Systems (DBMS) Project
-- Target Database: MySQL 8.0+
-- =============================================================================

USE campus_thrift_db;

-- Drop views if they exist to allow clean creation
DROP VIEW IF EXISTS view_active_product_catalog;
DROP VIEW IF EXISTS view_order_details;
DROP VIEW IF EXISTS view_student_seller_ratings;
DROP VIEW IF EXISTS view_unread_notifications;
DROP VIEW IF EXISTS view_admin_metrics;
DROP VIEW IF EXISTS view_conversation_summaries;

-- =============================================================================
-- 1. VIEW_ACTIVE_PRODUCT_CATALOG
-- Aggregates product listings with category, primary photo, and seller profile
-- Used for the main marketplace browsing, search, and filtering pages
-- =============================================================================
CREATE VIEW view_active_product_catalog AS
SELECT 
    p.product_id,
    p.title AS product_title,
    p.description AS product_description,
    p.price,
    p.item_condition,
    p.status AS product_status,
    p.created_at AS listed_date,
    c.category_id,
    c.category_name,
    sp.full_name AS seller_name,
    sp.roll_number AS seller_roll_number,
    d.department_code AS seller_department,
    sp.academic_year AS seller_year,
    img.image_url AS primary_image_url
FROM products p
JOIN categories c ON p.category_id = c.category_id
JOIN student_profiles sp ON p.seller_id = sp.user_id
JOIN departments d ON sp.department_id = d.department_id
LEFT JOIN product_images img ON p.product_id = img.product_id AND img.is_primary = TRUE
WHERE p.status = 'available';

-- =============================================================================
-- 2. VIEW_ORDER_DETAILS
-- Unifies order reservations, line items, buyer details, and seller details
-- Used for student order history and transaction tracking
-- =============================================================================
CREATE VIEW view_order_details AS
SELECT 
    o.order_id,
    o.order_number,
    o.order_status,
    o.total_amount,
    o.created_at AS order_date,
    b_profile.full_name AS buyer_name,
    b_profile.roll_number AS buyer_roll_number,
    b_dept.department_code AS buyer_department,
    s_profile.full_name AS seller_name,
    s_profile.roll_number AS seller_roll_number,
    s_dept.department_code AS seller_department,
    p.product_id,
    p.title AS product_title,
    oi.agreed_price
FROM orders o
JOIN users b_user ON o.buyer_id = b_user.user_id
JOIN student_profiles b_profile ON b_user.user_id = b_profile.user_id
JOIN departments b_dept ON b_profile.department_id = b_dept.department_id
JOIN users s_user ON o.seller_id = s_user.user_id
JOIN student_profiles s_profile ON s_user.user_id = s_profile.user_id
JOIN departments s_dept ON s_profile.department_id = s_dept.department_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id;

-- =============================================================================
-- 3. VIEW_STUDENT_SELLER_RATINGS
-- Computes aggregated performance metrics and average star ratings per student
-- Displays peer reputation score on student profiles
-- =============================================================================
CREATE VIEW view_student_seller_ratings AS
SELECT 
    sp.user_id,
    sp.full_name,
    sp.roll_number,
    d.department_code,
    COUNT(DISTINCT p.product_id) AS total_listings_posted,
    COUNT(DISTINCT CASE WHEN p.status = 'sold' THEN p.product_id END) AS total_items_sold,
    COUNT(r.review_id) AS total_reviews_received,
    COALESCE(ROUND(AVG(r.rating), 2), 0.00) AS average_rating
FROM student_profiles sp
JOIN departments d ON sp.department_id = d.department_id
LEFT JOIN products p ON sp.user_id = p.seller_id
LEFT JOIN reviews r ON sp.user_id = r.reviewee_id
GROUP BY sp.user_id, sp.full_name, sp.roll_number, d.department_code;

-- =============================================================================
-- 4. VIEW_UNREAD_NOTIFICATIONS
-- Formats real-time unread alerts with user identifiers and readable timestamps
-- =============================================================================
CREATE VIEW view_unread_notifications AS
SELECT 
    n.notification_id,
    n.user_id,
    u.email AS user_email,
    n.title,
    n.message,
    n.notification_type,
    n.reference_id,
    n.created_at AS alert_time
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.is_read = FALSE;

-- =============================================================================
-- 5. VIEW_CONVERSATION_SUMMARIES
-- Summarizes chat threads with product titles, participant names, and message count
-- =============================================================================
CREATE VIEW view_conversation_summaries AS
SELECT 
    c.conversation_id,
    p.product_id,
    p.title AS product_title,
    p.status AS product_status,
    bp.full_name AS buyer_name,
    sp.full_name AS seller_name,
    COUNT(m.message_id) AS total_messages_exchanged,
    MAX(m.sent_at) AS last_message_time
FROM conversations c
JOIN products p ON c.product_id = p.product_id
JOIN student_profiles bp ON c.buyer_id = bp.user_id
JOIN student_profiles sp ON c.seller_id = sp.user_id
LEFT JOIN messages m ON c.conversation_id = m.conversation_id
GROUP BY 
    c.conversation_id, 
    p.product_id, 
    p.title, 
    p.status, 
    bp.full_name, 
    sp.full_name;

-- =============================================================================
-- 6. VIEW_ADMIN_METRICS
-- High-level institutional statistics for the college administrator dashboard
-- =============================================================================
CREATE VIEW view_admin_metrics AS
SELECT 
    (SELECT COUNT(*) FROM users WHERE role_id = (SELECT role_id FROM roles WHERE role_name = 'student')) AS total_students_registered,
    (SELECT COUNT(*) FROM users WHERE is_verified = TRUE AND role_id = (SELECT role_id FROM roles WHERE role_name = 'student')) AS verified_students,
    (SELECT COUNT(*) FROM products) AS total_products_listed,
    (SELECT COUNT(*) FROM products WHERE status = 'available') AS active_listings_count,
    (SELECT COUNT(*) FROM products WHERE status = 'sold') AS products_sold_count,
    (SELECT COUNT(*) FROM orders WHERE order_status = 'completed') AS completed_orders_count,
    (SELECT COALESCE(SUM(total_amount), 0.00) FROM orders WHERE order_status = 'completed') AS total_thrift_value_exchanged;
