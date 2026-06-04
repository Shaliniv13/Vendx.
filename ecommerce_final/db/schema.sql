-- =============================================
-- ShopConnect Database Schema
-- Final Year Project 2024
-- =============================================

CREATE DATABASE IF NOT EXISTS ecom_python CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecom_python;

-- ─── USERS TABLE ───────────────────────────────
CREATE TABLE IF NOT EXISTS `usertbl` (
  `id`        INT(11) NOT NULL AUTO_INCREMENT,
  `Name`      VARCHAR(100) NOT NULL,
  `contactno` VARCHAR(20) NOT NULL,
  `Emailid`   VARCHAR(100) NOT NULL,
  `username`  VARCHAR(50) NOT NULL UNIQUE,
  `password`  VARCHAR(255) NOT NULL,  -- stores werkzeug hashed password
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─── SHOP OWNERS TABLE ─────────────────────────
CREATE TABLE IF NOT EXISTS `customer_tbl` (
  `id`           INT(11) NOT NULL AUTO_INCREMENT,
  `Name`         VARCHAR(100) NOT NULL,
  `Shopname`     VARCHAR(100) NOT NULL,
  `shop_image`   VARCHAR(255) NOT NULL,
  `contactno`    VARCHAR(20) NOT NULL,
  `username`     VARCHAR(50) NOT NULL UNIQUE,
  `password`     VARCHAR(255) NOT NULL,  -- stores werkzeug hashed password
  `products`     VARCHAR(500) NOT NULL,
  `city`         VARCHAR(100) NOT NULL,
  `product_desc` TEXT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─── MESSAGES TABLE ────────────────────────────
CREATE TABLE IF NOT EXISTS `messages` (
  `id`              INT(11) NOT NULL AUTO_INCREMENT,
  `sender_id`       VARCHAR(50) DEFAULT NULL,
  `receiver_id`     INT(11) DEFAULT NULL,
  `message_content` TEXT DEFAULT NULL,
  `timestamp`       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `is_read`         VARCHAR(10) NOT NULL DEFAULT 'False',
  PRIMARY KEY (`id`),
  INDEX `idx_receiver` (`receiver_id`),
  INDEX `idx_sender` (`sender_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─── SAMPLE DATA (FOR TESTING) ─────────────────
-- NOTE: Passwords below are raw for demo only.
-- In the running app, all passwords are hashed via werkzeug.security.
-- To insert real test data, register via the web UI, or hash passwords
-- using: python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('yourpassword'))"

-- Sample shop owner (replace password with hashed version before use):
-- INSERT INTO customer_tbl (Name,Shopname,shop_image,contactno,username,password,products,city,product_desc)
-- VALUES ('Mani','Best Textiles','3.jpg','+917871361947','mani_shop',
--   '<hashed_password>','Textiles','Trichy','Finest quality textiles and fabrics');
