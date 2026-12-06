-- Synthetic User Access Data for ACCESS-001 Control Testing
-- This demonstrates access review controls with synthetic data

-- Insert sample users
INSERT INTO grc_assurance.synthetic_users (username, user_name, department) VALUES
('alice', 'Alice Johnson', 'Finance'),
('bob', 'Bob Smith', 'IT'),
('carol', 'Carol Williams', 'HR'),
('david', 'David Brown', 'Finance'),
('eve', 'Eve Davis', 'IT');

-- Insert assigned role assignments (actual current state)
-- Alice has roles 1 and 2 (Finance and Reporting)
INSERT INTO grc_assurance.synthetic_role_assignments (user_id, role_id, assigned_date) VALUES
(1, 1, '2025-01-01'),  -- Alice: Finance
(1, 2, '2025-01-01'),  -- Alice: Reporting
-- Bob has roles 2, 3, and 4 (Reporting, Admin, Database)
(2, 2, '2025-01-01'),  -- Bob: Reporting
(2, 3, '2025-01-01'),  -- Bob: Admin
(2, 4, '2025-01-01'),  -- Bob: Database
-- Carol has role 5 (HR) - correct
(3, 5, '2025-01-01'),  -- Carol: HR
-- David has roles 1 and 99 (Finance and NON-EXISTENT - unauthorized)
(4, 1, '2025-01-01'),  -- David: Finance
(4, 99, '2025-01-01'), -- David: Unauthorized Role 99
-- Eve has role 2 (Reporting) - correct
(5, 2, '2025-01-01');  -- Eve: Reporting

-- Insert approved role baseline (what should be assigned)
-- Alice should have role 1 only (Finance)
INSERT INTO grc_assurance.synthetic_approved_roles (user_id, role_id, approval_date, approved_by) VALUES
(1, 1, '2025-01-01', 'manager_1'),      -- Alice: Finance (approved)
-- Bob should have role 2 only (Reporting)
(2, 2, '2025-01-01', 'manager_2'),      -- Bob: Reporting (approved)
-- Carol should have role 5 only (HR)
(3, 5, '2025-01-01', 'manager_3'),      -- Carol: HR (approved)
-- David should have role 1 only (Finance)
(4, 1, '2025-01-01', 'manager_4'),      -- David: Finance (approved)
-- Eve should have role 2 and 5 (Reporting and HR)
(5, 2, '2025-01-01', 'manager_5'),      -- Eve: Reporting (approved)
(5, 5, '2025-01-01', 'manager_5');      -- Eve: HR (approved)

-- Summary of expected exceptions:
-- Alice: Has role 2 (Reporting) but not approved - UNAUTHORIZED ACCESS
-- Bob: Has roles 3, 4 (Admin, Database) but not approved - UNAUTHORIZED ACCESS
-- David: Has role 99 (non-existent) but not approved - UNAUTHORIZED ACCESS
-- Eve: Missing role 5 (HR) in assignments - MISSING ASSIGNED ACCESS
