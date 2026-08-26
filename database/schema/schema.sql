DROP TABLE IF EXISTS fare_history CASCADE;
DROP TABLE IF EXISTS fares CASCADE;
DROP TABLE IF EXISTS flights CASCADE;
DROP TABLE IF EXISTS routes CASCADE;
DROP TABLE IF EXISTS airlines CASCADE;
DROP TABLE IF EXISTS airports CASCADE;
DROP TABLE IF EXISTS data_sources CASCADE;

CREATE TABLE airports (
    airport_id SERIAL PRIMARY KEY,
    airport_code VARCHAR(10) UNIQUE NOT NULL,
    airport_name VARCHAR(150) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India'
);

CREATE TABLE airlines (
    airline_id SERIAL PRIMARY KEY,
    airline_code VARCHAR(10) UNIQUE NOT NULL,
    airline_name VARCHAR(100) NOT NULL
);

CREATE TABLE routes (
    route_id SERIAL PRIMARY KEY,
    airline_id INT NOT NULL,
    source_airport_id INT NOT NULL,
    destination_airport_id INT NOT NULL,

    FOREIGN KEY (airline_id)
        REFERENCES airlines(airline_id),

    FOREIGN KEY (source_airport_id)
        REFERENCES airports(airport_id),

    FOREIGN KEY (destination_airport_id)
        REFERENCES airports(airport_id)
);

CREATE TABLE flights (
    flight_id SERIAL PRIMARY KEY,
    route_id INT NOT NULL,
    flight_number VARCHAR(20) NOT NULL,
    departure_time TIME,
    arrival_time TIME,

    FOREIGN KEY (route_id)
        REFERENCES routes(route_id)
);

CREATE TABLE fares (
    fare_id SERIAL PRIMARY KEY,
    flight_id INT NOT NULL,
    travel_date DATE NOT NULL,
    fare DECIMAL(10,2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'INR',

    FOREIGN KEY (flight_id)
        REFERENCES flights(flight_id)
);

CREATE TABLE fare_history (
    history_id SERIAL PRIMARY KEY,
    flight_id INT NOT NULL,
    recorded_date DATE NOT NULL,
    fare DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (flight_id)
        REFERENCES flights(flight_id)
);

CREATE TABLE data_sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL,
    source_type VARCHAR(50),
    source_url TEXT,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);