# Campus Thrift Marketplace

An intra-college, student-to-student second-hand marketplace web application built as a Database Management Systems (DBMS) project.

---

## 1. Project Overview
**Campus Thrift Marketplace** provides a verified, exclusive platform for students within a single college to buy and sell pre-owned items such as textbooks, electronics, lab supplies, cycle accessories, and hostel essentials.

The project emphasizes clean, beginner-friendly, and modular architecture designed for effective demonstration during college project reviews and practical viva examinations.

---

## 2. Technology Stack

- **Frontend:** HTML5, CSS3, JavaScript (Vanilla ES6)
- **Backend:** Python (Flask Web Framework)
- **Database:** MySQL Community Server (8.x)
- **Database Management Tool:** MySQL Workbench

---

## 3. Important Project Rules & Scope
1. **Single College Exclusivity:** Operates exclusively within one institution; registration requires a valid college domain email.
2. **Dual-Role Functionality:** Any registered student can act as both a buyer and a seller from the same account.
3. **Email Verification:** Mandatory student verification via institutional email token/code.
4. **No Online Payment Processing:** To keep the platform secure, legal, and focused on pure DBMS principles, there is **no payment gateway, no UPI integration, and no `Payments` table**. Payments are arranged and settled peer-to-peer independently during in-person pickup.
5. **Relational Database Management System (RDBMS):** Powered exclusively by MySQL (no MongoDB, Firebase, or external cloud NoSQL).
6. **Real Database Authentication:** No hardcoded mock credentials; all user authentication is validated against hashed records in MySQL.
7. **Strict Feature Discipline:** Limited strictly to the 13 confirmed project features.

---

## 4. Confirmed Core Features (13)

1. **Student Registration & College Email Verification:** Restrict signups to verified campus students.
2. **Student Academic Profiles:** Showcase branch, year, hostel status, and ratings.
3. **Product Listing & Management:** Add, edit, and update status (`Available`, `Reserved`, `Sold`).
4. **Product Search, Filters & Sorting:** Discover items by keyword, category, condition, and price.
5. **Shopping Cart & Order Management:** Reserve items and track transaction statuses.
6. **In-App Messaging:** Direct communication between buyers and sellers per listing.
7. **Price Negotiation:** Structured offer and counter-offer functionality.
8. **Consent-Based Contact Sharing:** Protect privacy until phone numbers are mutually requested and approved.
9. **Wishlist:** Bookmark items for future purchase tracking.
10. **Campus Pickup Scheduling:** Coordinate handoffs at safe predefined campus spots (e.g., Library, Canteen).
11. **Ratings & Reviews:** 5-star rating and written reviews post-handoff.
12. **Notifications:** Real-time in-app alerts for offers, messages, and order status updates.
13. **Admin Dashboard:** Moderation panel for listings, categories, and campus user reports.

---

## 5. Project Directory Structure

```text
Campus_Thrift_Marketplace/
│
├── frontend/                     # Client-side presentation layer
│   ├── css/                      # Stylesheets for styling web pages
│   ├── js/                       # Client-side JavaScript for interactivity & API requests
│   ├── images/                   # Static images, icons, and placeholder assets
│   └── pages/                    # Individual HTML templates/views
│
├── backend/                      # Server-side business logic and APIs (Python Flask)
│
├── database/                     # MySQL database schema scripts and sample seed data
│
├── documentation/                # Project documentation for academic reports & viva
│   ├── problem_statement.md      # Background, problem analysis, and proposed solution
│   ├── project_requirements.md   # Functional, non-functional, and environment requirements
│   └── project_features.md       # Detailed breakdown of all 13 confirmed features
│
├── README.md                     # High-level project summary and documentation
└── .gitignore                    # Specifies files and folders to ignore in version control
```

---

## 6. Documentation Index
Detailed technical and academic documentation is available inside the `documentation/` directory:
- [Problem Statement](documentation/problem_statement.md)
- [Project Requirements](documentation/project_requirements.md)
- [Project Features](documentation/project_features.md)

---

## 7. Current Project Phase
- [x] Phase 1: Project structure initialization and core documentation
- [ ] Phase 2: Relational database schema design (ER / EER diagrams and MySQL DDL scripts)
- [ ] Phase 3: Backend Flask API development and database integration
- [ ] Phase 4: Frontend HTML/CSS/JavaScript UI construction
- [ ] Phase 5: Testing, demonstration preparation, and viva notes
