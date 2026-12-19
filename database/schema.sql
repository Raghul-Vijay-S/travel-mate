-- TravelMate AI - MySQL Database Schema
-- Matches the 5 core tables defined in the project specification.

CREATE DATABASE IF NOT EXISTS travelmate_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE travelmate_ai;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(191) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS preferences (
    preference_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    travel_interests TEXT,
    accommodation_preference VARCHAR(80) DEFAULT 'Budget Hotel',
    transportation_preference VARCHAR(80) DEFAULT 'Bus/Train',
    food_preference VARCHAR(80) DEFAULT 'No preference',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS trips (
    trip_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    starting_location VARCHAR(120) DEFAULT 'Chennai',
    destination VARCHAR(120) NOT NULL,
    travel_budget DECIMAL(12, 2) NOT NULL DEFAULT 15000.00,
    number_of_travellers INT NOT NULL DEFAULT 2,
    duration INT NOT NULL DEFAULT 3,
    travel_date VARCHAR(40) DEFAULT '',
    title VARCHAR(180) DEFAULT '',
    summary_json LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS itineraries (
    itinerary_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id INT NOT NULL,
    day_number INT NOT NULL,
    activities LONGTEXT NOT NULL,
    estimated_expense DECIMAL(12, 2) DEFAULT 0.00,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS chat_history (
    chat_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    trip_id INT NULL,
    session_id VARCHAR(120) DEFAULT 'default',
    user_message TEXT NOT NULL,
    ai_response LONGTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE SET NULL
);

CREATE INDEX idx_trips_user ON trips(user_id);
CREATE INDEX idx_itineraries_trip ON itineraries(trip_id);
CREATE INDEX idx_chat_session ON chat_history(session_id);
