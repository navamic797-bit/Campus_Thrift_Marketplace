# Project Features: Campus Thrift Marketplace

This document outlines the **13 confirmed features** of the Campus Thrift Marketplace application. Each feature is detailed with its operational workflow, business logic, and anticipated Database Management System (DBMS) entity mappings.

---

## The 13 Confirmed Core Features

### 1. Student Registration and College Email Verification
- **Description:** Restricts access exclusively to students enrolled in the designated college.
- **Workflow:**
  1. Student enters registration details (Full Name, College Email, Password, Department, Student ID).
  2. The system validates the domain format (REVA University institutional domain: `@reva.edu.in`).
  3. A verification token or numeric OTP is generated and linked to the account.
  4. The account status is set to `Unverified` until the student enters the verification code, whereupon it changes to `Active`.
- **DBMS Mapping:**
  - Table: `users`
  - Key Fields: `user_id`, `email`, `password_hash`, `verification_token`, `is_verified`, `status`, `created_at`.

---

### 2. Student Academic Profiles
- **Description:** Captures student academic context to build trust and facilitate peer connections across departments and years.
- **Workflow:**
  1. Students can view and update their profile details (e.g., Department/Branch, Year/Semester, Hostel Name or Day Scholar status, Contact Preferences, Short Bio).
  2. The public view displays the student's ratings, member duration, and active listings, while hiding private sensitive data.
- **DBMS Mapping:**
  - Tables: `users`, `departments` (lookup table)
  - Key Fields: `department_id`, `roll_number`, `academic_year`, `hostel_or_day_scholar`, `bio`, `avatar_path`.

---

### 3. Product Listing and Management
- **Description:** Enables students to list pre-owned goods for sale and manage their active inventory.
- **Workflow:**
  1. The seller clicks "Post an Ad" / "Sell Item".
  2. Seller inputs title, description, category selection, price (INR), item condition (New, Like New, Good, Fair), and uploads photos.
  3. The seller can edit details, update price, or mark the item as `Available`, `Reserved`, or `Sold`.
  4. Once sold or withdrawn, the item status updates so buyers no longer see it as active.
- **DBMS Mapping:**
  - Tables: `products`, `categories`, `product_images`
  - Key Fields: `product_id`, `seller_id`, `category_id`, `title`, `description`, `price`, `item_condition`, `status` (`Available`, `Reserved`, `Sold`), `image_url`.

---

### 4. Product Search, Filters, and Sorting
- **Description:** Allows prospective buyers to quickly discover relevant items across the campus catalog.
- **Workflow:**
  1. **Search:** Text matching against product titles and descriptions.
  2. **Filtering:** Filtering by category (e.g., Books & Notes, Electronics, Stationery, Hostel Essentials), condition, and price bounds (min/max).
  3. **Sorting:** Ordering listings by newest first, price low-to-high, or price high-to-low.
- **DBMS Mapping:**
  - SQL Operations: `SELECT ... WHERE ... LIKE %query% AND category_id = ? AND price BETWEEN ? AND ? ORDER BY price ASC / created_at DESC`.

---

### 5. Shopping Cart and Order Management
- **Description:** Facilitates item reservations and tracking order lifecycles without financial transactions.
- **Workflow:**
  1. A buyer can add active products to a cart and initiate a checkout/reservation request.
  2. Placing a reservation marks the order as `Pending` and temporarily updates the product to `Reserved`.
  3. The seller can confirm the reservation (`Confirmed`).
  4. After in-person exchange and mutual agreement, the order status transitions to `Completed` (and product becomes `Sold`).
  5. Either party can cancel the reservation before completion, restoring product status to `Available`.
- **DBMS Mapping:**
  - Tables: `cart_items`, `orders`, `order_items`
  - Key Fields: `order_id`, `buyer_id`, `seller_id`, `order_status` (`Pending`, `Confirmed`, `Completed`, `Cancelled`), `created_at`.
  - *Note: No payment gateway or Payments table exists. Financial settlement is conducted independently peer-to-peer.*

---

### 6. In-App Messaging Between Buyers and Sellers
- **Description:** Built-in chat system enabling communication tied to specific products without exposing personal numbers upfront.
- **Workflow:**
  1. Buyer clicks "Message Seller" from any product listing.
  2. A conversation thread is created or retrieved, specifically referencing that product.
  3. Both parties exchange text messages to discuss condition details, negotiate, or coordinate meetings.
- **DBMS Mapping:**
  - Tables: `conversations`, `messages`
  - Key Fields: `conversation_id`, `product_id`, `buyer_id`, `seller_id`, `sender_id`, `message_text`, `is_read`, `sent_at`.

---

### 7. Price Negotiation
- **Description:** A structured offer/counter-offer mechanism within product interactions.
- **Workflow:**
  1. A buyer can make a formal offer lower than the listed asking price.
  2. The seller receives a notification and can **Accept**, **Reject**, or provide a **Counter-Offer**.
  3. If accepted, the agreed negotiated price updates the final order reservation amount.
