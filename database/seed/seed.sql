INSERT INTO airports
(airport_code, airport_name, city, state, country)
VALUES
('DEL', 'Indira Gandhi International Airport', 'Delhi', 'Delhi', 'India'),
('BOM', 'Chhatrapati Shivaji Maharaj International Airport', 'Mumbai', 'Maharashtra', 'India'),
('BLR', 'Kempegowda International Airport', 'Bengaluru', 'Karnataka', 'India'),
('MAA', 'Chennai International Airport', 'Chennai', 'Tamil Nadu', 'India'),
('CCU', 'Netaji Subhas Chandra Bose International Airport', 'Kolkata', 'West Bengal', 'India'),
('BBI', 'Biju Patnaik International Airport', 'Bhubaneswar', 'Odisha', 'India');

INSERT INTO airlines
(airline_code, airline_name)
VALUES
('6E', 'IndiGo'),
('AI', 'Air India'),
('IX', 'Air India Express'),
('UK', 'Vistara'),
('SG', 'SpiceJet'),
('QP', 'Akasa Air');

INSERT INTO routes
(airline_id, source_airport_id, destination_airport_id)
VALUES
(
    (SELECT airline_id FROM airlines WHERE airline_code = '6E'),
    (SELECT airport_id FROM airports WHERE airport_code = 'DEL'),
    (SELECT airport_id FROM airports WHERE airport_code = 'BBI')
),
(
    (SELECT airline_id FROM airlines WHERE airline_code = 'AI'),
    (SELECT airport_id FROM airports WHERE airport_code = 'DEL'),
    (SELECT airport_id FROM airports WHERE airport_code = 'BOM')
),
(
    (SELECT airline_id FROM airlines WHERE airline_code = '6E'),
    (SELECT airport_id FROM airports WHERE airport_code = 'BOM'),
    (SELECT airport_id FROM airports WHERE airport_code = 'BLR')
),
(
    (SELECT airline_id FROM airlines WHERE airline_code = '6E'),
    (SELECT airport_id FROM airports WHERE airport_code = 'CCU'),
    (SELECT airport_id FROM airports WHERE airport_code = 'BBI')
);

INSERT INTO flights
(route_id, flight_number, departure_time, arrival_time)
VALUES
(
    (SELECT route_id
     FROM routes
     WHERE airline_id = (SELECT airline_id FROM airlines WHERE airline_code = '6E')
       AND source_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'DEL')
       AND destination_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'BBI')),
    '6E-123',
    '08:30',
    '10:45'
),
(
    (SELECT route_id
     FROM routes
     WHERE airline_id = (SELECT airline_id FROM airlines WHERE airline_code = 'AI')
       AND source_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'DEL')
       AND destination_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'BOM')),
    'AI-456',
    '11:00',
    '13:15'
),
(
    (SELECT route_id
     FROM routes
     WHERE airline_id = (SELECT airline_id FROM airlines WHERE airline_code = '6E')
       AND source_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'BOM')
       AND destination_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'BLR')),
    '6E-789',
    '14:30',
    '16:15'
),
(
    (SELECT route_id
     FROM routes
     WHERE airline_id = (SELECT airline_id FROM airlines WHERE airline_code = '6E')
       AND source_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'CCU')
       AND destination_airport_id = (SELECT airport_id FROM airports WHERE airport_code = 'BBI')),
    '6E-321',
    '17:00',
    '18:15'
);

INSERT INTO fares
(flight_id, travel_date, fare, currency)
VALUES
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-123'),
    '2026-09-15',
    4500.00,
    'INR'
),
(
    (SELECT flight_id FROM flights WHERE flight_number = 'AI-456'),
    '2026-09-15',
    5200.00,
    'INR'
),
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-789'),
    '2026-09-15',
    3800.00,
    'INR'
),
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-321'),
    '2026-09-15',
    3200.00,
    'INR'
);

INSERT INTO fare_history
(flight_id, recorded_date, fare)
VALUES
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-123'),
    '2026-09-01',
    4200.00
),
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-123'),
    '2026-09-05',
    4400.00
),
(
    (SELECT flight_id FROM flights WHERE flight_number = '6E-123'),
    '2026-09-10',
    4500.00
),
(
    (SELECT flight_id FROM flights WHERE flight_number = 'AI-456'),
    '2026-09-01',
    5000.00
),
(
    (SELECT flight_id FROM flights WHERE flight_number = 'AI-456'),
    '2026-09-05',
    5100.00
),
(
    (SELECT flight_id FROM flights WHERE flight_number = 'AI-456'),
    '2026-09-10',
    5200.00
);

INSERT INTO data_sources
(source_name, source_type, source_url)
VALUES
('Airline Website', 'Official Website', 'https://www.airindia.com'),
('Airline Website', 'Official Website', 'https://www.goindigo.in'),
('Airline Website', 'Official Website', 'https://www.spicejet.com');