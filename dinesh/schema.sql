CREATE DATABASE IF NOT EXISTS sports_hub_db;
USE sports_hub_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    role ENUM('member', 'admin') DEFAULT 'member',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS facilities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    description TEXT,
    hourly_rate DECIMAL(10, 2) NOT NULL,
    image_url VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    facility_id INT,
    booking_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    status ENUM('pending', 'confirmed', 'cancelled') DEFAULT 'pending',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (facility_id) REFERENCES facilities(id)
);

CREATE TABLE IF NOT EXISTS equipment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    total_quantity INT NOT NULL,
    available_quantity INT NOT NULL,
    rental_price DECIMAL(10, 2) NOT NULL
);

-- Insert some initial data
INSERT INTO facilities (name, type, description, hourly_rate) VALUES
('Olympic Pool', 'Swimming', 'Temperature controlled indoor pool', 15.00),
('Grand Slam Court', 'Tennis', 'Professional grass court', 25.00),
('Dunk Zone', 'Basketball', 'Indoor court with high-grip flooring', 20.00),
('Iron Paradise', 'Gym', 'Fully equipped modern fitness center', 10.00);

INSERT INTO equipment (name, category, total_quantity, available_quantity, rental_price) VALUES
('Tennis Racket', 'Tennis', 20, 18, 5.00),
('Basketball', 'Basketball', 15, 12, 3.00),
('Yoga Mat', 'Fitness', 30, 25, 2.00);
