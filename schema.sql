CREATE DATABASE IF NOT EXISTS civiccare;
USE civiccare;

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('citizen','admin','fieldworker') NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS complaints (
    id VARCHAR(10) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    department ENUM('Sanitation','Electricity','Water Supply','Roads','Public Safety') NOT NULL,
    status ENUM('submitted','viewed','in-progress','resolved') DEFAULT 'submitted',
    priority ENUM('low','medium','high','critical') DEFAULT 'medium',
    citizen_id VARCHAR(10),
    citizen_name VARCHAR(100),
    citizen_email VARCHAR(100),
    citizen_phone VARCHAR(20),
    image_url VARCHAR(500),
    resolution_image_url VARCHAR(500),
    resolution_notes TEXT,
    lat DECIMAL(10,6),
    lng DECIMAL(10,6),
    address VARCHAR(300),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    estimated_resolution DATE,
    assigned_to VARCHAR(10),
    feedback_rating INT,
    feedback_comment TEXT,
    FOREIGN KEY (citizen_id) REFERENCES users(id),
    FOREIGN KEY (assigned_to) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(10),
    title VARCHAR(200),
    description TEXT,
    is_read BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS department_stats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department VARCHAR(50),
    total INT DEFAULT 0,
    resolved INT DEFAULT 0,
    pending INT DEFAULT 0,
    avg_days DECIMAL(4,1) DEFAULT 0
);

-- Seed department stats
INSERT INTO department_stats (department, total, resolved, pending, avg_days) VALUES
('Sanitation', 145, 98, 32, 3.2),
('Electricity', 89, 67, 15, 2.8),
('Water Supply', 112, 85, 18, 2.1),
('Roads', 76, 45, 22, 5.6),
('Public Safety', 53, 40, 8, 1.4);
