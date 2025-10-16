-- PostgreSQL Version
CREATE TABLE IF NOT EXISTS traffic_stops_log (
    id SERIAL PRIMARY KEY,
    stop_date DATE NOT NULL,
    stop_time TIME NOT NULL,
    country_name VARCHAR(100),
    driver_gender VARCHAR(10),
    driver_age_raw INTEGER,
    driver_age INTEGER,
    driver_race VARCHAR(50),
    violation_raw TEXT,
    violation VARCHAR(100),
    search_conducted BOOLEAN DEFAULT FALSE,
    search_type VARCHAR(100),
    stop_outcome VARCHAR(50),
    is_arrested BOOLEAN DEFAULT FALSE,
    stop_duration VARCHAR(50),
    drugs_related_stop BOOLEAN DEFAULT FALSE,
    officer_id VARCHAR(50),
    check_post_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_stop_date ON traffic_stops_log(stop_date);
CREATE INDEX idx_violation ON traffic_stops_log(violation);
CREATE INDEX idx_driver_age ON traffic_stops_log(driver_age);
CREATE INDEX idx_country_name ON traffic_stops_log(country_name);
CREATE INDEX idx_is_arrested ON traffic_stops_log(is_arrested);
CREATE INDEX idx_drugs_related ON traffic_stops_log(drugs_related_stop);

-- Optional: Users table for authentication
CREATE TABLE IF NOT EXISTS system_users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    user_role VARCHAR(20) DEFAULT 'officer',
    full_name VARCHAR(100),
    check_post_id VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);