
CREATE DATABASE IF NOT EXISTS chicago_crashes;

USE chicago_crashes;

-- ==========================================
-- 1. CRASH FACTS
-- ==========================================

CREATE TABLE IF NOT EXISTS Crash_Facts (
    crash_record_id VARCHAR(128) PRIMARY KEY,
    crash_date DATETIME,
    date_police_notified DATETIME,
    idot_control_no VARCHAR(100),
    crash_info_id VARCHAR(100),
    crash_time_id VARCHAR(100),
    report_info_id VARCHAR(100),
    first_crash_type VARCHAR(255),
    crash_type VARCHAR(255),
    damage VARCHAR(100),
    num_units INT,
    crash_month SMALLINT,
    crash_hour SMALLINT,
    crash_day_of_week SMALLINT,
    crash_date_est_i VARCHAR(10),
    report_type VARCHAR(100),
    photos_taken_i VARCHAR(10),
    statements_taken_i VARCHAR(10),
    hit_and_run_i VARCHAR(10)
);

-- ==========================================
-- 2. CRASH CONDITIONS
-- ==========================================

CREATE TABLE IF NOT EXISTS Crash_Conditions (
    crash_record_id VARCHAR(128) PRIMARY KEY,
    traffic_control_info_id VARCHAR(100),
    weather_info_id VARCHAR(100),
    roadway_info_id VARCHAR(100),
    work_zone_info_id VARCHAR(100),
    trafficway_type VARCHAR(255),
    lane_cnt DECIMAL(8,2),
    alignment VARCHAR(255),
    roadway_surface_cond VARCHAR(255),
    road_defect VARCHAR(255),
    posted_speed_limit INT,
    traffic_control_device VARCHAR(255),
    device_condition VARCHAR(255),
    weather_condition VARCHAR(255),
    lighting_condition VARCHAR(255),
    work_zone_i VARCHAR(10),
    work_zone_type VARCHAR(255),
    workers_present_i VARCHAR(10),

    CONSTRAINT fk_conditions_crash
        FOREIGN KEY (crash_record_id)
        REFERENCES Crash_Facts(crash_record_id)
        ON DELETE CASCADE
);

-- ==========================================
-- 3. CRASH LOCATIONS
-- ==========================================

CREATE TABLE IF NOT EXISTS Crash_Locations (
    crash_record_id VARCHAR(128) PRIMARY KEY,
    location_info_id VARCHAR(100),
    street_info_id VARCHAR(100),
    latitude DOUBLE,
    longitude DOUBLE,
    location TEXT,
    intersection_related_i VARCHAR(10),
    not_right_of_way_i VARCHAR(10),
    street_no VARCHAR(50),
    street_direction VARCHAR(10),
    street_name VARCHAR(255),
    beat_of_occurrence INT,

    CONSTRAINT fk_locations_crash
        FOREIGN KEY (crash_record_id)
        REFERENCES Crash_Facts(crash_record_id)
        ON DELETE CASCADE
);

-- ==========================================
-- 4. CRASH INJURIES
-- ==========================================

CREATE TABLE IF NOT EXISTS Crash_Injuries (
    crash_record_id VARCHAR(128) PRIMARY KEY,
    injury_info_id VARCHAR(100),
    most_severe_injury VARCHAR(255),
    injuries_total DECIMAL(10,2),
    injuries_fatal DECIMAL(10,2),
    injuries_incapacitating DECIMAL(10,2),
    injuries_non_incapacitating DECIMAL(10,2),
    injuries_reported_not_evident DECIMAL(10,2),
    injuries_no_indication DECIMAL(10,2),
    injuries_unknown DECIMAL(10,2),

    CONSTRAINT fk_injuries_crash
        FOREIGN KEY (crash_record_id)
        REFERENCES Crash_Facts(crash_record_id)
        ON DELETE CASCADE
);

-- ==========================================
-- 5. CRASH CAUSES
-- ==========================================

CREATE TABLE IF NOT EXISTS Crash_Causes (
    crash_record_id VARCHAR(128) PRIMARY KEY,
    possible_cause_id VARCHAR(100),
    prim_contributory_cause VARCHAR(255),
    sec_contributory_cause VARCHAR(255),
    dooring_i VARCHAR(10),

    CONSTRAINT fk_causes_crash
        FOREIGN KEY (crash_record_id)
        REFERENCES Crash_Facts(crash_record_id)
        ON DELETE CASCADE
);

-- ==========================================
-- INDEXES FOR COMMON QUERIES
-- ==========================================

CREATE INDEX idx_crash_date
    ON Crash_Facts(crash_date);

CREATE INDEX idx_crash_type
    ON Crash_Facts(first_crash_type);

CREATE INDEX idx_weather
    ON Crash_Conditions(weather_condition);

CREATE INDEX idx_location_coordinates
    ON Crash_Locations(latitude, longitude);

CREATE INDEX idx_primary_cause
    ON Crash_Causes(prim_contributory_cause);
