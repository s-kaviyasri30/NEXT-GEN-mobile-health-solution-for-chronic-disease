-- Create the database
CREATE DATABASE IF NOT EXISTS kidney;
USE kidney;

-- Users Table (Updated)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    uname VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    age INT NOT NULL,
    password VARCHAR(255) NOT NULL,  -- Store hashed passwords
    gender ENUM('male', 'female', 'other') NOT NULL,
    role ENUM('admin', 'user') DEFAULT 'user',  -- Role-based access
    status VARCHAR(50) DEFAULT 'Normal'
);

-- Medicines Table
CREATE TABLE medicines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    expiry DATE NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    manufacturer VARCHAR(100) NOT NULL,
    stock INT NOT NULL DEFAULT 0  -- Track available stock
);

-- Orders Table (Updated)
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    medicine_id INT,
    quantity INT,
    total_price DECIMAL(10,2),
    status ENUM('Pending', 'Completed', 'Cancelled') DEFAULT 'Pending',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE
);

-- Sample Data for Users
INSERT INTO users (name, uname, email, phone, age, password, gender, role, status) VALUES
('Admin', 'admin', 'admin@gmail.com', '1234567890', 35, '$2b$12$hashedAdminPass', 'male', 'admin', 'Normal'),
('John Doe', 'johndoe', 'john.doe@gmail.com', '9876543210', 28, '$2b$12$hashedUserPass', 'male', 'user', 'Normal');

-- Sample Data for Medicines
INSERT INTO medicines (name, expiry, price, manufacturer, stock) VALUES
('Paracetamol', '2025-12-31', 10.99, 'ABC Pharma', 100),
('Amoxicillin', '2026-06-30', 25.50, 'XYZ Pharma', 50);

-- Sample Data for Orders
INSERT INTO orders (user_id, medicine_id, quantity, total_price, status) VALUES
(2, 1, 2, 21.98, 'Completed');
