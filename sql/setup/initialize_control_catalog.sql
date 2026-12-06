-- Initialize Control Catalog
-- Define all controls that will be tested

INSERT INTO grc_assurance.control_catalog
(control_id, control_name, control_objective, risk_addressed, control_description, control_owner, control_frequency, test_procedure, expected_result, exception_criteria, evidence_source)
VALUES

-- DATA-001: Completeness
('DATA-001',
 'Data Completeness',
 'Ensure that every rental transaction is associated with a valid customer record',
 'Data integrity and accuracy of business records',
 'Tests referential integrity between rental and customer tables using LEFT JOIN to identify orphaned records',
 'Database Administrator',
 'Monthly',
 'Execute SQL query identifying rentals with no corresponding customer',
 'Zero rental records with missing customer references',
 'Any rental with customer_id not found in customer table',
 'Sakila rental table'),

-- DATA-002: Duplicates
('DATA-002',
 'Duplicate Transaction Detection',
 'Identify potentially duplicated payment transactions that indicate data quality or system issues',
 'Data quality and accuracy, prevention of erroneous transaction processing',
 'Uses SQL aggregation to identify multiple payments with identical customer, amount, and date',
 'Finance Controller',
 'Weekly',
 'Group payments by customer, amount, and date and identify groups with count > 1',
 'No duplicate payment transactions within a business day',
 'Two or more payments with identical customer_id, amount, and date',
 'Sakila payment table'),

-- DATA-003: Reconciliation
('DATA-003',
 'Payment Reconciliation',
 'Ensure payment totals calculated in SQL match totals calculated independently in Python/Pandas',
 'Data integrity, accuracy of financial reconciliation procedures',
 'Aggregates payments by customer and month using SQL, then independently calculates using Pandas and compares results',
 'Finance Manager',
 'Monthly',
 'Calculate monthly payment totals by customer in SQL and Python, compare',
 'SQL and Python calculations agree to within $0.01 for all customer-month combinations',
 'Mismatch between SQL and Python calculations exceeding $0.01',
 'Sakila payment table'),

-- ACCESS-001: Access Review
('ACCESS-001',
 'User Access Review',
 'Verify that assigned user access matches the approved baseline and prevent unauthorized access',
 'Information security, access control, segregation of duties',
 'Compares actual role assignments against approved baseline, identifies unauthorized and missing access',
 'IT Security Officer',
 'Quarterly',
 'Join synthetic assigned roles with approved roles and identify mismatches',
 'All assigned access matches approved baseline; no unauthorized access',
 'User has assigned role not in approved baseline, or missing approved role',
 'GRC Assurance database synthetic tables');
