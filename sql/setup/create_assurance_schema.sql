-- Create grc_assurance schema
CREATE SCHEMA IF NOT EXISTS grc_assurance;

-- Control catalog table
CREATE TABLE IF NOT EXISTS grc_assurance.control_catalog (
    control_id VARCHAR(50) PRIMARY KEY,
    control_name VARCHAR(255) NOT NULL,
    control_objective TEXT NOT NULL,
    risk_addressed TEXT,
    control_description TEXT,
    control_owner VARCHAR(100),
    control_frequency VARCHAR(50),
    test_procedure TEXT,
    expected_result TEXT,
    exception_criteria TEXT,
    evidence_source VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Assurance execution table
CREATE TABLE IF NOT EXISTS grc_assurance.assurance_execution (
    execution_id INT AUTO_INCREMENT PRIMARY KEY,
    control_id VARCHAR(50) NOT NULL,
    execution_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    records_tested INT,
    exceptions_found INT DEFAULT 0,
    test_status ENUM('PASS', 'FAIL', 'ERROR', 'NOT_TESTED') DEFAULT 'NOT_TESTED',
    execution_duration_seconds DECIMAL(10, 2),
    evidence_reference VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (control_id) REFERENCES control_catalog(control_id),
    INDEX idx_control_id (control_id),
    INDEX idx_execution_timestamp (execution_timestamp)
);

-- Exception table
CREATE TABLE IF NOT EXISTS grc_assurance.exception (
    exception_id INT AUTO_INCREMENT PRIMARY KEY,
    control_id VARCHAR(50) NOT NULL,
    execution_id INT NOT NULL,
    record_identifier VARCHAR(500),
    exception_description TEXT NOT NULL,
    severity ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') DEFAULT 'MEDIUM',
    detection_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    exception_status ENUM('OPEN', 'CLOSED', 'ACKNOWLEDGED') DEFAULT 'OPEN',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (control_id) REFERENCES control_catalog(control_id),
    FOREIGN KEY (execution_id) REFERENCES assurance_execution(execution_id),
    INDEX idx_control_id (control_id),
    INDEX idx_execution_id (execution_id),
    INDEX idx_detection_timestamp (detection_timestamp)
);

-- Synthetic user access data for access review control
CREATE TABLE IF NOT EXISTS grc_assurance.synthetic_users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    user_name VARCHAR(255),
    department VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Synthetic role assignments
CREATE TABLE IF NOT EXISTS grc_assurance.synthetic_role_assignments (
    assignment_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    assigned_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES synthetic_users(user_id),
    INDEX idx_user_id (user_id)
);

-- Synthetic approved roles
CREATE TABLE IF NOT EXISTS grc_assurance.synthetic_approved_roles (
    approved_role_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    approval_date DATE,
    approved_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES synthetic_users(user_id),
    INDEX idx_user_id (user_id)
);