- **DBMS Mapping:**
  - Table: `negotiations` (or `offers`)
  - Key Fields: `offer_id`, `product_id`, `buyer_id`, `seller_id`, `offered_price`, `counter_price`, `status` (`Pending`, `Accepted`, `Rejected`, `Countered`), `updated_at`.

---

### 8. Consent-Based Contact Sharing
- **Description:** Privacy protection feature ensuring phone numbers or personal handles are shared only with explicit permission.
- **Workflow:**
  1. By default, students' phone numbers and social links remain hidden on public profiles and listings.
  2. During a chat or negotiation, one student can send a "Request Contact Details" action.
  3. The other party explicitly approves or declines the request.
  4. If approved, contact info is unmasked only for that specific user.
- **DBMS Mapping:**
  - Table: `contact_requests`
  - Key Fields: `request_id`, `requester_id`, `owner_id`, `status` (`Pending`, `Granted`, `Declined`), `granted_at`.

---

### 9. Wishlist
- **Description:** Allows students to bookmark items they are interested in tracking.
- **Workflow:**
  1. A student clicks the "Save to Wishlist" (heart icon) on a product card or detail page.
  2. The item is saved to their personal wishlist view.
  3. Students can remove items from the wishlist at any time.
  4. If an item on the wishlist is marked `Sold`, the wishlist reflects its updated status.
- **DBMS Mapping:**
  - Table: `wishlists`
  - Key Fields: `wishlist_id`, `user_id`, `product_id`, `added_at`.

---

### 10. Campus Pickup Scheduling
- **Description:** Coordinates a safe, verifiable in-person meeting on college grounds for product handover.
- **Workflow:**
  1. After an order is confirmed, the buyer or seller suggests a pickup schedule.
  2. The user selects from predefined safe campus locations (e.g., Central Library, College Canteen, Main Gate Security Desk, Department Quadrangle).
  3. The user picks a meeting date and time slot.
  4. The other party reviews and confirms or suggests an alternate slot.
- **DBMS Mapping:**
  - Tables: `pickup_locations` (master list), `pickup_schedules`
  - Key Fields: `schedule_id`, `order_id`, `location_id`, `scheduled_time`, `status` (`Proposed`, `Agreed`, `Completed`, `Rescheduled`).

---

### 11. Ratings and Reviews
- **Description:** Establishes accountability and community trust through post-transaction feedback.
- **Workflow:**
  1. Once an order is marked `Completed`, both buyer and seller are prompted to rate the interaction.
  2. Users provide a rating (1 to 5 stars) and an optional written feedback review regarding punctuality, item condition accuracy, and communication.
  3. Average user ratings are dynamically computed and displayed on academic profiles.
- **DBMS Mapping:**
  - Table: `reviews`
  - Key Fields: `review_id`, `order_id`, `reviewer_id`, `reviewee_id`, `rating`, `comment`, `created_at`.

---

### 12. Notifications
- **Description:** Informs users of important account events, incoming messages, and order updates.
- **Workflow:**
  1. System triggers notifications when:
     - A user receives a new message.
     - A new negotiation offer is proposed, accepted, or rejected.
     - An order status changes (`Pending` → `Confirmed` → `Completed`).
     - A pickup schedule is proposed or confirmed.
  2. Students see an unread badge and can view a notification drawer/page, marking alerts as read.
- **DBMS Mapping:**
  - Table: `notifications`
  - Key Fields: `notification_id`, `user_id`, `title`, `message`, `reference_type` (`Order`, `Message`, `Offer`, `Schedule`), `reference_id`, `is_read`, `created_at`.

---

### 13. Admin Dashboard
- **Description:** Comprehensive control center for platform administration and college moderation.
- **Workflow:**
  1. College administrator logs in with elevated credentials.
  2. Admin views high-level dashboard metrics: total registered students, total active listings, products sold, and active pickup schedules.
  3. Admin can inspect listings, deactivate fraudulent or prohibited items, manage item categories, and manage/suspend student accounts violating college rules.
- **DBMS Mapping:**
  - Access to administrative views across `users`, `products`, `categories`, and `orders`.
  - Administrative role identification via `users.role` (e.g., `'student'` vs `'admin'`).

---

## Feature-to-Entity Mapping Summary

| # | Feature Name | Primary Database Tables |
| :---: | :--- | :--- |
| **1** | Student registration & email verification | `users` |
| **2** | Student academic profiles | `users`, `departments` |
| **3** | Product listing and management | `products`, `categories`, `product_images` |
| **4** | Product search, filters and sorting | `products`, `categories` |
| **5** | Shopping cart & order management | `cart_items`, `orders`, `order_items` |
| **6** | In-app messaging | `conversations`, `messages` |
| **7** | Price negotiation | `negotiations` / `offers` |
| **8** | Consent-based contact sharing | `contact_requests` |
| **9** | Wishlist | `wishlists` |
| **10** | Campus pickup scheduling | `pickup_locations`, `pickup_schedules` |
| **11** | Ratings and reviews | `reviews` |
| **12** | Notifications | `notifications` |
| **13** | Admin dashboard | `users` (admin role), aggregate queries across all tables |
