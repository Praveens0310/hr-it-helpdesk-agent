-- PostgreSQL schema and seed data for HR/IT Helpdesk
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    pto_remaining DECIMAL(4,1) NOT NULL,
    sick_leave_remaining INT NOT NULL,
    equipment_assigned VARCHAR(255)
);

INSERT INTO employees (employee_id, name, department, email, pto_remaining, sick_leave_remaining, equipment_assigned)
VALUES 
('E101', 'Alice Smith', 'Engineering', 'alice.smith@company.com', 14.5, 8, 'MacBook Pro 16" (M3 Max), YubiKey'),
('E102', 'Bob Jones', 'Human Resources', 'bob.jones@company.com', 18.0, 10, 'Dell Latitude 5540'),
('E103', 'Charlie Brown', 'Finance', 'charlie.brown@company.com', 5.5, 3, 'MacBook Pro 14"');

CREATE TABLE IF NOT EXISTS helpdesk_tickets (
    ticket_id SERIAL PRIMARY KEY,
    employee_id VARCHAR(10) REFERENCES employees(employee_id),
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
