-- =============================================================================
-- CAMPUS THRIFT MARKETPLACE - DATABASE SCHEMA DDL
-- Database Management Systems (DBMS) Project
-- Target Database: MySQL 8.0+
-- Database Tool: MySQL Workbench / MySQL Server CLI
-- =============================================================================

-- Create the database if it doesn't already exist
CREATE DATABASE IF NOT EXISTS campus_thrift_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE campus_thrift_db;

-- Temporarily disable foreign key checks for clean recreation
SET FOREIGN_KEY_CHECKS = 0;

-- Drop tables in reverse order of dependency if they exist
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS pickup_schedules;
DROP TABLE IF EXISTS pickup_locations;
DROP TABLE IF EXISTS wishlists;
DROP TABLE IF EXISTS contact_requests;
DROP TABLE IF EXISTS price_negotiations;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS conversations;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS cart_items;
DROP TABLE IF EXISTS product_images;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS student_profiles;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS roles;

SET FOREIGN_KEY_CHECKS = 1;

-- =============================================================================
-- 1. ROLES TABLE
-- Defines user authorization tiers (Student vs. Administrator)
-- =============================================================================
CREATE TABLE roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(255) NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 2. DEPARTMENTS TABLE
-- Academic branches in the college
-- =============================================================================
CREATE TABLE departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    department_code VARCHAR(20) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 3. USERS TABLE
-- Core authentication credentials and institutional verification state
-- =============================================================================
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    role_id INT NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    verification_token VARCHAR(100) NULL,
    account_status ENUM('pending_verification', 'active', 'suspended') NOT NULL DEFAULT 'pending_verification',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_users_role 
        FOREIGN KEY (role_id) REFERENCES roles(role_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 4. STUDENT_PROFILES TABLE
-- Academic context and biographical data (Strict 1-to-1 relationship with users)
-- =============================================================================
CREATE TABLE student_profiles (
    profile_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    department_id INT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    roll_number VARCHAR(50) NOT NULL UNIQUE,
    academic_year TINYINT NOT NULL,
    semester TINYINT NOT NULL,
    hostel_or_day_scholar ENUM('hosteller', 'day_scholar') NOT NULL,
    phone_number VARCHAR(20) NULL,
    bio TEXT NULL,
    profile_pic_url VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_profiles_user 
        FOREIGN KEY (user_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_profiles_department 
        FOREIGN KEY (department_id) REFERENCES departments(department_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_profile_year 
        CHECK (academic_year BETWEEN 1 AND 5),
    CONSTRAINT chk_profile_semester 
        CHECK (semester BETWEEN 1 AND 10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 5. CATEGORIES TABLE
-- Product classifications tailored for campus necessities
-- =============================================================================
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 6. PRODUCTS TABLE
-- Pre-owned items listed for sale by student sellers
-- =============================================================================
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    seller_id INT NOT NULL,
    category_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    item_condition ENUM('brand_new', 'like_new', 'good', 'fair') NOT NULL,
    status ENUM('available', 'reserved', 'sold', 'archived') NOT NULL DEFAULT 'available',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_products_seller 
        FOREIGN KEY (seller_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_products_category 
        FOREIGN KEY (category_id) REFERENCES categories(category_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_products_price 
        CHECK (price >= 0.00)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 7. PRODUCT_IMAGES TABLE
-- Supports multiple photos per product listing (1-to-Many)
-- =============================================================================
CREATE TABLE product_images (
    image_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    image_url VARCHAR(255) NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_images_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 8. CART_ITEMS TABLE
-- Buyer shopping cart / items held for reservation
-- =============================================================================
CREATE TABLE cart_items (
    cart_item_id INT AUTO_INCREMENT PRIMARY KEY,
    buyer_id INT NOT NULL,
    product_id INT NOT NULL,
    added_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_cart_buyer 
        FOREIGN KEY (buyer_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_cart_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT uq_cart_buyer_product 
        UNIQUE (buyer_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 9. ORDERS TABLE
-- Reservation between one buyer and one seller (No payment gateway involved)
-- In MySQL 8, columns in CHECK constraints cannot use ON UPDATE CASCADE.
-- =============================================================================
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    order_number VARCHAR(50) NOT NULL UNIQUE,
    buyer_id INT NOT NULL,
    seller_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    order_status ENUM('pending', 'confirmed', 'completed', 'cancelled') NOT NULL DEFAULT 'pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_orders_buyer 
        FOREIGN KEY (buyer_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_orders_seller 
        FOREIGN KEY (seller_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT chk_orders_amount 
        CHECK (total_amount >= 0.00),
    CONSTRAINT chk_orders_distinct_parties 
        CHECK (buyer_id <> seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 10. ORDER_ITEMS TABLE
-- Individual product line items belonging to an order reservation
-- =============================================================================
CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    agreed_price DECIMAL(10, 2) NOT NULL,

    CONSTRAINT fk_order_items_order 
        FOREIGN KEY (order_id) REFERENCES orders(order_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_order_items_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_order_items_price 
        CHECK (agreed_price >= 0.00),
    CONSTRAINT uq_order_product 
        UNIQUE (order_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 11. CONVERSATIONS TABLE
-- Product-specific discussion thread between a prospective buyer and seller
-- =============================================================================
CREATE TABLE conversations (
    conversation_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    buyer_id INT NOT NULL,
    seller_id INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_conversations_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_conversations_buyer 
        FOREIGN KEY (buyer_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_conversations_seller 
        FOREIGN KEY (seller_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_conv_product_buyer 
        UNIQUE (product_id, buyer_id),
    CONSTRAINT chk_conv_parties 
        CHECK (buyer_id <> seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 12. MESSAGES TABLE
-- Individual chat text messages exchanged in a conversation
-- =============================================================================
CREATE TABLE messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender_id INT NOT NULL,
    message_text TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    sent_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_messages_conversation 
        FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_messages_sender 
        FOREIGN KEY (sender_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 13. PRICE_NEGOTIATIONS TABLE
-- Formal offer and counter-offer tracking per product
-- =============================================================================
CREATE TABLE price_negotiations (
    negotiation_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    buyer_id INT NOT NULL,
    seller_id INT NOT NULL,
    offered_price DECIMAL(10, 2) NOT NULL,
    counter_price DECIMAL(10, 2) NULL,
    status ENUM('pending', 'accepted', 'rejected', 'countered', 'expired') NOT NULL DEFAULT 'pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_negotiations_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_negotiations_buyer 
        FOREIGN KEY (buyer_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_negotiations_seller 
        FOREIGN KEY (seller_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT chk_negotiations_offered 
        CHECK (offered_price > 0.00),
    CONSTRAINT chk_negotiations_counter 
        CHECK (counter_price IS NULL OR counter_price > 0.00),
    CONSTRAINT chk_negotiations_parties 
        CHECK (buyer_id <> seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 14. CONTACT_REQUESTS TABLE
-- Consent-based contact sharing for student privacy protection
-- =============================================================================
CREATE TABLE contact_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    requester_id INT NOT NULL,
    target_user_id INT NOT NULL,
    product_id INT NULL,
    status ENUM('pending', 'accepted', 'rejected') NOT NULL DEFAULT 'pending',
    requested_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    responded_at DATETIME NULL,

    CONSTRAINT fk_contact_requester 
        FOREIGN KEY (requester_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE CASCADE,
    CONSTRAINT fk_contact_target 
        FOREIGN KEY (target_user_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE CASCADE,
    CONSTRAINT fk_contact_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_contact_distinct 
        CHECK (requester_id <> target_user_id),
    CONSTRAINT uq_contact_req 
        UNIQUE (requester_id, target_user_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 15. WISHLISTS TABLE
-- Saved listings bookmarked by students for future review
-- =============================================================================
CREATE TABLE wishlists (
    wishlist_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    added_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_wishlist_user 
        FOREIGN KEY (user_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_wishlist_product 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT uq_wishlist_user_product 
        UNIQUE (user_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 16. PICKUP_LOCATIONS TABLE
-- Pre-approved, secure physical meeting spots on the college campus
-- =============================================================================
CREATE TABLE pickup_locations (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    location_name VARCHAR(100) NOT NULL UNIQUE,
    landmark_description VARCHAR(255) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 17. PICKUP_SCHEDULES TABLE
-- Safe campus handoff appointments for confirmed orders
-- =============================================================================
CREATE TABLE pickup_schedules (
    schedule_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    location_id INT NOT NULL,
    proposed_by INT NOT NULL,
    scheduled_time DATETIME NOT NULL,
    status ENUM('proposed', 'confirmed', 'completed', 'rescheduled', 'cancelled') NOT NULL DEFAULT 'proposed',
    notes VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_schedules_order 
        FOREIGN KEY (order_id) REFERENCES orders(order_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_schedules_location 
        FOREIGN KEY (location_id) REFERENCES pickup_locations(location_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_schedules_proposed_by 
        FOREIGN KEY (proposed_by) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 18. REVIEWS TABLE
-- Numerical ratings and textual reviews left after order completion
-- =============================================================================
CREATE TABLE reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    reviewer_id INT NOT NULL,
    reviewee_id INT NOT NULL,
    rating TINYINT NOT NULL,
    comment TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_reviews_order 
        FOREIGN KEY (order_id) REFERENCES orders(order_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_reviews_reviewer 
        FOREIGN KEY (reviewer_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_reviews_reviewee 
        FOREIGN KEY (reviewee_id) REFERENCES users(user_id) 
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT chk_review_rating 
        CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_review_distinct_parties 
        CHECK (reviewer_id <> reviewee_id),
    CONSTRAINT uq_order_reviewer 
        UNIQUE (order_id, reviewer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- 19. NOTIFICATIONS TABLE
-- Real-time notification feed for offers, messages, and order milestones
-- =============================================================================
CREATE TABLE notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    notification_type ENUM('message', 'offer', 'order', 'pickup', 'system') NOT NULL,
    reference_id INT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_notifications_user 
        FOREIGN KEY (user_id) REFERENCES users(user_id) 
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- =============================================================================
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_status ON products(status);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_created ON products(created_at);
CREATE INDEX idx_products_seller ON products(seller_id);

CREATE INDEX idx_orders_buyer ON orders(buyer_id);
CREATE INDEX idx_orders_seller ON orders(seller_id);
CREATE INDEX idx_orders_status ON orders(order_status);

CREATE INDEX idx_messages_conv_time ON messages(conversation_id, sent_at);
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read);
CREATE INDEX idx_reviews_reviewee ON reviews(reviewee_id);
