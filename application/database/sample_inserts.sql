-- Sample SQL INSERT Statements (Reference Seed Script)
-- Organization: Apex Commercial Properties Pvt. Ltd. (Simulated Case Study)
-- Note: For full 1,250-record synthetic seeding + CSV export, run: python application/database/seed_database.py

PRAGMA foreign_keys = ON;

INSERT INTO Buildings (building_id, building_name, location_zone, total_floors, is_active) VALUES
('BLD-01', 'Apex Tower A', 'North Block', 10, 1),
('BLD-02', 'Apex Tower B', 'North Block', 10, 1),
('BLD-03', 'Horizon Corporate Plaza', 'Central Plaza', 7, 1),
('BLD-04', 'Crest Innovation Hub', 'East Wing', 6, 1);

INSERT INTO IssueCategories (category_id, category_name, description, is_active) VALUES
('CAT-01', 'Elevators and Lifts', 'Lift cabin faults, leveling issues, door sensors, emergency intercoms', 1),
('CAT-02', 'HVAC and Air Conditioning', 'Chillers, AHUs, thermostats, ductwork, ventilation airflow', 1),
('CAT-03', 'Electrical Systems', 'Circuit breakers, UPS, power sockets, distribution panels', 1),
('CAT-04', 'Plumbing and Water Leakage', 'Pipelines, restrooms, drainage blockages, ceiling seepage', 1),
('CAT-05', 'Lighting', 'Corridor fixtures, LED panels, emergency exit signage', 1),
('CAT-06', 'Access Control', 'RFID card readers, turnstiles, magnetic locks, visitor gates', 1),
('CAT-07', 'General Building Maintenance', 'Doors, hinges, ceiling tiles, flooring, workstation fixtures', 1);

INSERT INTO SLARules (priority, assignment_sla_hours, resolution_sla_hours, description, updated_at) VALUES
('Critical', 1, 4, 'Immediate life-safety, trapped elevator, major power/water outage', '2025-12-01 00:00:00'),
('High', 2, 12, 'Floor-level HVAC outage, active pipe leak, localized power trip', '2025-12-01 00:00:00'),
('Medium', 4, 24, 'Single-room cooling issue, zone lights, faulty internal badge reader', '2025-12-01 00:00:00'),
('Low', 8, 72, 'Minor fixture repair, single bulb replacement, cosmetic touch-up', '2025-12-01 00:00:00');
