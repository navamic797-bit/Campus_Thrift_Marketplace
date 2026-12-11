# Database Design & Planning: Campus Thrift Marketplace

This document provides the complete relational database planning for the **Campus Thrift Marketplace** prior to SQL implementation. It covers the Entity-Relationship (ER) model for all 19 proposed tables, key specifications, relationships, constraints, functional dependencies, 3NF normalization, anomaly prevention, and key design solutions.

---

## 1. System Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "assigned to"
    DEPARTMENTS ||--o{ STUDENT_PROFILES : "enrolled in"
    USERS ||--|| STUDENT_PROFILES : "has"
    USERS ||--o{ PRODUCTS : "sells"
    CATEGORIES ||--o{ PRODUCTS : "classifies"
    PRODUCTS ||--o{ PRODUCT_IMAGES : "has"
    USERS ||--o{ CART_ITEMS : "places in cart"
    PRODUCTS ||--o{ CART_ITEMS : "added to"
    USERS ||--o{ ORDERS : "places as buyer"
    USERS ||--o{ ORDERS : "fulfills as seller"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "referenced in"
    PRODUCTS ||--o{ CONVERSATIONS : "subject of"
    USERS ||--o{ CONVERSATIONS : "participates as buyer"
    USERS ||--o{ CONVERSATIONS : "participates as seller"
    CONVERSATIONS ||--|{ MESSAGES : "contains"
    USERS ||--o{ MESSAGES : "sends"
    PRODUCTS ||--o{ PRICE_NEGOTIATIONS : "negotiated for"
    USERS ||--o{ PRICE_NEGOTIATIONS : "proposes as buyer"
    USERS ||--o{ PRICE_NEGOTIATIONS : "reviews as seller"
    USERS ||--o{ CONTACT_REQUESTS : "requests contact"
    USERS ||--o{ CONTACT_REQUESTS : "receives request"
    PRODUCTS ||--o{ CONTACT_REQUESTS : "context of"
    USERS ||--o{ WISHLISTS : "saves"
    PRODUCTS ||--o{ WISHLISTS : "saved in"
    ORDERS ||--o{ PICKUP_SCHEDULES : "scheduled for"
    PICKUP_LOCATIONS ||--o{ PICKUP_SCHEDULES : "takes place at"
    USERS ||--o{ PICKUP_SCHEDULES : "proposed by"
    ORDERS ||--o{ REVIEWS : "evaluated in"
    USERS ||--o{ REVIEWS : "written by reviewer"
    USERS ||--o{ REVIEWS : "received by reviewee"
    USERS ||--o{ NOTIFICATIONS : "receives"

    ROLES {
        int role_id PK
        string role_name UK
        string description
    }

    DEPARTMENTS {
        int department_id PK
        string department_name UK
        string department_code UK
    }

    USERS {
        int user_id PK
        int role_id FK
        string email UK
        string password_hash
        boolean is_verified
        string verification_token
        string account_status
        datetime created_at
        datetime updated_at
    }

    STUDENT_PROFILES {
        int profile_id PK
        int user_id FK,UK
        int department_id FK
        string full_name
        string roll_number UK
        int academic_year
        int semester
        string hostel_or_day_scholar
        string phone_number
        string bio
        string profile_pic_url
    }

    CATEGORIES {
        int category_id PK
        string category_name UK
        string description
        boolean is_active
    }

    PRODUCTS {
        int product_id PK
        int seller_id FK
        int category_id FK
        string title
        string description
        decimal price
        string item_condition
        string status
        datetime created_at
    }

    PRODUCT_IMAGES {
        int image_id PK
        int product_id FK
        string image_url
        boolean is_primary
        datetime uploaded_at
    }

    CART_ITEMS {
        int cart_item_id PK
        int buyer_id FK
        int product_id FK
        datetime added_at
    }

    ORDERS {
        int order_id PK
        string order_number UK
        int buyer_id FK
        int seller_id FK
        decimal total_amount
        string order_status
        datetime created_at
    }

    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        decimal agreed_price
    }

    CONVERSATIONS {
        int conversation_id PK
        int product_id FK
        int buyer_id FK
        int seller_id FK
        datetime created_at
    }

    MESSAGES {
        int message_id PK
        int conversation_id FK
        int sender_id FK
        string message_text
        boolean is_read
        datetime sent_at
    }

    PRICE_NEGOTIATIONS {
        int negotiation_id PK
        int product_id FK
        int buyer_id FK
        int seller_id FK
        decimal offered_price
        decimal counter_price
        string status
        datetime created_at
    }

    CONTACT_REQUESTS {
        int request_id PK
        int requester_id FK
        int target_user_id FK
        int product_id FK
        string status
        datetime requested_at
        datetime responded_at
    }

    WISHLISTS {
        int wishlist_id PK
        int user_id FK
        int product_id FK
        datetime added_at
    }

    PICKUP_LOCATIONS {
        int location_id PK
        string location_name UK
        string landmark_description
        boolean is_active
    }

    PICKUP_SCHEDULES {
        int schedule_id PK
        int order_id FK
        int location_id FK
        int proposed_by FK
        datetime scheduled_time
        string status
        string notes
    }

    REVIEWS {
        int review_id PK
        int order_id FK
        int reviewer_id FK
        int reviewee_id FK
        int rating
        string comment
        datetime created_at
    }

    NOTIFICATIONS {
        int notification_id PK
        int user_id FK
        string title
        string message
        string notification_type
        int reference_id
        boolean is_read
        datetime created_at
    }
```

---

## 2. Table Specifications, Keys, and Constraints

### Table 1: `roles`
- **Purpose:** Stores user access tiers (Student vs. Administrator).
- **Primary Key:** `role_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:** None
- **Constraints:**
  - `role_name`: VARCHAR(50), NOT NULL, UNIQUE (e.g., `'student'`, `'admin'`)
  - `description`: VARCHAR(255), NULL

### Table 2: `departments`
- **Purpose:** Lookup table for academic departments within the college.
- **Primary Key:** `department_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:** None
- **Constraints:**
  - `department_name`: VARCHAR(100), NOT NULL, UNIQUE
  - `department_code`: VARCHAR(20), NOT NULL, UNIQUE (e.g., `'CSE'`, `'ECE'`, `'ME'`)

### Table 3: `users`
- **Purpose:** Core credentials and authentication state.
- **Primary Key:** `user_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `role_id` REFERENCES `roles(role_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `email`: VARCHAR(150), NOT NULL, UNIQUE
  - `password_hash`: VARCHAR(255), NOT NULL
  - `is_verified`: BOOLEAN, NOT NULL, DEFAULT FALSE
  - `verification_token`: VARCHAR(100), NULL
  - `account_status`: ENUM('pending_verification', 'active', 'suspended'), NOT NULL, DEFAULT 'pending_verification'
  - `created_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP
  - `updated_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP

### Table 4: `student_profiles`
- **Purpose:** Student academic data (1:1 with `users`).
- **Primary Key:** `profile_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `user_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `department_id` REFERENCES `departments(department_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `user_id`: INT, NOT NULL, UNIQUE (enforces strict 1-to-1 relationship with `users`)
  - `full_name`: VARCHAR(100), NOT NULL
  - `roll_number`: VARCHAR(50), NOT NULL, UNIQUE
  - `academic_year`: TINYINT, NOT NULL, CHECK (`academic_year BETWEEN 1 AND 5`)
  - `semester`: TINYINT, NOT NULL, CHECK (`semester BETWEEN 1 AND 10`)
  - `hostel_or_day_scholar`: ENUM('hosteller', 'day_scholar'), NOT NULL
  - `phone_number`: VARCHAR(20), NULL (hidden until consent is granted)
  - `bio`: TEXT, NULL
  - `profile_pic_url`: VARCHAR(255), NULL

### Table 5: `categories`
- **Purpose:** Product classifications relevant to campus needs.
- **Primary Key:** `category_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:** None
- **Constraints:**
  - `category_name`: VARCHAR(100), NOT NULL, UNIQUE (e.g., `'Textbooks'`, `'Electronics'`, `'Lab Equipment'`)
  - `description`: VARCHAR(255), NULL
  - `is_active`: BOOLEAN, NOT NULL, DEFAULT TRUE

### Table 6: `products`
- **Purpose:** Product listings posted by students (acting as sellers).
- **Primary Key:** `product_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `seller_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `category_id` REFERENCES `categories(category_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `title`: VARCHAR(150), NOT NULL
  - `description`: TEXT, NOT NULL
  - `price`: DECIMAL(10, 2), NOT NULL, CHECK (`price >= 0.00`)
  - `item_condition`: ENUM('brand_new', 'like_new', 'good', 'fair'), NOT NULL
  - `status`: ENUM('available', 'reserved', 'sold', 'archived'), NOT NULL, DEFAULT 'available'
  - `created_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP

### Table 7: `product_images`
- **Purpose:** Supports multiple product pictures per listing (1:N).
- **Primary Key:** `image_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE CASCADE
- **Constraints:**
  - `image_url`: VARCHAR(255), NOT NULL
  - `is_primary`: BOOLEAN, NOT NULL, DEFAULT FALSE
  - `uploaded_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP

### Table 8: `cart_items`
- **Purpose:** Buyer shopping cart entries.
- **Primary Key:** `cart_item_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `buyer_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE CASCADE
- **Constraints:**
  - UNIQUE (`buyer_id`, `product_id`) (prevents duplicate cart entries)
  - `added_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP

### Table 9: `orders`
- **Purpose:** Reservation transaction between one buyer and one seller.
- **Primary Key:** `order_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `buyer_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `seller_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `order_number`: VARCHAR(50), NOT NULL, UNIQUE
  - `total_amount`: DECIMAL(10, 2), NOT NULL, CHECK (`total_amount >= 0.00`)
  - `order_status`: ENUM('pending', 'confirmed', 'completed', 'cancelled'), NOT NULL, DEFAULT 'pending'
  - CHECK (`buyer_id <> seller_id`) (a student cannot purchase their own product)

### Table 10: `order_items`
- **Purpose:** Individual products included in an order reservation.
- **Primary Key:** `order_item_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `order_id` REFERENCES `orders(order_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `agreed_price`: DECIMAL(10, 2), NOT NULL, CHECK (`agreed_price >= 0.00`)
  - UNIQUE (`order_id`, `product_id`) (each product is listed once per order)

### Table 11: `conversations`
- **Purpose:** In-app chat room linked to a product, buyer, and seller.
- **Primary Key:** `conversation_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `buyer_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `seller_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - UNIQUE (`product_id`, `buyer_id`) (one direct conversation per buyer for a given product)
  - CHECK (`buyer_id <> seller_id`)

### Table 12: `messages`
- **Purpose:** Individual text messages sent within a conversation.
- **Primary Key:** `message_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `conversation_id` REFERENCES `conversations(conversation_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `sender_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `message_text`: TEXT, NOT NULL
  - `is_read`: BOOLEAN, NOT NULL, DEFAULT FALSE
  - `sent_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP

### Table 13: `price_negotiations`
- **Purpose:** Formal price offer / counter-offer history for a product.
- **Primary Key:** `negotiation_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `buyer_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `seller_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `offered_price`: DECIMAL(10, 2), NOT NULL, CHECK (`offered_price > 0.00`)
  - `counter_price`: DECIMAL(10, 2), NULL, CHECK (`counter_price IS NULL OR counter_price > 0.00`)
  - `status`: ENUM('pending', 'accepted', 'rejected', 'countered', 'expired'), NOT NULL, DEFAULT 'pending'
  - CHECK (`buyer_id <> seller_id`)

### Table 14: `contact_requests`
- **Purpose:** Consent-based contact sharing management.
- **Primary Key:** `request_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `requester_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `target_user_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE SET NULL
- **Constraints:**
  - `status`: ENUM('pending', 'accepted', 'rejected'), NOT NULL, DEFAULT 'pending'
  - CHECK (`requester_id <> target_user_id`)
  - UNIQUE (`requester_id`, `target_user_id`, `product_id`)

### Table 15: `wishlists`
- **Purpose:** Saved items for students.
- **Primary Key:** `wishlist_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `user_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `product_id` REFERENCES `products(product_id)` ON UPDATE CASCADE ON DELETE CASCADE
- **Constraints:**
  - UNIQUE (`user_id`, `product_id`) (prevents duplicate wishlist entries)

### Table 16: `pickup_locations`
- **Purpose:** Pre-approved safe campus meeting points.
- **Primary Key:** `location_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:** None
- **Constraints:**
  - `location_name`: VARCHAR(100), NOT NULL, UNIQUE (e.g., `'Central Library Foyer'`, `'Main Canteen Entrance'`)
  - `landmark_description`: VARCHAR(255), NULL
  - `is_active`: BOOLEAN, NOT NULL, DEFAULT TRUE

### Table 17: `pickup_schedules`
- **Purpose:** Meeting coordination for confirmed orders.
- **Primary Key:** `schedule_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `order_id` REFERENCES `orders(order_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `location_id` REFERENCES `pickup_locations(location_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `proposed_by` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `scheduled_time`: DATETIME, NOT NULL
  - `status`: ENUM('proposed', 'confirmed', 'completed', 'rescheduled', 'cancelled'), NOT NULL, DEFAULT 'proposed'

### Table 18: `reviews`
- **Purpose:** Feedback left post-handover.
- **Primary Key:** `review_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `order_id` REFERENCES `orders(order_id)` ON UPDATE CASCADE ON DELETE CASCADE
  - `reviewer_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
  - `reviewee_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE RESTRICT
- **Constraints:**
  - `rating`: TINYINT, NOT NULL, CHECK (`rating BETWEEN 1 AND 5`)
  - `comment`: TEXT, NULL
  - UNIQUE (`order_id`, `reviewer_id`) (each participant can review the other once per order)
  - CHECK (`reviewer_id <> reviewee_id`)

### Table 19: `notifications`
- **Purpose:** User notifications regarding offers, messages, and orders.
- **Primary Key:** `notification_id` (INT, AUTO_INCREMENT)
- **Foreign Keys:**
  - `user_id` REFERENCES `users(user_id)` ON UPDATE CASCADE ON DELETE CASCADE
- **Constraints:**
  - `title`: VARCHAR(150), NOT NULL
  - `message`: TEXT, NOT NULL
  - `notification_type`: ENUM('message', 'offer', 'order', 'pickup', 'system'), NOT NULL
  - `is_read`: BOOLEAN, NOT NULL, DEFAULT FALSE
  - `created_at`: DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP

---

## 3. Relationships Mapping

| Parent Entity | Child Entity | Relationship Type | Enforced Mechanism | Description |
| :--- | :--- | :---: | :--- | :--- |
| `users` | `student_profiles` | **1:1** | Foreign Key + UNIQUE (`user_id`) | Each student has exactly one academic profile. |
| `roles` | `users` | **1:N** | `users.role_id` FK | A role belongs to many users (students, admin). |
| `departments` | `student_profiles` | **1:N** | `student_profiles.department_id` FK | Multiple students belong to one department. |
| `categories` | `products` | **1:N** | `products.category_id` FK | A category contains multiple product listings. |
| `users` (Seller) | `products` | **1:N** | `products.seller_id` FK | A student can post many products for sale. |
| `products` | `product_images` | **1:N** | `product_images.product_id` FK | A product listing can feature multiple photos. |
| `users` (Buyer) | `cart_items` | **1:N** | `cart_items.buyer_id` FK | A buyer can place several products in their cart. |
| `users` (Buyer) | `orders` | **1:N** | `orders.buyer_id` FK | A buyer can initiate multiple orders. |
| `users` (Seller) | `orders` | **1:N** | `orders.seller_id` FK | A seller can fulfill multiple orders. |
| `orders` | `order_items` | **1:N** | `order_items.order_id` FK | An order reservation contains line items. |
| `products` | `conversations` | **1:N** | `conversations.product_id` FK | A product listing can generate buyer chat threads. |
| `conversations`| `messages` | **1:N** | `messages.conversation_id` FK | A chat thread contains multiple individual messages. |
| `products` | `price_negotiations` | **1:N** | `price_negotiations.product_id` FK | A product can receive multiple price offers. |
| `orders` | `pickup_schedules` | **1:N** | `pickup_schedules.order_id` FK | An order can track scheduled handovers. |
| `orders` | `reviews` | **1:N** | `reviews.order_id` FK | An order can receive reviews (buyer to seller, seller to buyer). |
| `users` | `notifications` | **1:N** | `notifications.user_id` FK | A user receives multiple system alerts. |
| `users` & `products` | `cart_items` | **M:N** | Associative table `cart_items` | Many buyers can place many products in carts. |
| `users` & `products` | `wishlists` | **M:N** | Associative table `wishlists` | Many users can save many products to wishlists. |
| `orders` & `products` | `order_items` | **M:N** | Associative table `order_items` | Resolves multi-item orders to product records. |

---

## 4. Functional Dependencies (FDs) Analysis

To ensure relational rigor, functional dependencies are defined for every table:

1. **`roles`**: `role_id -> role_name, description`
2. **`departments`**: `department_id -> department_name, department_code`
3. **`users`**: `user_id -> role_id, email, password_hash, is_verified, verification_token, account_status, created_at, updated_at`; Candidate key: `email -> user_id, ...`
4. **`student_profiles`**: `profile_id -> user_id, department_id, full_name, roll_number, academic_year, semester, hostel_or_day_scholar, phone_number, bio, profile_pic_url`; Alternate keys: `user_id -> ...`, `roll_number -> ...`
5. **`categories`**: `category_id -> category_name, description, is_active`
6. **`products`**: `product_id -> seller_id, category_id, title, description, price, item_condition, status, created_at, updated_at`
7. **`product_images`**: `image_id -> product_id, image_url, is_primary, uploaded_at`
8. **`cart_items`**: `cart_item_id -> buyer_id, product_id, added_at`; Candidate key: `(buyer_id, product_id) -> cart_item_id, added_at`
9. **`orders`**: `order_id -> order_number, buyer_id, seller_id, total_amount, order_status, created_at, updated_at`; Candidate key: `order_number -> order_id, ...`
10. **`order_items`**: `order_item_id -> order_id, product_id, agreed_price`; Candidate key: `(order_id, product_id) -> order_item_id, agreed_price`
11. **`conversations`**: `conversation_id -> product_id, buyer_id, seller_id, created_at`; Candidate key: `(product_id, buyer_id) -> conversation_id, ...`
12. **`messages`**: `message_id -> conversation_id, sender_id, message_text, is_read, sent_at`
13. **`price_negotiations`**: `negotiation_id -> product_id, buyer_id, seller_id, offered_price, counter_price, status, created_at, updated_at`
14. **`contact_requests`**: `request_id -> requester_id, target_user_id, product_id, status, requested_at, responded_at`; Candidate key: `(requester_id, target_user_id, product_id) -> request_id, ...`
15. **`wishlists`**: `wishlist_id -> user_id, product_id, added_at`; Candidate key: `(user_id, product_id) -> wishlist_id, added_at`
16. **`pickup_locations`**: `location_id -> location_name, landmark_description, is_active`
17. **`pickup_schedules`**: `schedule_id -> order_id, location_id, proposed_by, scheduled_time, status, notes, created_at, updated_at`
18. **`reviews`**: `review_id -> order_id, reviewer_id, reviewee_id, rating, comment, created_at`; Candidate key: `(order_id, reviewer_id) -> review_id, ...`
19. **`notifications`**: `notification_id -> user_id, title, message, notification_type, reference_id, is_read, created_at`

---

## 5. Normalization Up to Third Normal Form (3NF)

### 5.1. First Normal Form (1NF)
- **Definition:** A relation is in 1NF if and only if all attribute values are atomic (indivisible) and there are no repeating groups or multi-valued attributes.
- **Application in Schema:**
  - Product images are separated into `product_images` rather than storing a comma-separated list of image URLs in `products`.
  - Academic details are separated into structured columns (`academic_year`, `semester`) rather than a freeform string like `"3rd Year / 5th Sem"`.
  - Pickup schedule records each proposed time as an atomic `DATETIME` field rather than unstructured strings.

### 5.2. Second Normal Form (2NF)
- **Definition:** A relation is in 2NF if it is in 1NF and no non-prime attribute is partially dependent on any candidate key (eliminates partial functional dependencies).
- **Application in Schema:**
  - In associative tables (`cart_items`, `order_items`, `wishlists`, `contact_requests`), surrogate primary keys (`cart_item_id`, `order_item_id`, etc.) are used alongside composite UNIQUE constraints.
  - In `order_items`, `agreed_price` depends on the specific product within that order, not on `order_id` alone. Product details (`title`, `description`) are not stored in `order_items` (which would cause partial dependency); they stay in `products`.

### 5.3. Third Normal Form (3NF)
- **Definition:** A relation is in 3NF if it is in 2NF and no non-prime attribute is transitively dependent on the primary key ($X \rightarrow Y$ and $Y \rightarrow Z$, where $Z$ is a non-prime attribute).
- **Application in Schema:**
  - **Departments:** Instead of storing `department_name` and `department_code` in `student_profiles`, we store `department_id`. This prevents `user_id -> department_id -> department_name`.
  - **Categories:** Storing `category_id` in `products` instead of storing `category_name` and `category_description` prevents transitive dependency.
  - **User Names and Emails:** Orders store only foreign keys `buyer_id` and `seller_id`. They do not duplicate user names or contact details, eliminating transitive dependencies.
  - **Historical Price Snapshot vs. Transitive Dependency:** In `order_items`, `agreed_price` is **not** a violation of 3NF. It represents an immutable historical financial snapshot at the time the order was negotiated/placed, independent of future price changes in `products.price`.

---

## 6. Redundancies and Anomaly Prevention

| Anomaly Type | Poor Design Scenario | Campus Thrift Marketplace Normalized Solution |
| :--- | :--- | :--- |
| **Insertion Anomaly** | If departments were stored inside `student_profiles`, the college could not add a new academic branch (e.g., "AI & Data Science") until a student registered in it. | A dedicated `departments` table allows administrators to create departments independently of enrolled students. |
| **Deletion Anomaly** | If categories were stored directly inside the `products` table, deleting the last remaining used "Drafter" product would accidentally delete the entire "Stationery & Drafting" category from the database. | A separate `categories` table persists product groupings regardless of active inventory counts. |
| **Update Anomaly** | If buyer/seller names and emails were stored redundantly in `orders`, `conversations`, and `messages`, a student changing their email would require updating dozens of rows across multiple tables. | User details reside solely in `users` and `student_profiles`. Changes reflect automatically across all relational joins. |

---

## 7. Key College Marketplace Design Solutions

### Requirement 8: Single Student Acting as Both Buyer and Seller
- A single user account in `users` handles both roles seamlessly.
- Role is determined by context:
  - When the student lists an item in `products`, their `user_id` is recorded as `seller_id`.
  - When the student adds an item to cart or orders, their `user_id` is recorded as `buyer_id`.
  - Both `buyer_id` and `seller_id` in `orders`, `conversations`, and `price_negotiations` reference `users.user_id`.

### Requirement 9: One Order Belongs to Exactly One Buyer and One Seller
- In `orders`, the foreign keys `buyer_id` and `seller_id` explicitly bind the transaction to one purchasing student and one selling student.
- To prevent a student from purchasing their own item:
  - Constraint: `CHECK (buyer_id <> seller_id)`.
  - In application logic, cart checkouts are partitioned by seller so each checkout generates a single-seller order.

### Requirement 10: Order Items Refer to Valid Products
- `order_items.product_id` enforces a foreign key referencing `products(product_id)`.
- Foreign key rule `ON DELETE RESTRICT` ensures a product that is part of an active order cannot be deleted from the database.

### Requirement 11: Only Completed Purchases Can Receive Reviews
- `reviews.order_id` links directly to `orders(order_id)`.
- Constraints:
  - `UNIQUE (order_id, reviewer_id)` ensures a student cannot leave multiple reviews for the same transaction.
  - `CHECK (reviewer_id <> reviewee_id)` prevents self-reviews.
  - Review submission logic checks `WHERE orders.order_status = 'completed'` before allowing an insert.

### Requirement 12: Consent-Based Contact Sharing
- The student's private phone number is stored in `student_profiles` and never displayed by default on public profile or product pages.
- Access to the phone number requires an approved record in `contact_requests` with `status = 'accepted'`.

### Requirement 13: Conversations Associated with Product, Buyer, and Seller
- `conversations` stores `product_id`, `buyer_id`, and `seller_id`.
- Constraint `UNIQUE (product_id, buyer_id)` prevents a buyer from opening multiple disjointed threads with the same seller for the same product.

### Requirement 14: Price Negotiation Linked to Product
- `price_negotiations` explicitly references `product_id`, `buyer_id`, and `seller_id`.
- Records offer prices, counter prices, and statuses (`pending`, `accepted`, `rejected`, `countered`).

### Requirement 15: Campus Pickup Scheduling & Notifications
- Predefined safe spots in `pickup_locations` prevent risky off-campus meetings.
- `pickup_schedules` records meeting times and location for confirmed orders.
- `notifications` records alerts triggered by messages, offers, and order status transitions.

### Requirement 16: Admin and Student Roles
- `roles` stores `'student'` and `'admin'`.
- `users.role_id` classifies access privileges, allowing administrators to moderate listings and monitor college metrics without polluting the student profile space.

### Payment Discipline:
- As mandated by project rules, **no Payments table or online payment processing exists**. Payments are settled in person peer-to-peer (cash/direct transfer) during campus handoff.
