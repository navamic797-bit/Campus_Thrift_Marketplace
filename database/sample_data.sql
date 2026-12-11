-- =============================================================================
-- CAMPUS THRIFT MARKETPLACE - REALISTIC SAMPLE SEED DATA
-- Database Management Systems (DBMS) Project
-- Target Database: MySQL 8.0+
-- =============================================================================

USE campus_thrift_db;

-- Temporarily disable foreign key checks to allow clean batch insertion
SET FOREIGN_KEY_CHECKS = 0;

-- Clear previous sample data in reverse dependency order
TRUNCATE TABLE notifications;
TRUNCATE TABLE reviews;
TRUNCATE TABLE pickup_schedules;
TRUNCATE TABLE pickup_locations;
TRUNCATE TABLE wishlists;
TRUNCATE TABLE contact_requests;
TRUNCATE TABLE price_negotiations;
TRUNCATE TABLE messages;
TRUNCATE TABLE conversations;
TRUNCATE TABLE order_items;
TRUNCATE TABLE orders;
TRUNCATE TABLE cart_items;
TRUNCATE TABLE product_images;
TRUNCATE TABLE products;
TRUNCATE TABLE categories;
TRUNCATE TABLE student_profiles;
TRUNCATE TABLE users;
TRUNCATE TABLE departments;
TRUNCATE TABLE roles;

SET FOREIGN_KEY_CHECKS = 1;

-- =============================================================================
-- 1. ROLES (2 records - Defines access tiers for the application)
-- Note: Roles naturally holds exactly 2 distinct system roles (Student & Admin)
-- =============================================================================
INSERT INTO roles (role_id, role_name, description) VALUES
(1, 'admin', 'Institutional administrator with catalog moderation and reporting privileges'),
(2, 'student', 'Enrolled college student with dual buyer and seller privileges');

-- =============================================================================
-- 2. DEPARTMENTS (10 records)
-- =============================================================================
INSERT INTO departments (department_id, department_name, department_code) VALUES
(1, 'Computer Science & Engineering', 'CSE'),
(2, 'Electronics & Communication Engineering', 'ECE'),
(3, 'Mechanical Engineering', 'ME'),
(4, 'Civil Engineering', 'CE'),
(5, 'Electrical & Electronics Engineering', 'EEE'),
(6, 'Information Technology', 'IT'),
(7, 'Chemical Engineering', 'CHE'),
(8, 'Biotechnology', 'BT'),
(9, 'Architecture & Planning', 'ARCH'),
(10, 'Master of Business Administration', 'MBA');

