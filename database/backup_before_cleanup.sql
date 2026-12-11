-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: campus_thrift_db
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `campus_thrift_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `campus_thrift_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `campus_thrift_db`;

--
-- Table structure for table `cart_items`
--

DROP TABLE IF EXISTS `cart_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cart_items` (
  `cart_item_id` int NOT NULL AUTO_INCREMENT,
  `buyer_id` int NOT NULL,
  `product_id` int NOT NULL,
  `added_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`cart_item_id`),
  UNIQUE KEY `uq_cart_buyer_product` (`buyer_id`,`product_id`),
  KEY `fk_cart_product` (`product_id`),
  CONSTRAINT `fk_cart_buyer` FOREIGN KEY (`buyer_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_cart_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cart_items`
--

LOCK TABLES `cart_items` WRITE;
/*!40000 ALTER TABLE `cart_items` DISABLE KEYS */;
INSERT INTO `cart_items` VALUES (1,3,4,'2026-11-19 18:54:22'),(2,3,5,'2026-11-19 18:54:22'),(3,5,8,'2026-11-19 18:54:22'),(4,5,14,'2026-11-19 18:54:22'),(5,7,11,'2026-11-19 18:54:22'),(6,9,7,'2026-11-19 18:54:22'),(7,10,10,'2026-11-19 18:54:22'),(8,11,13,'2026-11-19 18:54:22'),(9,12,5,'2026-11-19 18:54:22'),(10,2,11,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `cart_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `category_id` int NOT NULL AUTO_INCREMENT,
  `category_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`category_id`),
  UNIQUE KEY `category_name` (`category_name`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (1,'Textbooks & Reference Guides','Prescribed college textbooks, question banks, and notes',1),(2,'Calculators & Electronics','Scientific calculators, Arduino kits, sensors, and cables',1),(3,'Lab Equipment & Aprons','White laboratory coats, splash goggles, and dissecting kits',1),(4,'Engineering Graphics & Drafting','Mini-drafters, drawing boards, compass boxes, and T-squares',1),(5,'Hostel Essentials & Furniture','Study tables, plastic chairs, laundry buckets, and shoe racks',1),(6,'Bicycles & Campus Commute','Campus cycles, chain locks, helmets, and transport accessories',1),(7,'Stationery & Project Supplies','Ring binders, chart holders, prototyping boards, and art kits',1),(8,'Sports & Fitness Gear','Badminton rackets, dumbbells, cricket kits, and footballs',1),(9,'Room Appliances & Lighting','Desk study lamps, electric kettles, and room coolers',1),(10,'Bags & Backpacks','College backpacks, laptop bags, and gym duffel bags',1);
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `contact_requests`
--

DROP TABLE IF EXISTS `contact_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `contact_requests` (
  `request_id` int NOT NULL AUTO_INCREMENT,
  `requester_id` int NOT NULL,
  `target_user_id` int NOT NULL,
  `product_id` int DEFAULT NULL,
  `status` enum('pending','accepted','rejected') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `requested_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `responded_at` datetime DEFAULT NULL,
  PRIMARY KEY (`request_id`),
  UNIQUE KEY `uq_contact_req` (`requester_id`,`target_user_id`,`product_id`),
  KEY `fk_contact_target` (`target_user_id`),
  KEY `fk_contact_product` (`product_id`),
  CONSTRAINT `fk_contact_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_contact_requester` FOREIGN KEY (`requester_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `fk_contact_target` FOREIGN KEY (`target_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `chk_contact_distinct` CHECK ((`requester_id` <> `target_user_id`))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `contact_requests`
--

LOCK TABLES `contact_requests` WRITE;
/*!40000 ALTER TABLE `contact_requests` DISABLE KEYS */;
INSERT INTO `contact_requests` VALUES (1,3,2,1,'accepted','2026-11-19 18:54:22','2026-11-15 10:30:00'),(2,5,2,2,'accepted','2026-11-19 18:54:22','2026-11-16 11:15:00'),(3,5,4,3,'accepted','2026-11-19 18:54:22','2026-11-17 14:00:00'),(4,7,8,6,'accepted','2026-11-19 18:54:22','2026-11-17 16:45:00'),(5,3,12,9,'accepted','2026-11-19 18:54:22','2026-11-18 09:20:00'),(6,9,8,7,'pending','2026-11-19 18:54:22',NULL),(7,11,10,8,'pending','2026-11-19 18:54:22',NULL),(8,2,7,10,'accepted','2026-11-19 18:54:22','2026-11-18 17:10:00'),(9,5,9,12,'accepted','2026-11-19 18:54:22','2026-11-16 13:00:00'),(10,12,3,11,'rejected','2026-11-19 18:54:22','2026-11-17 18:30:00');
/*!40000 ALTER TABLE `contact_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `conversations`
--

DROP TABLE IF EXISTS `conversations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conversations` (
  `conversation_id` int NOT NULL AUTO_INCREMENT,
  `product_id` int NOT NULL,
  `buyer_id` int NOT NULL,
  `seller_id` int NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`conversation_id`),
  UNIQUE KEY `uq_conv_product_buyer` (`product_id`,`buyer_id`),
  KEY `fk_conversations_buyer` (`buyer_id`),
  KEY `fk_conversations_seller` (`seller_id`),
  CONSTRAINT `fk_conversations_buyer` FOREIGN KEY (`buyer_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_conversations_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_conversations_seller` FOREIGN KEY (`seller_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_conv_parties` CHECK ((`buyer_id` <> `seller_id`))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conversations`
--

LOCK TABLES `conversations` WRITE;
/*!40000 ALTER TABLE `conversations` DISABLE KEYS */;
INSERT INTO `conversations` VALUES (1,1,3,2,'2026-11-19 18:54:22'),(2,2,5,2,'2026-11-19 18:54:22'),(3,3,5,4,'2026-11-19 18:54:22'),(4,6,7,8,'2026-11-19 18:54:22'),(5,9,3,12,'2026-11-19 18:54:22'),(6,7,9,8,'2026-11-19 18:54:22'),(7,8,11,10,'2026-11-19 18:54:22'),(8,10,2,7,'2026-11-19 18:54:22'),(9,12,5,9,'2026-11-19 18:54:22'),(10,11,12,3,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `conversations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `departments`
--

DROP TABLE IF EXISTS `departments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `departments` (
  `department_id` int NOT NULL AUTO_INCREMENT,
  `department_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `department_code` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`department_id`),
  UNIQUE KEY `department_name` (`department_name`),
  UNIQUE KEY `department_code` (`department_code`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `departments`
--

LOCK TABLES `departments` WRITE;
/*!40000 ALTER TABLE `departments` DISABLE KEYS */;
INSERT INTO `departments` VALUES (1,'Computer Science & Engineering','CSE'),(2,'Electronics & Communication Engineering','ECE'),(3,'Mechanical Engineering','ME'),(4,'Civil Engineering','CE'),(5,'Electrical & Electronics Engineering','EEE'),(6,'Information Technology','IT'),(7,'Chemical Engineering','CHE'),(8,'Biotechnology','BT'),(9,'Architecture & Planning','ARCH'),(10,'Master of Business Administration','MBA');
/*!40000 ALTER TABLE `departments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `messages`
--

DROP TABLE IF EXISTS `messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `messages` (
  `message_id` int NOT NULL AUTO_INCREMENT,
  `conversation_id` int NOT NULL,
  `sender_id` int NOT NULL,
  `message_text` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_read` tinyint(1) NOT NULL DEFAULT '0',
  `sent_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`message_id`),
  KEY `fk_messages_sender` (`sender_id`),
  KEY `idx_messages_conv_time` (`conversation_id`,`sent_at`),
  CONSTRAINT `fk_messages_conversation` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`conversation_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_messages_sender` FOREIGN KEY (`sender_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `messages`
--

LOCK TABLES `messages` WRITE;
/*!40000 ALTER TABLE `messages` DISABLE KEYS */;
INSERT INTO `messages` VALUES (1,1,3,'Hi Aravind! Is the BS Grewal mathematics book still available?',1,'2026-11-19 18:54:22'),(2,1,2,'Yes Priya, still available. Condition is spotless, no markings.',1,'2026-11-19 18:54:22'),(3,1,3,'Great! I would like to take it at 450.',1,'2026-11-19 18:54:22'),(4,2,5,'Hello, will you accept 800 for the ClassWiz calculator?',1,'2026-11-19 18:54:22'),(5,2,2,'Sure Ananya, 800 works for me. Can we meet near the Library?',1,'2026-11-19 18:54:22'),(6,2,5,'Perfect, I will place the order reservation now.',1,'2026-11-19 18:54:22'),(7,3,5,'Hi Rohan, does the mini drafter include the table clamp?',1,'2026-11-19 18:54:22'),(8,3,4,'Yes Ananya, both steel clamp and carrying case are intact.',1,'2026-11-19 18:54:22'),(9,4,7,'Hello Vikram, what size is the lab coat?',1,'2026-11-19 18:54:22'),(10,4,8,'It is Size L, washed and pressed. Goggles are scratch-free.',1,'2026-11-19 18:54:22'),(11,5,3,'Hi Siddharth, how are the cycle tires? Any punctures?',1,'2026-11-19 18:54:22'),(12,5,12,'Both tires are in solid condition, recently serviced last month.',1,'2026-11-19 18:54:22'),(13,6,9,'Vikram, would you take 1650 for the cooler? I am in Hostel Block B.',0,'2026-11-19 18:54:22'),(14,7,11,'Rahul, can I see the drawing board tomorrow before noon?',0,'2026-11-19 18:54:22'),(15,8,2,'Sneha, is this the 9th edition of the Dinosaur book?',1,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `messages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `notification_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `message` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `notification_type` enum('message','offer','order','pickup','system') COLLATE utf8mb4_unicode_ci NOT NULL,
  `reference_id` int DEFAULT NULL,
  `is_read` tinyint(1) NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`notification_id`),
  KEY `idx_notifications_user_unread` (`user_id`,`is_read`),
  CONSTRAINT `fk_notifications_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (1,2,'Order Completed','Your order ORD-2026-001 for B.S. Grewal has been marked completed.','order',1,1,'2026-11-19 18:54:22'),(2,3,'New Review Received','Aravind Sharma rated your transaction 5 stars.','system',1,1,'2026-11-19 18:54:22'),(3,2,'New Price Offer','Ananya Deshmukh offered 750 for Casio Scientific Calculator.','offer',1,1,'2026-11-19 18:54:22'),(4,5,'Offer Countered','Aravind Sharma sent a counter offer of 800 for Casio Calculator.','offer',1,1,'2026-11-19 18:54:22'),(5,4,'Pickup Schedule Confirmed','Pickup confirmed for Omega Mini Drafter on Nov 20, 5:00 PM at Workshop Quadrangle.','pickup',3,0,'2026-11-19 18:54:22'),(6,5,'Pickup Schedule Confirmed','Pickup confirmed for Omega Mini Drafter on Nov 20, 5:00 PM at Workshop Quadrangle.','pickup',3,0,'2026-11-19 18:54:22'),(7,8,'New Message','Sneha Patel sent you a message regarding Cotton Lab Coat.','message',4,1,'2026-11-19 18:54:22'),(8,12,'Pickup Proposed','Priya Nair proposed test ride and pickup on Nov 21 at Hostel B Porch.','pickup',5,0,'2026-11-19 18:54:22'),(9,8,'Price Offer Received','Divya Menon offered 1500 for Symphony Room Cooler.','offer',4,0,'2026-11-19 18:54:22'),(10,7,'Contact Details Shared','Aravind Sharma accepted your contact exchange request.','system',8,1,'2026-11-19 18:54:22'),(11,9,'Order Completed','Order ORD-2026-009 for Dissection Kit has been marked completed.','order',9,1,'2026-11-19 18:54:22'),(12,12,'Order Cancelled','Order ORD-2026-010 for Microelectronic Circuits was cancelled.','order',10,1,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `order_item_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int NOT NULL,
  `agreed_price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`order_item_id`),
  UNIQUE KEY `uq_order_product` (`order_id`,`product_id`),
  KEY `fk_order_items_product` (`product_id`),
  CONSTRAINT `fk_order_items_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_order_items_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_order_items_price` CHECK ((`agreed_price` >= 0.00))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,1,450.00),(2,2,2,800.00),(3,3,3,350.00),(4,4,6,220.00),(5,5,9,2000.00),(6,6,7,1650.00),(7,7,8,450.00),(8,8,10,500.00),(9,9,12,300.00),(10,10,11,600.00);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `order_id` int NOT NULL AUTO_INCREMENT,
  `order_number` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `buyer_id` int NOT NULL,
  `seller_id` int NOT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `order_status` enum('pending','confirmed','completed','cancelled') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`order_id`),
  UNIQUE KEY `order_number` (`order_number`),
  KEY `idx_orders_buyer` (`buyer_id`),
  KEY `idx_orders_seller` (`seller_id`),
  KEY `idx_orders_status` (`order_status`),
  CONSTRAINT `fk_orders_buyer` FOREIGN KEY (`buyer_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_orders_seller` FOREIGN KEY (`seller_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_orders_amount` CHECK ((`total_amount` >= 0.00)),
  CONSTRAINT `chk_orders_distinct_parties` CHECK ((`buyer_id` <> `seller_id`))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'ORD-2026-001',3,2,450.00,'completed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(2,'ORD-2026-002',5,2,800.00,'completed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(3,'ORD-2026-003',5,4,350.00,'completed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(4,'ORD-2026-004',7,8,220.00,'completed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(5,'ORD-2026-005',3,12,2000.00,'confirmed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(6,'ORD-2026-006',9,8,1650.00,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22'),(7,'ORD-2026-007',11,10,450.00,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22'),(8,'ORD-2026-008',2,7,500.00,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22'),(9,'ORD-2026-009',5,9,300.00,'completed','2026-11-19 18:54:22','2026-11-19 18:54:22'),(10,'ORD-2026-010',12,3,600.00,'cancelled','2026-11-19 18:54:22','2026-11-19 18:54:22');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pickup_locations`
--

DROP TABLE IF EXISTS `pickup_locations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pickup_locations` (
  `location_id` int NOT NULL AUTO_INCREMENT,
  `location_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `landmark_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`location_id`),
  UNIQUE KEY `location_name` (`location_name`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pickup_locations`
--

LOCK TABLES `pickup_locations` WRITE;
/*!40000 ALTER TABLE `pickup_locations` DISABLE KEYS */;
INSERT INTO `pickup_locations` VALUES (1,'Central Library Foyer','Ground floor entrance near bag counter & turnstiles',1),(2,'Student Canteen Lawn Steps','Covered seating facing the main cafeteria amphitheater',1),(3,'Main Campus Security Gate #1','Designated waiting bench near visitor registration desk',1),(4,'Mechanical Workshop Quadrangle','Covered breezeway adjacent to CAD drafting laboratory',1),(5,'Sports Complex Pavilion','Open grandstand facing badminton and basketball courts',1),(6,'Admin Block Foyer','Well-lit area next to the campus bank ATM kiosk',1),(7,'Hostel Block A Lounge Area','Ground floor common recreation hall and reception',1),(8,'Hostel Block B Front Porch','Covered portico near cycle parking stands',1),(9,'Electrical Sciences Block Atrium','Central skylight plaza between EEE and ECE department wings',1),(10,'College Auditorium Plaza','Wide outdoor steps in front of the main seminar hall',1);
/*!40000 ALTER TABLE `pickup_locations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pickup_schedules`
--

DROP TABLE IF EXISTS `pickup_schedules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pickup_schedules` (
  `schedule_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `location_id` int NOT NULL,
  `proposed_by` int NOT NULL,
  `scheduled_time` datetime NOT NULL,
  `status` enum('proposed','confirmed','completed','rescheduled','cancelled') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'proposed',
  `notes` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`schedule_id`),
  KEY `fk_schedules_order` (`order_id`),
  KEY `fk_schedules_location` (`location_id`),
  KEY `fk_schedules_proposed_by` (`proposed_by`),
  CONSTRAINT `fk_schedules_location` FOREIGN KEY (`location_id`) REFERENCES `pickup_locations` (`location_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_schedules_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_schedules_proposed_by` FOREIGN KEY (`proposed_by`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pickup_schedules`
--

LOCK TABLES `pickup_schedules` WRITE;
/*!40000 ALTER TABLE `pickup_schedules` DISABLE KEYS */;
INSERT INTO `pickup_schedules` VALUES (1,1,1,3,'2026-11-15 16:30:00','completed','Exchange completed smoothly at Library lobby.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(2,2,1,5,'2026-11-16 13:15:00','completed','Calculator tested and verified on site.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(3,3,4,4,'2026-11-20 17:00:00','confirmed','Meeting after engineering mechanics lab.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(4,4,9,8,'2026-11-18 12:45:00','completed','Lab coat handed over during lunch hour.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(5,5,8,12,'2026-11-21 16:00:00','confirmed','Test ride scheduled near hostel cycle stand.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(6,6,7,9,'2026-11-22 18:30:00','proposed','Buyer proposed evening pickup at Hostel A.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(7,7,10,11,'2026-11-22 14:00:00','proposed','Meeting at Auditorium steps after class.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(8,8,2,2,'2026-11-23 13:00:00','proposed','Meet at Canteen lawn during break.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(9,9,1,9,'2026-11-17 15:30:00','completed','Dissection kit handed over with case.','2026-11-19 18:54:22','2026-11-19 18:54:22'),(10,10,6,12,'2026-11-19 11:00:00','cancelled','Schedule cancelled as order was cancelled.','2026-11-19 18:54:22','2026-11-19 18:54:22');
/*!40000 ALTER TABLE `pickup_schedules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `price_negotiations`
--

DROP TABLE IF EXISTS `price_negotiations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `price_negotiations` (
  `negotiation_id` int NOT NULL AUTO_INCREMENT,
  `product_id` int NOT NULL,
  `buyer_id` int NOT NULL,
  `seller_id` int NOT NULL,
  `offered_price` decimal(10,2) NOT NULL,
  `counter_price` decimal(10,2) DEFAULT NULL,
  `status` enum('pending','accepted','rejected','countered','expired') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`negotiation_id`),
  KEY `fk_negotiations_product` (`product_id`),
  KEY `fk_negotiations_buyer` (`buyer_id`),
  KEY `fk_negotiations_seller` (`seller_id`),
  CONSTRAINT `fk_negotiations_buyer` FOREIGN KEY (`buyer_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_negotiations_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_negotiations_seller` FOREIGN KEY (`seller_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_negotiations_counter` CHECK (((`counter_price` is null) or (`counter_price` > 0.00))),
  CONSTRAINT `chk_negotiations_offered` CHECK ((`offered_price` > 0.00)),
  CONSTRAINT `chk_negotiations_parties` CHECK ((`buyer_id` <> `seller_id`))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `price_negotiations`
--

LOCK TABLES `price_negotiations` WRITE;
/*!40000 ALTER TABLE `price_negotiations` DISABLE KEYS */;
INSERT INTO `price_negotiations` VALUES (1,2,5,2,750.00,800.00,'accepted','2026-11-19 18:54:22','2026-11-19 18:54:22'),(2,3,5,4,300.00,350.00,'accepted','2026-11-19 18:54:22','2026-11-19 18:54:22'),(3,5,3,6,950.00,1050.00,'countered','2026-11-19 18:54:22','2026-11-19 18:54:22'),(4,7,9,8,1500.00,1650.00,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22'),(5,8,11,10,400.00,450.00,'accepted','2026-11-19 18:54:22','2026-11-19 18:54:22'),(6,9,3,12,1900.00,2000.00,'accepted','2026-11-19 18:54:22','2026-11-19 18:54:22'),(7,10,2,7,450.00,500.00,'accepted','2026-11-19 18:54:22','2026-11-19 18:54:22'),(8,11,12,3,500.00,580.00,'rejected','2026-11-19 18:54:22','2026-11-19 18:54:22'),(9,13,11,12,600.00,700.00,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22'),(10,14,5,6,120.00,NULL,'pending','2026-11-19 18:54:22','2026-11-19 18:54:22');
/*!40000 ALTER TABLE `price_negotiations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `product_images`
--

DROP TABLE IF EXISTS `product_images`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `product_images` (
  `image_id` int NOT NULL AUTO_INCREMENT,
  `product_id` int NOT NULL,
  `image_url` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_primary` tinyint(1) NOT NULL DEFAULT '0',
  `uploaded_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`image_id`),
  KEY `fk_images_product` (`product_id`),
  CONSTRAINT `fk_images_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `product_images`
--

LOCK TABLES `product_images` WRITE;
/*!40000 ALTER TABLE `product_images` DISABLE KEYS */;
INSERT INTO `product_images` VALUES (1,1,'/images/products/math_grewal_front.jpg',1,'2026-11-19 18:54:22'),(2,2,'/images/products/casio_fx991ex.jpg',1,'2026-11-19 18:54:22'),(3,3,'/images/products/omega_mini_drafter.jpg',1,'2026-11-19 18:54:22'),(4,4,'/images/products/nilkamal_chair.jpg',1,'2026-11-19 18:54:22'),(5,5,'/images/products/arduino_starter_kit.jpg',1,'2026-11-19 18:54:22'),(6,6,'/images/products/labcoat_goggles.jpg',1,'2026-11-19 18:54:22'),(7,7,'/images/products/room_cooler_symphony.jpg',1,'2026-11-19 18:54:22'),(8,8,'/images/products/a2_drawing_board.jpg',1,'2026-11-19 18:54:22'),(9,9,'/images/products/hero_sprint_cycle.jpg',1,'2026-11-19 18:54:22'),(10,10,'/images/products/operating_systems_book.jpg',1,'2026-11-19 18:54:22'),(11,11,'/images/products/sedra_smith_microelectronics.jpg',1,'2026-11-19 18:54:22'),(12,12,'/images/products/biotech_dissection_kit.jpg',1,'2026-11-19 18:54:22'),(13,13,'/images/products/yonex_badminton_racket.jpg',1,'2026-11-19 18:54:22'),(14,14,'/images/products/project_binders.jpg',1,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `product_images` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `product_id` int NOT NULL AUTO_INCREMENT,
  `seller_id` int NOT NULL,
  `category_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `item_condition` enum('brand_new','like_new','good','fair') COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` enum('available','reserved','sold','archived') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'available',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`product_id`),
  KEY `idx_products_category` (`category_id`),
  KEY `idx_products_status` (`status`),
  KEY `idx_products_price` (`price`),
  KEY `idx_products_created` (`created_at`),
  KEY `idx_products_seller` (`seller_id`),
  CONSTRAINT `fk_products_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`category_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_products_seller` FOREIGN KEY (`seller_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_products_price` CHECK ((`price` >= 0.00))
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,2,1,'Higher Engineering Mathematics - B.S. Grewal (44th Ed)','Pristine condition textbook, no torn pages or highlighting. Prescribed for 1st & 2nd year math.',450.00,'like_new','sold','2026-11-19 18:54:22','2026-11-19 18:54:22'),(2,2,2,'Casio FX-991EX ClassWiz Scientific Calculator','Natural textbook display with 552 functions. Clean solar panel and fresh battery included.',850.00,'like_new','sold','2026-11-19 18:54:22','2026-11-19 18:54:22'),(3,4,4,'Omega Mini Drafter with Canvas Carry Bag','Steel clamp with 360-degree protractor head. Used only during 1st year engineering drawing.',350.00,'good','reserved','2026-11-19 18:54:22','2026-11-19 18:54:22'),(4,4,5,'Nilkamal Sturdy Plastic Study Chair (Blue)','Ergonomic hostel study chair, strong back support with zero cracks or wobbling.',320.00,'good','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(5,6,2,'Arduino Uno R3 Starter Kit with Sensor Bundle','Complete kit with Uno board, breadboard, ultrasonic sensor, servo motor, jumper wires, and LEDs.',1100.00,'like_new','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(6,8,3,'Cotton Lab Coat (Size L) & Chemical Splash Goggles','Clean white lab coat with embroidered college crest and scratch-free UV protective goggles.',220.00,'good','sold','2026-11-19 18:54:22','2026-11-19 18:54:22'),(7,8,9,'Symphony Personal Room Air Cooler (12 Litre)','Compact personal honeycomb evaporative cooler. Perfect for hostel summers with low power draw.',1750.00,'fair','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(8,10,4,'A2 Wooden Drawing Board with Seasoned Pine T-Square','Smooth working surface, straight ebony edge for architectural and mechanical drafting.',480.00,'good','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(9,12,6,'Hero Sprint 26T Single Speed Mountain Cycle','Smooth campus bicycle with heavy duty cable lock, bell, and sturdy kickstand.',2100.00,'good','reserved','2026-11-19 18:54:22','2026-11-19 18:54:22'),(10,7,1,'Operating System Concepts - Silberschatz (9th Ed)','Comprehensive international edition reference book for CS/IT core operating systems course.',550.00,'like_new','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(11,3,1,'Microelectronic Circuits - Sedra & Smith (7th Ed)','Clear pages with intact hardcover. Indispensable for ECE analog circuits courses.',600.00,'good','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(12,9,3,'Complete Medical & Biotech Dissection Kit','14-piece stainless steel surgical instruments in black zippered case. Sanitized and sharp.',300.00,'like_new','sold','2026-11-19 18:54:22','2026-11-19 18:54:22'),(13,12,8,'Yonex Carbonex 8000 Badminton Racket','Lightweight carbon frame strung at 23 lbs. Clean grip, minor aesthetic paint chips.',750.00,'good','available','2026-11-19 18:54:22','2026-11-19 18:54:22'),(14,6,7,'Set of 5 Hardbound Project Binding Folders','Standard black rexin project report folders with golden college lettering.',150.00,'brand_new','available','2026-11-19 18:54:22','2026-11-19 18:54:22');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `review_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `reviewer_id` int NOT NULL,
  `reviewee_id` int NOT NULL,
  `rating` tinyint NOT NULL,
  `comment` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`review_id`),
  UNIQUE KEY `uq_order_reviewer` (`order_id`,`reviewer_id`),
  KEY `fk_reviews_reviewer` (`reviewer_id`),
  KEY `idx_reviews_reviewee` (`reviewee_id`),
  CONSTRAINT `fk_reviews_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_reviews_reviewee` FOREIGN KEY (`reviewee_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_reviews_reviewer` FOREIGN KEY (`reviewer_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_review_distinct_parties` CHECK ((`reviewer_id` <> `reviewee_id`)),
  CONSTRAINT `chk_review_rating` CHECK ((`rating` between 1 and 5))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
INSERT INTO `reviews` VALUES (1,1,3,2,5,'Aravind was punctual and the mathematics textbook was in mint condition. Highly recommended seller!','2026-11-19 18:54:22'),(2,1,2,3,5,'Priya arrived right on time and transaction was pleasant and quick.','2026-11-19 18:54:22'),(3,2,5,2,5,'Calculator works flawlessly. Seller even brought extra cells. Great experience!','2026-11-19 18:54:22'),(4,2,2,5,5,'Smooth negotiation and polite communication from Ananya.','2026-11-19 18:54:22'),(5,4,7,8,4,'Lab coat was very clean as described, though goggles had minor cosmetic dust. Good deal overall.','2026-11-19 18:54:22'),(6,4,8,7,5,'Sneha was very easy to coordinate with and met punctually at the ECE atrium.','2026-11-19 18:54:22'),(7,9,5,9,5,'Dissection kit is clean, fully equipped, and saved me a lot of money compared to retail.','2026-11-19 18:54:22'),(8,9,9,5,5,'Ananya is a reliable buyer. Met right on time at Central Library.','2026-11-19 18:54:22'),(9,3,5,4,5,'Mini drafter was in excellent condition, clamp worked well for drafting assignments.','2026-11-19 18:54:22'),(10,3,4,5,5,'Quick exchange and responsive communication at the Workshop quadrangle.','2026-11-19 18:54:22');
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `role_id` int NOT NULL AUTO_INCREMENT,
  `role_name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`role_id`),
  UNIQUE KEY `role_name` (`role_name`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'admin','Institutional administrator with catalog moderation and reporting privileges'),(2,'student','Enrolled college student with dual buyer and seller privileges');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `student_profiles`
--

DROP TABLE IF EXISTS `student_profiles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `student_profiles` (
  `profile_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `department_id` int NOT NULL,
  `full_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `roll_number` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `academic_year` tinyint NOT NULL,
  `semester` tinyint NOT NULL,
  `hostel_or_day_scholar` enum('hosteller','day_scholar') COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone_number` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `bio` text COLLATE utf8mb4_unicode_ci,
  `profile_pic_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`profile_id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `roll_number` (`roll_number`),
  KEY `fk_profiles_department` (`department_id`),
  CONSTRAINT `fk_profiles_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`department_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_profiles_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_profile_semester` CHECK ((`semester` between 1 and 10)),
  CONSTRAINT `chk_profile_year` CHECK ((`academic_year` between 1 and 5))
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `student_profiles`
--

LOCK TABLES `student_profiles` WRITE;
/*!40000 ALTER TABLE `student_profiles` DISABLE KEYS */;
INSERT INTO `student_profiles` VALUES (1,2,1,'Aravind Sharma','21CS042',3,5,'hosteller','9876543210','Senior CSE student decluttering engineering reference books and lab kits.','/images/avatars/user2.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(2,3,2,'Priya Nair','22EC018',2,3,'day_scholar','9876543211','ECE 2nd year. Looking for clean study guides and electronics components.','/images/avatars/user3.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(3,4,3,'Rohan Gupta','20ME077',4,7,'hosteller','9876543212','Mechanical final year student. Selling drafting kits and hostel appliances.','/images/avatars/user4.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(4,5,4,'Ananya Deshmukh','23CE015',1,1,'day_scholar','9876543213','First year Civil Engineering. Seeking mini drafter and basic workshop tools.','/images/avatars/user5.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(5,6,5,'Karthik Rajan','21EE033',3,6,'hosteller','9876543214','EEE 3rd year. Have scientific calculators, breadboards and textbooks available.','/images/avatars/user6.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(6,7,6,'Sneha Patel','22IT059',2,4,'day_scholar','9876543215','Information Technology sophomore. Selling operating systems and DBMS textbooks.','/images/avatars/user7.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(7,8,7,'Vikram Aditya','20CH021',4,8,'hosteller','9876543216','Graduating Chemical student. Liquidating hostel room furniture and lab supplies.','/images/avatars/user8.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(8,9,8,'Divya Menon','22BT009',2,3,'hosteller','9876543217','Biotechnology student. Selling lab coats, goggles and biochemistry books.','/images/avatars/user9.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(9,10,9,'Rahul Verma','21AR004',3,5,'day_scholar','9876543218','Architecture 3rd year. Have A2 drawing boards, T-squares and model supplies.','/images/avatars/user10.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(10,11,10,'Meera Joshi','23MB012',1,2,'day_scholar','9876543219','MBA student. Interested in business case books and economics manuals.','/images/avatars/user11.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(11,12,1,'Siddharth M','22CS088',2,4,'hosteller','9876543220','CSE 2nd year. Daily campus cyclist and sports enthusiast.','/images/avatars/user12.jpg','2026-11-19 18:54:22','2026-11-19 18:54:22'),(12,13,1,'Tejas Kumar','22REVA099',3,5,'hosteller','9845012345','3rd year CSE student interested in robotics and web tech.',NULL,'2026-11-19 22:10:27','2026-11-19 22:10:27'),(13,14,2,'Anita Rao','23ECE044',1,2,'day_scholar','9876501234','ECE freshman looking for calculators.',NULL,'2026-11-19 22:12:35','2026-11-19 22:12:35'),(14,15,1,'Navami C','R25EF159',2,3,'hosteller','7259469157',NULL,NULL,'2026-11-19 22:15:44','2026-11-19 22:15:44');
/*!40000 ALTER TABLE `student_profiles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `role_id` int NOT NULL,
  `email` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_verified` tinyint(1) NOT NULL DEFAULT '0',
  `verification_token` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `account_status` enum('pending_verification','active','suspended') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending_verification',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`),
  KEY `fk_users_role` (`role_id`),
  CONSTRAINT `fk_users_role` FOREIGN KEY (`role_id`) REFERENCES `roles` (`role_id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,1,'admin@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(2,2,'aravind.sharma@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(3,2,'priya.nair@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(4,2,'rohan.gupta@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(5,2,'ananya.deshmukh@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(6,2,'karthik.rajan@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(7,2,'sneha.patel@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(8,2,'vikram.aditya@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(9,2,'divya.menon@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(10,2,'rahul.verma@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(11,2,'meera.joshi@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(12,2,'siddharth.m@reva.edu.in','scrypt:32768:8:1$LILKUgDXXi8OiFpT$884dc877aad39d4548d6f7d10fd33c778e252bf2b7e1756dee88d2f6a103bb54a6268b8b54deae482ee7a52b4ee78f6e86338560333139b6d398ec9c43ef1ee1',1,NULL,'active','2026-11-19 18:54:22','2026-11-19 22:05:40'),(13,2,'tejas.kumar@reva.edu.in','scrypt:32768:8:1$16mHzYCqW6Wlszz9$10ab9824a34312268e769eb6a7aa3889977d0a5d26afd7f802921467d765d7dfa01264c818ed3d65cc9735976af45d631f6d8d290f2c182f49dcc4d6947b091d',1,NULL,'active','2026-11-19 22:10:27','2026-11-19 22:10:27'),(14,2,'anita.rao@reva.edu.in','scrypt:32768:8:1$1xjb5Xjk8KjFmJsa$ed620fc765278f6985b82a9155230e48fae735b2e238f2d7ff494f0b2c4d620463d9dc7259f2f4a4dd4df527f956f5495f8622ef356fa0d2c08274237be5df87',1,NULL,'active','2026-11-19 22:12:35','2026-11-19 22:12:45'),(15,2,'ugcet2502055@reva.edu.in','scrypt:32768:8:1$5qhtOtKu1Kgd3woU$20aa59a7c3cd0d90a52ee27f97fe61869ccb9f328d258fde7691dbd03af9b069c71377b3033ed4b875114382a021efed920b3bb80afdea47bb88ff442965bdbe',1,NULL,'active','2026-11-19 22:15:44','2026-11-19 22:16:10');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary view structure for view `view_active_product_catalog`
--

DROP TABLE IF EXISTS `view_active_product_catalog`;
/*!50001 DROP VIEW IF EXISTS `view_active_product_catalog`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_active_product_catalog` AS SELECT 
 1 AS `product_id`,
 1 AS `product_title`,
 1 AS `product_description`,
 1 AS `price`,
 1 AS `item_condition`,
 1 AS `product_status`,
 1 AS `listed_date`,
 1 AS `category_id`,
 1 AS `category_name`,
 1 AS `seller_name`,
 1 AS `seller_roll_number`,
 1 AS `seller_department`,
 1 AS `seller_year`,
 1 AS `primary_image_url`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `view_admin_metrics`
--

DROP TABLE IF EXISTS `view_admin_metrics`;
/*!50001 DROP VIEW IF EXISTS `view_admin_metrics`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_admin_metrics` AS SELECT 
 1 AS `total_students_registered`,
 1 AS `verified_students`,
 1 AS `total_products_listed`,
 1 AS `active_listings_count`,
 1 AS `products_sold_count`,
 1 AS `completed_orders_count`,
 1 AS `total_thrift_value_exchanged`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `view_conversation_summaries`
--

DROP TABLE IF EXISTS `view_conversation_summaries`;
/*!50001 DROP VIEW IF EXISTS `view_conversation_summaries`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_conversation_summaries` AS SELECT 
 1 AS `conversation_id`,
 1 AS `product_id`,
 1 AS `product_title`,
 1 AS `product_status`,
 1 AS `buyer_name`,
 1 AS `seller_name`,
 1 AS `total_messages_exchanged`,
 1 AS `last_message_time`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `view_order_details`
--

DROP TABLE IF EXISTS `view_order_details`;
/*!50001 DROP VIEW IF EXISTS `view_order_details`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_order_details` AS SELECT 
 1 AS `order_id`,
 1 AS `order_number`,
 1 AS `order_status`,
 1 AS `total_amount`,
 1 AS `order_date`,
 1 AS `buyer_name`,
 1 AS `buyer_roll_number`,
 1 AS `buyer_department`,
 1 AS `seller_name`,
 1 AS `seller_roll_number`,
 1 AS `seller_department`,
 1 AS `product_id`,
 1 AS `product_title`,
 1 AS `agreed_price`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `view_student_seller_ratings`
--

DROP TABLE IF EXISTS `view_student_seller_ratings`;
/*!50001 DROP VIEW IF EXISTS `view_student_seller_ratings`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_student_seller_ratings` AS SELECT 
 1 AS `user_id`,
 1 AS `full_name`,
 1 AS `roll_number`,
 1 AS `department_code`,
 1 AS `total_listings_posted`,
 1 AS `total_items_sold`,
 1 AS `total_reviews_received`,
 1 AS `average_rating`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `view_unread_notifications`
--

DROP TABLE IF EXISTS `view_unread_notifications`;
/*!50001 DROP VIEW IF EXISTS `view_unread_notifications`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `view_unread_notifications` AS SELECT 
 1 AS `notification_id`,
 1 AS `user_id`,
 1 AS `user_email`,
 1 AS `title`,
 1 AS `message`,
 1 AS `notification_type`,
 1 AS `reference_id`,
 1 AS `alert_time`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `wishlists`
--

DROP TABLE IF EXISTS `wishlists`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `wishlists` (
  `wishlist_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `product_id` int NOT NULL,
  `added_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`wishlist_id`),
  UNIQUE KEY `uq_wishlist_user_product` (`user_id`,`product_id`),
  KEY `fk_wishlist_product` (`product_id`),
  CONSTRAINT `fk_wishlist_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_wishlist_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `wishlists`
--

LOCK TABLES `wishlists` WRITE;
/*!40000 ALTER TABLE `wishlists` DISABLE KEYS */;
INSERT INTO `wishlists` VALUES (1,3,10,'2026-11-19 18:54:22'),(2,3,13,'2026-11-19 18:54:22'),(3,5,4,'2026-11-19 18:54:22'),(4,5,5,'2026-11-19 18:54:22'),(5,7,5,'2026-11-19 18:54:22'),(6,7,8,'2026-11-19 18:54:22'),(7,9,4,'2026-11-19 18:54:22'),(8,10,14,'2026-11-19 18:54:22'),(9,11,1,'2026-11-19 18:54:22'),(10,12,7,'2026-11-19 18:54:22');
/*!40000 ALTER TABLE `wishlists` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Current Database: `campus_thrift_db`
--

USE `campus_thrift_db`;

--
-- Final view structure for view `view_active_product_catalog`
--

/*!50001 DROP VIEW IF EXISTS `view_active_product_catalog`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_active_product_catalog` AS select `p`.`product_id` AS `product_id`,`p`.`title` AS `product_title`,`p`.`description` AS `product_description`,`p`.`price` AS `price`,`p`.`item_condition` AS `item_condition`,`p`.`status` AS `product_status`,`p`.`created_at` AS `listed_date`,`c`.`category_id` AS `category_id`,`c`.`category_name` AS `category_name`,`sp`.`full_name` AS `seller_name`,`sp`.`roll_number` AS `seller_roll_number`,`d`.`department_code` AS `seller_department`,`sp`.`academic_year` AS `seller_year`,`img`.`image_url` AS `primary_image_url` from ((((`products` `p` join `categories` `c` on((`p`.`category_id` = `c`.`category_id`))) join `student_profiles` `sp` on((`p`.`seller_id` = `sp`.`user_id`))) join `departments` `d` on((`sp`.`department_id` = `d`.`department_id`))) left join `product_images` `img` on(((`p`.`product_id` = `img`.`product_id`) and (`img`.`is_primary` = true)))) where (`p`.`status` = 'available') */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `view_admin_metrics`
--

/*!50001 DROP VIEW IF EXISTS `view_admin_metrics`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_admin_metrics` AS select (select count(0) from `users` where (`users`.`role_id` = (select `roles`.`role_id` from `roles` where (`roles`.`role_name` = 'student')))) AS `total_students_registered`,(select count(0) from `users` where ((`users`.`is_verified` = true) and (`users`.`role_id` = (select `roles`.`role_id` from `roles` where (`roles`.`role_name` = 'student'))))) AS `verified_students`,(select count(0) from `products`) AS `total_products_listed`,(select count(0) from `products` where (`products`.`status` = 'available')) AS `active_listings_count`,(select count(0) from `products` where (`products`.`status` = 'sold')) AS `products_sold_count`,(select count(0) from `orders` where (`orders`.`order_status` = 'completed')) AS `completed_orders_count`,(select coalesce(sum(`orders`.`total_amount`),0.00) from `orders` where (`orders`.`order_status` = 'completed')) AS `total_thrift_value_exchanged` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `view_conversation_summaries`
--

/*!50001 DROP VIEW IF EXISTS `view_conversation_summaries`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_conversation_summaries` AS select `c`.`conversation_id` AS `conversation_id`,`p`.`product_id` AS `product_id`,`p`.`title` AS `product_title`,`p`.`status` AS `product_status`,`bp`.`full_name` AS `buyer_name`,`sp`.`full_name` AS `seller_name`,count(`m`.`message_id`) AS `total_messages_exchanged`,max(`m`.`sent_at`) AS `last_message_time` from ((((`conversations` `c` join `products` `p` on((`c`.`product_id` = `p`.`product_id`))) join `student_profiles` `bp` on((`c`.`buyer_id` = `bp`.`user_id`))) join `student_profiles` `sp` on((`c`.`seller_id` = `sp`.`user_id`))) left join `messages` `m` on((`c`.`conversation_id` = `m`.`conversation_id`))) group by `c`.`conversation_id`,`p`.`product_id`,`p`.`title`,`p`.`status`,`bp`.`full_name`,`sp`.`full_name` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `view_order_details`
--

/*!50001 DROP VIEW IF EXISTS `view_order_details`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_order_details` AS select `o`.`order_id` AS `order_id`,`o`.`order_number` AS `order_number`,`o`.`order_status` AS `order_status`,`o`.`total_amount` AS `total_amount`,`o`.`created_at` AS `order_date`,`b_profile`.`full_name` AS `buyer_name`,`b_profile`.`roll_number` AS `buyer_roll_number`,`b_dept`.`department_code` AS `buyer_department`,`s_profile`.`full_name` AS `seller_name`,`s_profile`.`roll_number` AS `seller_roll_number`,`s_dept`.`department_code` AS `seller_department`,`p`.`product_id` AS `product_id`,`p`.`title` AS `product_title`,`oi`.`agreed_price` AS `agreed_price` from ((((((((`orders` `o` join `users` `b_user` on((`o`.`buyer_id` = `b_user`.`user_id`))) join `student_profiles` `b_profile` on((`b_user`.`user_id` = `b_profile`.`user_id`))) join `departments` `b_dept` on((`b_profile`.`department_id` = `b_dept`.`department_id`))) join `users` `s_user` on((`o`.`seller_id` = `s_user`.`user_id`))) join `student_profiles` `s_profile` on((`s_user`.`user_id` = `s_profile`.`user_id`))) join `departments` `s_dept` on((`s_profile`.`department_id` = `s_dept`.`department_id`))) join `order_items` `oi` on((`o`.`order_id` = `oi`.`order_id`))) join `products` `p` on((`oi`.`product_id` = `p`.`product_id`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `view_student_seller_ratings`
--

/*!50001 DROP VIEW IF EXISTS `view_student_seller_ratings`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_student_seller_ratings` AS select `sp`.`user_id` AS `user_id`,`sp`.`full_name` AS `full_name`,`sp`.`roll_number` AS `roll_number`,`d`.`department_code` AS `department_code`,count(distinct `p`.`product_id`) AS `total_listings_posted`,count(distinct (case when (`p`.`status` = 'sold') then `p`.`product_id` end)) AS `total_items_sold`,count(`r`.`review_id`) AS `total_reviews_received`,coalesce(round(avg(`r`.`rating`),2),0.00) AS `average_rating` from (((`student_profiles` `sp` join `departments` `d` on((`sp`.`department_id` = `d`.`department_id`))) left join `products` `p` on((`sp`.`user_id` = `p`.`seller_id`))) left join `reviews` `r` on((`sp`.`user_id` = `r`.`reviewee_id`))) group by `sp`.`user_id`,`sp`.`full_name`,`sp`.`roll_number`,`d`.`department_code` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `view_unread_notifications`
--

/*!50001 DROP VIEW IF EXISTS `view_unread_notifications`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `view_unread_notifications` AS select `n`.`notification_id` AS `notification_id`,`n`.`user_id` AS `user_id`,`u`.`email` AS `user_email`,`n`.`title` AS `title`,`n`.`message` AS `message`,`n`.`notification_type` AS `notification_type`,`n`.`reference_id` AS `reference_id`,`n`.`created_at` AS `alert_time` from (`notifications` `n` join `users` `u` on((`n`.`user_id` = `u`.`user_id`))) where (`n`.`is_read` = false) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-21 21:19:43
