# Problem Statement: Campus Thrift Marketplace

## 1. Project Overview
**Campus Thrift Marketplace** is a specialized, student-to-student second-hand marketplace platform developed specifically for a single college campus. The application enables enrolled students to buy, sell, negotiate, and exchange pre-owned goods—such as academic textbooks, lab aprons, drafters, electronic gadgets, bicycle accessories, and hostel utilities—within a trusted academic community.

---

## 2. Background and Context
Every academic year, college students invest heavily in textbooks, reference guides, laboratory equipment, calculators, hostel room essentials, and personal electronics. Upon completing a semester or graduating, these items frequently become redundant for senior students. At the same time, newly admitted or junior students require the exact same resources at affordable rates.

Currently, students attempt to buy and sell pre-owned items through informal channels, including:
1. **Informal Social Media and Messaging Groups:** WhatsApp, Telegram, or Instagram groups.
2. **Physical College Notice Boards:** Handwritten or printed paper notices.
3. **General Public Classified Platforms:** Websites such as OLX, Quikr, or Facebook Marketplace.

---

## 3. The Core Problem
Despite the clear supply and demand within a college campus, existing channels suffer from major drawbacks:

### 3.1. Inefficiencies in Informal Messaging Channels (WhatsApp/Telegram)
- **Unstructured and Volatile:** Listings are buried quickly by continuous text chatter; there is no category filtering, search index, or price sorting.
- **No Availability Tracking:** Buyers frequently contact sellers for items that were already sold days or weeks prior.
- **Privacy Intrusion:** Personal phone numbers are broadcast to large groups of hundreds of people.

### 3.2. Limitations of Physical Notice Boards
- **Low Reach and Visibility:** Physical flyers are limited to specific building corridors and quickly get torn or overwritten.
- **No Real-Time Interaction:** Potential buyers cannot instantly check item conditions, see multiple photos, or initiate a conversation.

### 3.3. Risks of Public Marketplace Platforms
- **Safety and Trust Concerns:** Open platforms connect students with unverified external strangers, increasing risks of fraud and unsafe off-campus encounters.
- **Irrelevant Geography:** Public platforms lack campus-specific context, making in-person exchanges inconvenient due to shipping costs or long travel distances.

---

## 4. The Proposed Solution
The **Campus Thrift Marketplace** solves these issues by establishing a centralized, verified, and campus-exclusive web application. 

### Key Solution Highlights:
1. **Strict Campus Boundary:** Only students with a verified college email address can register and interact on the platform.
2. **Dual-Role Participation:** Every registered student can seamlessly switch between acting as a buyer and a seller without creating multiple accounts.
3. **Organized Catalog and Filtering:** Items are categorized, searchable by keywords, sortable by price and date, and labeled with real-time availability status (Available, Reserved, Sold).
4. **Campus Pickup Scheduling:** Because all users belong to the same campus, handoffs occur at well-known, safe campus spots (e.g., Central Library, College Canteen, Main Gate) using scheduled meeting slots.
5. **Direct In-App Communication & Negotiation:** Buyers and sellers negotiate prices and finalize transaction terms directly through in-app messaging, with optional consent-based phone number sharing.
6. **No External Payment Dependency:** To keep the platform secure, transparent, and legally simple, no online payment gateways or UPI integrations are involved. Students inspect products in person and handle payments independently during campus handoff.

---

## 5. Objectives of the DBMS Project
From a Database Management Systems (DBMS) perspective, this project serves as a comprehensive real-world case study for:
- Designing a well-normalized relational database schema (3NF) in **MySQL**.
- Managing entity relationships (one-to-one, one-to-many, many-to-many) across users, product categories, listings, offers, order reservations, messages, wishlists, reviews, and pickup schedules.
- Enforcing referential integrity and database constraints (foreign keys, check constraints, default values, cascading actions).
- Executing optimized SQL queries (joins, aggregations, subqueries) for real-time search, catalog browsing, user activity history, and administrative analytics.

---

## 6. Target Audience & Stakeholders
1. **College Students (Buyers & Sellers):** Enrolled students seeking affordable campus essentials or looking to declutter their belongings sustainably.
2. **System Administrator:** College laboratory staff or faculty member responsible for monitoring listings, managing categories, handling reports, and ensuring campus platform compliance.