-- =============================================================================
-- 3. USERS (12 records: 1 Admin + 11 Verified College Students)
-- Passwords hashed using Werkzeug scrypt for password: 'Password@123'
-- =============================================================================
INSERT INTO users (user_id, role_id, email, password_hash, is_verified, verification_token, account_status) VALUES
(1, 1, 'admin@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(2, 2, 'aravind.sharma@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(3, 2, 'priya.nair@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(4, 2, 'rohan.gupta@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(5, 2, 'ananya.deshmukh@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(6, 2, 'karthik.rajan@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(7, 2, 'sneha.patel@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(8, 2, 'vikram.aditya@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(9, 2, 'divya.menon@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(10, 2, 'rahul.verma@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(11, 2, 'meera.joshi@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active'),
(12, 2, 'siddharth.m@reva.edu.in', 'scrypt:32768:8:1$Rf8kG1WGO4cm3f7K$a2b6185af69457fbe4083a15050e47fe666327c3638ed99782a6030160ca701af8e6c9cef42a9db2020573b8257e73820aa86074cff146a6d2ca9333200a52d8', TRUE, NULL, 'active');

-- =============================================================================
-- 4. STUDENT_PROFILES (11 records - Academic profiles for users 2 to 12)
-- =============================================================================
INSERT INTO student_profiles (profile_id, user_id, department_id, full_name, roll_number, academic_year, semester, hostel_or_day_scholar, phone_number, bio, profile_pic_url) VALUES
(1, 2, 1, 'Aravind Sharma', '21CS042', 3, 5, 'hosteller', '9876543210', 'Senior CSE student decluttering engineering reference books and lab kits.', '/images/avatars/user2.jpg'),
(2, 3, 2, 'Priya Nair', '22EC018', 2, 3, 'day_scholar', '9876543211', 'ECE 2nd year. Looking for clean study guides and electronics components.', '/images/avatars/user3.jpg'),
(3, 4, 3, 'Rohan Gupta', '20ME077', 4, 7, 'hosteller', '9876543212', 'Mechanical final year student. Selling drafting kits and hostel appliances.', '/images/avatars/user4.jpg'),
(4, 5, 4, 'Ananya Deshmukh', '23CE015', 1, 1, 'day_scholar', '9876543213', 'First year Civil Engineering. Seeking mini drafter and basic workshop tools.', '/images/avatars/user5.jpg'),
(5, 6, 5, 'Karthik Rajan', '21EE033', 3, 6, 'hosteller', '9876543214', 'EEE 3rd year. Have scientific calculators, breadboards and textbooks available.', '/images/avatars/user6.jpg'),
(6, 7, 6, 'Sneha Patel', '22IT059', 2, 4, 'day_scholar', '9876543215', 'Information Technology sophomore. Selling operating systems and DBMS textbooks.', '/images/avatars/user7.jpg'),
(7, 8, 7, 'Vikram Aditya', '20CH021', 4, 8, 'hosteller', '9876543216', 'Graduating Chemical student. Liquidating hostel room furniture and lab supplies.', '/images/avatars/user8.jpg'),
(8, 9, 8, 'Divya Menon', '22BT009', 2, 3, 'hosteller', '9876543217', 'Biotechnology student. Selling lab coats, goggles and biochemistry books.', '/images/avatars/user9.jpg'),
(9, 10, 9, 'Rahul Verma', '21AR004', 3, 5, 'day_scholar', '9876543218', 'Architecture 3rd year. Have A2 drawing boards, T-squares and model supplies.', '/images/avatars/user10.jpg'),
(10, 11, 10, 'Meera Joshi', '23MB012', 1, 2, 'day_scholar', '9876543219', 'MBA student. Interested in business case books and economics manuals.', '/images/avatars/user11.jpg'),
(11, 12, 1, 'Siddharth M', '22CS088', 2, 4, 'hosteller', '9876543220', 'CSE 2nd year. Daily campus cyclist and sports enthusiast.', '/images/avatars/user12.jpg');

-- =============================================================================
-- 5. CATEGORIES (10 records)
-- =============================================================================
INSERT INTO categories (category_id, category_name, description, is_active) VALUES
(1, 'Textbooks & Reference Guides', 'Prescribed college textbooks, question banks, and notes', TRUE),
(2, 'Calculators & Electronics', 'Scientific calculators, Arduino kits, sensors, and cables', TRUE),
(3, 'Lab Equipment & Aprons', 'White laboratory coats, splash goggles, and dissecting kits', TRUE),
(4, 'Engineering Graphics & Drafting', 'Mini-drafters, drawing boards, compass boxes, and T-squares', TRUE),
(5, 'Hostel Essentials & Furniture', 'Study tables, plastic chairs, laundry buckets, and shoe racks', TRUE),
(6, 'Bicycles & Campus Commute', 'Campus cycles, chain locks, helmets, and transport accessories', TRUE),
(7, 'Stationery & Project Supplies', 'Ring binders, chart holders, prototyping boards, and art kits', TRUE),
(8, 'Sports & Fitness Gear', 'Badminton rackets, dumbbells, cricket kits, and footballs', TRUE),
(9, 'Room Appliances & Lighting', 'Desk study lamps, electric kettles, and room coolers', TRUE),
(10, 'Bags & Backpacks', 'College backpacks, laptop bags, and gym duffel bags', TRUE),
(11, 'Others', 'Miscellaneous campus items and other student essentials', TRUE);

-- =============================================================================
-- 6. PRODUCTS (14 records)
-- Demonstrates varying conditions, prices, categories, and sellers
-- =============================================================================
INSERT INTO products (product_id, seller_id, category_id, title, description, price, item_condition, status) VALUES
(1, 2, 1, 'Higher Engineering Mathematics - B.S. Grewal (44th Ed)', 'Pristine condition textbook, no torn pages or highlighting. Prescribed for 1st & 2nd year math.', 450.00, 'like_new', 'sold'),
(2, 2, 2, 'Casio FX-991EX ClassWiz Scientific Calculator', 'Natural textbook display with 552 functions. Clean solar panel and fresh battery included.', 850.00, 'like_new', 'sold'),
(3, 4, 4, 'Omega Mini Drafter with Canvas Carry Bag', 'Steel clamp with 360-degree protractor head. Used only during 1st year engineering drawing.', 350.00, 'good', 'reserved'),
(4, 4, 5, 'Nilkamal Sturdy Plastic Study Chair (Blue)', 'Ergonomic hostel study chair, strong back support with zero cracks or wobbling.', 320.00, 'good', 'available'),
(5, 6, 2, 'Arduino Uno R3 Starter Kit with Sensor Bundle', 'Complete kit with Uno board, breadboard, ultrasonic sensor, servo motor, jumper wires, and LEDs.', 1100.00, 'like_new', 'available'),
(6, 8, 3, 'Cotton Lab Coat (Size L) & Chemical Splash Goggles', 'Clean white lab coat with embroidered college crest and scratch-free UV protective goggles.', 220.00, 'good', 'sold'),
(7, 8, 9, 'Symphony Personal Room Air Cooler (12 Litre)', 'Compact personal honeycomb evaporative cooler. Perfect for hostel summers with low power draw.', 1750.00, 'fair', 'available'),
(8, 10, 4, 'A2 Wooden Drawing Board with Seasoned Pine T-Square', 'Smooth working surface, straight ebony edge for architectural and mechanical drafting.', 480.00, 'good', 'available'),
(9, 12, 6, 'Hero Sprint 26T Single Speed Mountain Cycle', 'Smooth campus bicycle with heavy duty cable lock, bell, and sturdy kickstand.', 2100.00, 'good', 'reserved'),
(10, 7, 1, 'Operating System Concepts - Silberschatz (9th Ed)', 'Comprehensive international edition reference book for CS/IT core operating systems course.', 550.00, 'like_new', 'available'),
(11, 3, 1, 'Microelectronic Circuits - Sedra & Smith (7th Ed)', 'Clear pages with intact hardcover. Indispensable for ECE analog circuits courses.', 600.00, 'good', 'available'),
(12, 9, 3, 'Complete Medical & Biotech Dissection Kit', '14-piece stainless steel surgical instruments in black zippered case. Sanitized and sharp.', 300.00, 'like_new', 'sold'),
(13, 12, 8, 'Yonex Carbonex 8000 Badminton Racket', 'Lightweight carbon frame strung at 23 lbs. Clean grip, minor aesthetic paint chips.', 750.00, 'good', 'available'),
(14, 6, 7, 'Set of 5 Hardbound Project Binding Folders', 'Standard black rexin project report folders with golden college lettering.', 150.00, 'brand_new', 'available');

-- =============================================================================
-- 7. PRODUCT_IMAGES (14 records)
-- =============================================================================
INSERT INTO product_images (image_id, product_id, image_url, is_primary) VALUES
(1, 1, '/images/products/math_grewal_front.jpg', TRUE),
(2, 2, '/images/products/casio_fx991ex.jpg', TRUE),
(3, 3, '/images/products/omega_mini_drafter.jpg', TRUE),
(4, 4, '/images/products/nilkamal_chair.jpg', TRUE),
(5, 5, '/images/products/arduino_starter_kit.jpg', TRUE),
(6, 6, '/images/products/labcoat_goggles.jpg', TRUE),
(7, 7, '/images/products/room_cooler_symphony.jpg', TRUE),
(8, 8, '/images/products/a2_drawing_board.jpg', TRUE),
(9, 9, '/images/products/hero_sprint_cycle.jpg', TRUE),
(10, 10, '/images/products/operating_systems_book.jpg', TRUE),
(11, 11, '/images/products/sedra_smith_microelectronics.jpg', TRUE),
(12, 12, '/images/products/biotech_dissection_kit.jpg', TRUE),
(13, 13, '/images/products/yonex_badminton_racket.jpg', TRUE),
(14, 14, '/images/products/project_binders.jpg', TRUE);

-- =============================================================================
-- 8. CART_ITEMS (10 records)
-- Students holding available products in their shopping carts
-- =============================================================================
INSERT INTO cart_items (cart_item_id, buyer_id, product_id) VALUES
(1, 3, 4),   -- Priya has Chair in cart
(2, 3, 5),   -- Priya has Arduino Kit in cart
(3, 5, 8),   -- Ananya has Drawing Board in cart
(4, 5, 14),  -- Ananya has Project Folders in cart
(5, 7, 11),  -- Sneha has Sedra Smith in cart
(6, 9, 7),   -- Divya has Room Cooler in cart
(7, 10, 10), -- Rahul has OS Book in cart
(8, 11, 13), -- Meera has Badminton Racket in cart
(9, 12, 5),  -- Siddharth has Arduino Kit in cart
(10, 2, 11); -- Aravind has Sedra Smith in cart

-- =============================================================================
-- 9. ORDERS (10 records)
-- One buyer and one seller per order. No payments table involved.
-- =============================================================================
INSERT INTO orders (order_id, order_number, buyer_id, seller_id, total_amount, order_status) VALUES
(1, 'ORD-2026-001', 3, 2, 450.00, 'completed'),   -- Priya bought Math Book from Aravind
(2, 'ORD-2026-002', 5, 2, 800.00, 'completed'),   -- Ananya bought Casio Calc from Aravind (negotiated)
(3, 'ORD-2026-003', 5, 4, 350.00, 'completed'),   -- Ananya bought Drafter from Rohan
(4, 'ORD-2026-004', 7, 8, 220.00, 'completed'),   -- Sneha bought Lab Coat from Vikram
(5, 'ORD-2026-005', 3, 12, 2000.00, 'confirmed'), -- Priya reserved Bicycle from Siddharth (negotiated)
(6, 'ORD-2026-006', 9, 8, 1650.00, 'pending'),    -- Divya reserving Cooler from Vikram
(7, 'ORD-2026-007', 11, 10, 450.00, 'pending'),   -- Meera reserving Drawing Board from Rahul
(8, 'ORD-2026-008', 2, 7, 500.00, 'pending'),     -- Aravind reserving OS Book from Sneha
(9, 'ORD-2026-009', 5, 9, 300.00, 'completed'),   -- Ananya bought Dissection Kit from Divya
(10, 'ORD-2026-010', 12, 3, 600.00, 'cancelled'); -- Siddharth cancelled Sedra Smith from Priya

-- =============================================================================
-- 10. ORDER_ITEMS (10 records)
-- =============================================================================
INSERT INTO order_items (order_item_id, order_id, product_id, agreed_price) VALUES
(1, 1, 1, 450.00),
(2, 2, 2, 800.00),
(3, 3, 3, 350.00),
(4, 4, 6, 220.00),
(5, 5, 9, 2000.00),
(6, 6, 7, 1650.00),
(7, 7, 8, 450.00),
(8, 8, 10, 500.00),
(9, 9, 12, 300.00),
(10, 10, 11, 600.00);

-- =============================================================================
-- 11. CONVERSATIONS (10 records)
-- Direct chat threads between buyers and sellers regarding specific products
-- =============================================================================
INSERT INTO conversations (conversation_id, product_id, buyer_id, seller_id) VALUES
(1, 1, 3, 2),   -- Priya & Aravind regarding B.S. Grewal Math Book
(2, 2, 5, 2),   -- Ananya & Aravind regarding Casio Calculator
(3, 3, 5, 4),   -- Ananya & Rohan regarding Mini Drafter
(4, 6, 7, 8),   -- Sneha & Vikram regarding Lab Coat
(5, 9, 3, 12),  -- Priya & Siddharth regarding Bicycle
(6, 7, 9, 8),   -- Divya & Vikram regarding Room Cooler
(7, 8, 11, 10), -- Meera & Rahul regarding Drawing Board
(8, 10, 2, 7),  -- Aravind & Sneha regarding OS Book
(9, 12, 5, 9),  -- Ananya & Divya regarding Dissection Kit
(10, 11, 12, 3);-- Siddharth & Priya regarding Microelectronics Book

-- =============================================================================
-- 12. MESSAGES (15 records)
-- In-app chat messages coordinating negotiation and meetings
-- =============================================================================
INSERT INTO messages (message_id, conversation_id, sender_id, message_text, is_read) VALUES
(1, 1, 3, 'Hi Aravind! Is the BS Grewal mathematics book still available?', TRUE),
(2, 1, 2, 'Yes Priya, still available. Condition is spotless, no markings.', TRUE),
(3, 1, 3, 'Great! I would like to take it at 450.', TRUE),
(4, 2, 5, 'Hello, will you accept 800 for the ClassWiz calculator?', TRUE),
(5, 2, 2, 'Sure Ananya, 800 works for me. Can we meet near the Library?', TRUE),
(6, 2, 5, 'Perfect, I will place the order reservation now.', TRUE),
(7, 3, 5, 'Hi Rohan, does the mini drafter include the table clamp?', TRUE),
(8, 3, 4, 'Yes Ananya, both steel clamp and carrying case are intact.', TRUE),
(9, 4, 7, 'Hello Vikram, what size is the lab coat?', TRUE),
(10, 4, 8, 'It is Size L, washed and pressed. Goggles are scratch-free.', TRUE),
(11, 5, 3, 'Hi Siddharth, how are the cycle tires? Any punctures?', TRUE),
(12, 5, 12, 'Both tires are in solid condition, recently serviced last month.', TRUE),
(13, 6, 9, 'Vikram, would you take 1650 for the cooler? I am in Hostel Block B.', FALSE),
(14, 7, 11, 'Rahul, can I see the drawing board tomorrow before noon?', FALSE),
(15, 8, 2, 'Sneha, is this the 9th edition of the Dinosaur book?', TRUE);

-- =============================================================================
-- 13. PRICE_NEGOTIATIONS (10 records)
-- Formal price bargaining history
-- =============================================================================
INSERT INTO price_negotiations (negotiation_id, product_id, buyer_id, seller_id, offered_price, counter_price, status) VALUES
(1, 2, 5, 2, 750.00, 800.00, 'accepted'),   -- Offer of 750 countered to 800 and accepted
(2, 3, 5, 4, 300.00, 350.00, 'accepted'),   -- Offer of 300 countered to 350 and accepted
(3, 5, 3, 6, 950.00, 1050.00, 'countered'),   -- Buyer offered 950, seller countered 1050
(4, 7, 9, 8, 1500.00, 1650.00, 'pending'),  -- Pending seller response
(5, 8, 11, 10, 400.00, 450.00, 'accepted'), -- Offer accepted at 450
(6, 9, 3, 12, 1900.00, 2000.00, 'accepted'),-- Cycle negotiated to 2000
(7, 10, 2, 7, 450.00, 500.00, 'accepted'),  -- OS book negotiated to 500
(8, 11, 12, 3, 500.00, 580.00, 'rejected'), -- Seller rejected offer
(9, 13, 11, 12, 600.00, 700.00, 'pending'), -- Racket negotiation pending
(10, 14, 5, 6, 120.00, NULL, 'pending');    -- Folder offer pending

-- =============================================================================
-- 14. CONTACT_REQUESTS (10 records)
-- Consent-based contact sharing records
-- =============================================================================
INSERT INTO contact_requests (request_id, requester_id, target_user_id, product_id, status, responded_at) VALUES
(1, 3, 2, 1, 'accepted', '2026-11-15 10:30:00'),
(2, 5, 2, 2, 'accepted', '2026-11-16 11:15:00'),
(3, 5, 4, 3, 'accepted', '2026-11-17 14:00:00'),
(4, 7, 8, 6, 'accepted', '2026-11-17 16:45:00'),
(5, 3, 12, 9, 'accepted', '2026-11-18 09:20:00'),
(6, 9, 8, 7, 'pending', NULL),
(7, 11, 10, 8, 'pending', NULL),
(8, 2, 7, 10, 'accepted', '2026-11-18 17:10:00'),
(9, 5, 9, 12, 'accepted', '2026-11-16 13:00:00'),
(10, 12, 3, 11, 'rejected', '2026-11-17 18:30:00');

-- =============================================================================
-- 15. WISHLISTS (10 records)
-- =============================================================================
INSERT INTO wishlists (wishlist_id, user_id, product_id) VALUES
(1, 3, 10), -- Priya saved OS book
(2, 3, 13), -- Priya saved Badminton Racket
(3, 5, 4),  -- Ananya saved Chair
(4, 5, 5),  -- Ananya saved Arduino
(5, 7, 5),  -- Sneha saved Arduino
(6, 7, 8),  -- Sneha saved Drawing Board
(7, 9, 4),  -- Divya saved Chair
(8, 10, 14),-- Rahul saved Project Folders
(9, 11, 1), -- Meera saved Math Book
(10, 12, 7);-- Siddharth saved Room Cooler

-- =============================================================================
-- 16. PICKUP_LOCATIONS (10 records - Pre-approved safe campus handoff points)
-- =============================================================================
INSERT INTO pickup_locations (location_id, location_name, landmark_description, is_active) VALUES
(1, 'Central Library Foyer', 'Ground floor entrance near bag counter & turnstiles', TRUE),
(2, 'Student Canteen Lawn Steps', 'Covered seating facing the main cafeteria amphitheater', TRUE),
(3, 'Main Campus Security Gate #1', 'Designated waiting bench near visitor registration desk', TRUE),
(4, 'Mechanical Workshop Quadrangle', 'Covered breezeway adjacent to CAD drafting laboratory', TRUE),
(5, 'Sports Complex Pavilion', 'Open grandstand facing badminton and basketball courts', TRUE),
(6, 'Admin Block Foyer', 'Well-lit area next to the campus bank ATM kiosk', TRUE),
(7, 'Hostel Block A Lounge Area', 'Ground floor common recreation hall and reception', TRUE),
(8, 'Hostel Block B Front Porch', 'Covered portico near cycle parking stands', TRUE),
(9, 'Electrical Sciences Block Atrium', 'Central skylight plaza between EEE and ECE department wings', TRUE),
(10, 'College Auditorium Plaza', 'Wide outdoor steps in front of the main seminar hall', TRUE);

-- =============================================================================
-- 17. PICKUP_SCHEDULES (10 records)
-- =============================================================================
INSERT INTO pickup_schedules (schedule_id, order_id, location_id, proposed_by, scheduled_time, status, notes) VALUES
(1, 1, 1, 3, '2026-11-15 16:30:00', 'completed', 'Exchange completed smoothly at Library lobby.'),
(2, 2, 1, 5, '2026-11-16 13:15:00', 'completed', 'Calculator tested and verified on site.'),
(3, 3, 4, 4, '2026-11-20 17:00:00', 'confirmed', 'Meeting after engineering mechanics lab.'),
(4, 4, 9, 8, '2026-11-18 12:45:00', 'completed', 'Lab coat handed over during lunch hour.'),
(5, 5, 8, 12, '2026-11-21 16:00:00', 'confirmed', 'Test ride scheduled near hostel cycle stand.'),
(6, 6, 7, 9, '2026-11-22 18:30:00', 'proposed', 'Buyer proposed evening pickup at Hostel A.'),
(7, 7, 10, 11, '2026-11-22 14:00:00', 'proposed', 'Meeting at Auditorium steps after class.'),
(8, 8, 2, 2, '2026-11-23 13:00:00', 'proposed', 'Meet at Canteen lawn during break.'),
(9, 9, 1, 9, '2026-11-17 15:30:00', 'completed', 'Dissection kit handed over with case.'),
(10, 10, 6, 12, '2026-11-19 11:00:00', 'cancelled', 'Schedule cancelled as order was cancelled.');

-- =============================================================================
-- 18. REVIEWS (10 records)
-- Submitted only for completed orders (Req 11)
-- =============================================================================
INSERT INTO reviews (review_id, order_id, reviewer_id, reviewee_id, rating, comment) VALUES
(1, 1, 3, 2, 5, 'Aravind was punctual and the mathematics textbook was in mint condition. Highly recommended seller!'),
(2, 1, 2, 3, 5, 'Priya arrived right on time and transaction was pleasant and quick.'),
(3, 2, 5, 2, 5, 'Calculator works flawlessly. Seller even brought extra cells. Great experience!'),
(4, 2, 2, 5, 5, 'Smooth negotiation and polite communication from Ananya.'),
(5, 4, 7, 8, 4, 'Lab coat was very clean as described, though goggles had minor cosmetic dust. Good deal overall.'),
(6, 4, 8, 7, 5, 'Sneha was very easy to coordinate with and met punctually at the ECE atrium.'),
(7, 9, 5, 9, 5, 'Dissection kit is clean, fully equipped, and saved me a lot of money compared to retail.'),
(8, 9, 9, 5, 5, 'Ananya is a reliable buyer. Met right on time at Central Library.'),
(9, 3, 5, 4, 5, 'Mini drafter was in excellent condition, clamp worked well for drafting assignments.'),
(10, 3, 4, 5, 5, 'Quick exchange and responsive communication at the Workshop quadrangle.');

-- =============================================================================
-- 19. NOTIFICATIONS (12 records)
-- =============================================================================
INSERT INTO notifications (notification_id, user_id, title, message, notification_type, reference_id, is_read) VALUES
(1, 2, 'Order Completed', 'Your order ORD-2026-001 for B.S. Grewal has been marked completed.', 'order', 1, TRUE),
(2, 3, 'New Review Received', 'Aravind Sharma rated your transaction 5 stars.', 'system', 1, TRUE),
(3, 2, 'New Price Offer', 'Ananya Deshmukh offered 750 for Casio Scientific Calculator.', 'offer', 1, TRUE),
(4, 5, 'Offer Countered', 'Aravind Sharma sent a counter offer of 800 for Casio Calculator.', 'offer', 1, TRUE),
(5, 4, 'Pickup Schedule Confirmed', 'Pickup confirmed for Omega Mini Drafter on Nov 20, 5:00 PM at Workshop Quadrangle.', 'pickup', 3, FALSE),
(6, 5, 'Pickup Schedule Confirmed', 'Pickup confirmed for Omega Mini Drafter on Nov 20, 5:00 PM at Workshop Quadrangle.', 'pickup', 3, FALSE),
(7, 8, 'New Message', 'Sneha Patel sent you a message regarding Cotton Lab Coat.', 'message', 4, TRUE),
(8, 12, 'Pickup Proposed', 'Priya Nair proposed test ride and pickup on Nov 21 at Hostel B Porch.', 'pickup', 5, FALSE),
(9, 8, 'Price Offer Received', 'Divya Menon offered 1500 for Symphony Room Cooler.', 'offer', 4, FALSE),
(10, 7, 'Contact Details Shared', 'Aravind Sharma accepted your contact exchange request.', 'system', 8, TRUE),
(11, 9, 'Order Completed', 'Order ORD-2026-009 for Dissection Kit has been marked completed.', 'order', 9, TRUE),
(12, 12, 'Order Cancelled', 'Order ORD-2026-010 for Microelectronic Circuits was cancelled.', 'order', 10, TRUE);
