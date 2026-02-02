"""Test script to verify Fabric SQL connection with token refresh."""
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

load_dotenv()

from azure_sql_agent.config import load_database_config
from azure_sql_agent.connections import build_sql_database

print("=" * 60)
print("Testing Fabric SQL Connection with Token Refresh")
print("=" * 60)

# Load config
config = load_database_config()
print(f"\nServer: {config.server}")
print(f"Database: {config.database}")
print(f"Driver: {config.driver}")
print(f"Allowed Tables: {config.allowed_tables}")

# Build database connection
print("\n--- Building SQL Database Connection ---")
db = build_sql_database(config)

# Get schema info
print("\n--- Schema Information ---")
schema = db.get_table_info()
print(schema)

# Test a simple query
print("\n--- Testing Query Execution ---")
try:
    result = db.run("SELECT TOP 5 * FROM [dbo].[rpt_PlanPurchasePDS]")
    print("Query executed successfully!")
    print(result)
except Exception as e:
    print(f"Query failed: {e}")

print("\n--- Testing Count Query ---")
try:
    result = db.run("SELECT COUNT(*) AS TotalRecords FROM [dbo].[rpt_PlanPurchasePDS]")
    print("Count query executed successfully!")
    print(result)
except Exception as e:
    print(f"Count query failed: {e}")

print("\n" + "=" * 60)
print("Connection test completed!")
print("=" * 60)
