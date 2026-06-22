CREATE DATABASE IF NOT EXISTS nexus_ems;
USE nexus_ems;

CREATE TABLE roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE authorized_ids (
    id INT AUTO_INCREMENT PRIMARY KEY,
    auth_code VARCHAR(50) UNIQUE NOT NULL,
    role_id INT NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

-- Insert Default Roles
INSERT INTO roles (name) VALUES ('Admin'), ('HR'), ('Employee');

-- Insert Sample Authorized IDs for Registration
INSERT INTO authorized_ids (auth_code, role_id) VALUES 
('ADM001', 1), ('ADM002', 1),
('HR001', 2), ('HR002', 2),
('EMP001', 3), ('EMP002', 3), ('EMP003', 3);