# Project Requirements: Campus Thrift Marketplace

## 1. Introduction and Scope
This document specifies the software, functional, non-functional, and database requirements for the **Campus Thrift Marketplace** project. The project is designed for a single collegiate institution where verified students trade pre-owned items within campus boundaries.

---

## 2. Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (Vanilla ES6) | Clean, responsive, and beginner-friendly user interface without external framework complexity. |
| **Backend** | Python (Flask Framework) | Lightweight, modular RESTful routing, session management, and business logic. |
| **Database** | MySQL (8.x) | Primary relational database management system for persistent data storage and relational integrity. |
| **Database Tool** | MySQL Workbench | Visual schema design, EER modeling, table management, and SQL query execution. |

---

## 3. Core Project Constraints and Rules
The following strict boundaries govern the design and implementation of this system:
1. **Single College Exclusivity:** The system serves one specific institution. Registration is restricted to authorized college domain emails.
2. **Unified Dual-Role Model:** A single student account possesses both buying and selling privileges. There are no separate registration portals for buyers vs. sellers.
3. **Email Verification Mandate:** Accounts must be verified via an institutional email verification code/token before activating marketplace interactions.
4. **No Online Payment Processing:** The system intentionally excludes third-party payment gateways (Razorpay, Stripe, PayPal), UPI integrations, and a dedicated `Payments` table. All monetary arrangements are settled independently between students in person or via peer-to-peer discussion during product handoff.
5. **Relational Database Only:** MySQL is the exclusive database. No NoSQL databases (e.g., MongoDB, Firebase, CouchDB) are permitted.
6. **No Hardcoded Credentials:** Authentication must rely strictly on secure password hashing and real database records.
7. **Scope Discipline:** Only the 13 confirmed project features will be designed and implemented.

---

## 4. Functional Requirements

### 4.1. User & Authentication Management
- **FR-01:** The system shall permit students to register using their unique college email address (`@reva.edu.in` - REVA University institutional domain).
- **FR-02:** The system shall issue a verification token/code upon registration to validate student identity before account activation.
- **FR-03:** The system shall securely hash passwords (e.g., using `bcrypt` or `werkzeug.security`) prior to storing them in the MySQL database.
- **FR-04:** The system shall authenticate returning students and maintain user sessions securely.

### 4.2. Student Academic Profile Management
- **FR-05:** Each student shall have an academic profile including full name, student roll/registration number, department/branch, year of study, hostel or day-scholar status, and bio.
- **FR-06:** Students shall be able to update their academic details and view their personal transaction and listing histories.

### 4.3. Product Catalog and Inventory
- **FR-07:** Sellers shall be able to list items with a title, description, category, physical condition (e.g., New, Like New, Good, Fair), price, and image path.
- **FR-08:** The system shall maintain product availability states: `Available`, `Reserved`, and `Sold`.
- **FR-09:** Sellers shall have full control to edit product details or remove active listings.

### 4.4. Search, Filtering, and Sorting
- **FR-10:** Buyers shall be able to search for items using keywords matching product titles and descriptions.
- **FR-11:** Buyers shall be able to filter items by academic category, item condition, and price range.
- **FR-12:** Buyers shall be able to sort catalog results by price (low-to-high, high-to-low) and recency (newest first).

### 4.5. Cart and Order Reservation Management
- **FR-13:** Buyers shall be able to add available products to their shopping cart.
- **FR-14:** Buyers can place an order reservation, temporarily changing the product status to `Reserved` to prevent duplicate claims.
- **FR-15:** The system shall track order statuses: `Pending`, `Confirmed`, `Completed`, and `Cancelled`.

### 4.6. Communication & Price Negotiation
- **FR-16:** The system shall provide an in-app messaging feature enabling direct communication between buyers and sellers regarding a specific product.
- **FR-17:** The system shall provide a structured price negotiation mechanism allowing buyers to propose an offer price and sellers to accept, counter, or decline.
- **FR-18:** The system shall enforce consent-based contact sharing: personal contact numbers are hidden by default and only disclosed when a student explicitly grants permission.

### 4.7. Wishlist & In-Campus Pickup Coordination
- **FR-19:** Students shall be able to save items to a personal wishlist for future reference.
- **FR-20:** Buyers and sellers shall be able to schedule in-person handoffs by selecting verified campus pickup spots (e.g., College Library, Student Canteen, Main Gate) and agreed date/time slots.

### 4.8. Feedback and Notifications
- **FR-21:** Upon completing an exchange, buyers and sellers shall be able to submit numerical ratings and written reviews.
- **FR-22:** The system shall generate in-app notifications for negotiation offers, message replies, order confirmations, and pickup schedule updates.

### 4.9. Administrative Controls
- **FR-23:** Authorized administrators shall have a dedicated dashboard to monitor registered users, review flagged or prohibited listings, manage product categories, and inspect system statistics.

---

## 5. Non-Functional Requirements

### 5.1. Data Integrity and ACID Compliance
- The database schema must be organized in at least Third Normal Form (3NF) to eliminate data redundancy.
- Foreign key relationships must enforce referential integrity across all transactional tables (e.g., preventing orphaned messages or invalid order references).

### 5.2. Security
- Protection against common vulnerabilities:
  - **SQL Injection:** Prevention through parameterized queries / prepared statements in Python Flask.
  - **Cross-Site Scripting (XSS):** Proper input sanitization and template escaping.
  - **Session Hijacking:** Secure session cookies and access control checks on private endpoints.

### 5.3. Usability and Maintainability
- Intuitive navigation designed specifically for college students on desktop and mobile web browsers.
- Clean and modular directory layout separating presentation (`frontend/`), business logic (`backend/`), and schema scripts (`database/`).
- Easily understandable code with helpful comments suitable for academic viva and project demonstrations.

---

## 6. System Environment Requirements

### Minimum Software Requirements
- **Operating System:** Windows 10/11, Linux, or macOS
- **Backend Runtime:** Python 3.9 or higher
- **Web Framework:** Flask 2.x/3.x
- **Database Server:** MySQL Community Server 8.0 or higher
- **Database Client:** MySQL Workbench 8.0 CE
- **Web Browser:** Google Chrome, Mozilla Firefox, or Microsoft Edge (modern standards-compliant)
