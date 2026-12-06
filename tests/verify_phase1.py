#!/usr/bin/env python3
"""
Phase 1 verification script.
Tests database connectivity and configuration.
"""
import sys
sys.path.insert(0, '/home/kelvin/Documents/GRC-ControlSight/src')

from grc_assurance import config
from grc_assurance.database import DatabaseConnection

print("=" * 60)
print("Phase 1: Foundation Verification")
print("=" * 60)

# Test configuration loading
print("\n1. Configuration Loading:")
print(f"   ✓ MYSQL_HOST: {config.MYSQL_HOST}")
print(f"   ✓ MYSQL_PORT: {config.MYSQL_PORT}")
print(f"   ✓ MYSQL_DATABASE: {config.MYSQL_DATABASE}")
print(f"   ✓ MYSQL_USERNAME: {config.MYSQL_USERNAME}")
print(f"   ✓ GRC_ASSURANCE_SCHEMA: {config.GRC_ASSURANCE_SCHEMA}")

# Test database connectivity
print("\n2. Database Connectivity:")
db = DatabaseConnection()
db.connect()

sakila_ok = db.test_sakila_connection()
print(f"   {'✓' if sakila_ok else '✗'} Sakila database connection: {'OK' if sakila_ok else 'FAILED'}")

assurance_ok = db.test_assurance_connection()
print(f"   {'✓' if assurance_ok else '✗'} GRC Assurance connection: {'OK' if assurance_ok else 'FAILED'}")
if not assurance_ok:
    print("      Note: This is expected if grc_assurance schema doesn't exist yet.")

# Test Sakila data access
print("\n3. Sakila Database Access (read-only):")
try:
    result = db.execute_query("SELECT COUNT(*) as table_count FROM information_schema.tables WHERE table_schema='sakila'", "sakila")
    if result:
        print(f"   ✓ Sakila contains {result[0][0]} tables")
except Exception as e:
    print(f"   ✗ Error accessing Sakila: {e}")

print("\n" + "=" * 60)
print("ACTION REQUIRED:")
print("=" * 60)
print("""
The grc_assurance schema needs to be created with admin privileges.

Option 1: Use MySQL root user to create the schema
   Run this command with MySQL root or admin credentials:

   mysql -u root -p < sql/setup/create_assurance_schema.sql

   Then grant permissions to audit_user:

   mysql -u root -p -e "GRANT ALL PRIVILEGES ON grc_assurance.* TO 'audit_user'@'localhost';"
   mysql -u root -p -e "FLUSH PRIVILEGES;"

Option 2: Manually create schema in your MySQL GUI tool
   Execute: sql/setup/create_assurance_schema.sql
   Then grant permissions to audit_user as shown above

After creating the schema, run this verification script again.
""")
print("=" * 60)
