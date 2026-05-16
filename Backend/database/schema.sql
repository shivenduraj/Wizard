-- ============================================================
-- WIZARD E-COMMERCE DATABASE SCHEMA
-- Project: Wizard - AI Powered E-Commerce Platform
-- Group: Aarohan | Team: Shivendu Raj, Vishesh Singh
-- ============================================================
CREATE DATABASE IF NOT EXISTS wizard_ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE wizard_ecommerce;
-- ========================
-- TABLE: users
-- ========================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15),
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    profile_pic VARCHAR(255) DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
-- ========================
-- TABLE: products
-- ========================
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2),
    category ENUM('men', 'women', 'electronics', 'shoes', 'accessories') NOT NULL,
    subcategory VARCHAR(100),
    image_url VARCHAR(500),
    badge VARCHAR(50),
    rating DECIMAL(2,1) DEFAULT 4.0,
    reviews_count INT DEFAULT 0,
    stock INT DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- ========================
-- TABLE: cart
-- ========================
CREATE TABLE IF NOT EXISTS cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_cart_item (user_id, product_id)
);
-- ========================
-- TABLE: addresses
-- ========================
CREATE TABLE IF NOT EXISTS addresses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    street VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
-- ========================
-- TABLE: orders
-- ========================
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    address_id INT,
    total_amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM('cod', 'upi', 'card') DEFAULT 'cod',
    payment_status ENUM('pending', 'paid', 'failed') DEFAULT 'pending',
    order_status ENUM('ordered', 'packed', 'shipped', 'out_for_delivery', 'delivered', 'cancelled') DEFAULT 'ordered',
    dispatch_hub VARCHAR(200),
    current_hub VARCHAR(200),
    destination_hub VARCHAR(200),
    seller_location VARCHAR(200) DEFAULT 'Gorakhpur, UP',
    estimated_delivery DATETIME,
    shipped_at DATETIME,
    delivered_at DATETIME,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (address_id) REFERENCES addresses(id)
);
-- ========================
-- TABLE: order_items
-- ========================
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
-- ========================
-- TABLE: chatbot_logs
-- ========================
CREATE TABLE IF NOT EXISTS chatbot_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    session_id VARCHAR(100),
    user_message TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
-- ========================
-- TABLE: support_tickets
-- ========================
CREATE TABLE IF NOT EXISTS support_tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_id VARCHAR(20) NOT NULL UNIQUE,
    user_id INT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    phone VARCHAR(15),
    subject VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('open', 'in_progress', 'resolved', 'closed') DEFAULT 'open',
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
-- ========================
-- TABLE: wishlists
-- ========================
CREATE TABLE IF NOT EXISTS wishlists (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_wishlist (user_id, product_id)
);
-- ========================
-- SAMPLE DATA: Products
-- ========================
INSERT INTO products (name, description, price, original_price, category, subcategory, image_url, badge, rating, reviews_count, stock) VALUES
-- Men Products
('Casual T-Shirt', 'Comfortable everyday cotton t-shirt for men', 799.00, 999.00, 'men', 'T-Shirts', '../Frontend/mens/Tshirtsmen/1c0572eac7bfe5f6bdde5401f05d1719.jpg', '20% OFF', 4.2, 128, 50),
('Rosewood Pattern T-Shirt', 'Stylish rosewood patterned t-shirt', 2499.00, 2999.00, 'men', 'T-Shirts', '../Frontend/mens/Tshirtsmen/4e899d9c8a0e43658af2ff8af4077284.jpg', 'HOT', 4.5, 89, 30),
('Quartz Golden Watch', 'Premium quartz golden analog watch', 11999.00, 14999.00, 'men', 'Watches', '../Frontend/mens/Watchesmen/Watch1.jpg', 'NEW', 4.8, 56, 15),
('Classic Leather Wallet', 'Genuine leather bi-fold wallet', 1499.00, 1999.00, 'men', 'Wallets', '../Frontend/mens/Walletsmen/Wallet1.jpg', NULL, 4.3, 203, 80),
('Leather Brown Boots', 'Premium leather brown boots for men', 2999.00, 3999.00, 'men', 'Shoes', '../Frontend/mens/Shoesmen/c35dd4950ceebf6c1fb13682528b3b81.jpg', 'FESTIVE SALE', 4.6, 74, 25),
-- Women Products
('Floral Saree', 'Beautiful floral print silk saree', 1499.00, 1999.00, 'women', 'Sarees', '../Frontend/shop images/ssaree.jpeg', 'NEW', 4.7, 112, 40),
('Designer Handbag', 'Stylish designer leather handbag', 2299.00, 2999.00, 'women', 'Bags', '../Frontend/images/handbag.jpeg', 'HOT', 4.5, 98, 35),
('Gold Earrings', 'Elegant gold plated earrings', 899.00, 1299.00, 'women', 'Jewellery', '../Frontend/images/earings.jpeg', '30% OFF', 4.4, 167, 60),
-- Electronics
('Smart Watch Pro', 'Advanced smart watch with health tracking', 2499.00, 3499.00, 'electronics', 'Wearables', '../Frontend/images/smart watch.jpeg', 'BESTSELLER', 4.6, 245, 50),
('Wireless Headphones', 'Premium noise cancelling headphones', 1799.00, 2499.00, 'electronics', 'Audio', '../Frontend/shop images/sheadphone.jpeg', NULL, 4.4, 189, 45),
('Smartphone 5G', 'Latest 5G smartphone with AI camera', 11299.00, 14999.00, 'electronics', 'Mobiles', '../Frontend/images/mobile.jpeg', 'NEW ARRIVAL', 4.7, 312, 20),
('Smart TV 43"', '4K UHD Smart TV with AI upscaling', 14999.00, 19999.00, 'electronics', 'TV', '../Frontend/shop images/stv.jpeg', 'FLAT 25% OFF', 4.5, 88, 15),
-- Shoes
('Running Sports Shoes', 'Lightweight running shoes for athletes', 1999.00, 2999.00, 'shoes', 'Sports', '../Frontend/images/running shoes.jpeg', '40% OFF', 4.6, 156, 40),
('Casual Sneakers', 'Trendy white casual sneakers', 1799.00, 2299.00, 'shoes', 'Casual', '../Frontend/shop images/ssneakers.jpeg', 'NEW ARRIVAL', 4.3, 134, 55);
-- ========================
-- SAMPLE: Admin User
-- ========================
-- Password: admin123 (hashed with werkzeug)
INSERT INTO users (name, email, phone, password_hash, is_admin) VALUES
('Admin Wizard', 'admin@wizard.com', '9999999999', 'pbkdf2:sha256:600000$wizard$8f4e2c1b3a5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f', TRUE);
COMMIT;