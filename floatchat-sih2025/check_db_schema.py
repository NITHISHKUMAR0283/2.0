#!/usr/bin/env python3
"""Check database schema to understand available tables and columns"""

import sqlite3
import pandas as pd

def check_database_schema():
    db_path = "floatchat_indian_ocean_enhanced.db"
    
    try:
        conn = sqlite3.connect(db_path)
        
        print("🗄️ Database Tables:")
        print("=" * 40)
        
        # Get all tables
        tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)
        print(tables)
        
        print("\n📊 Table Schemas:")
        print("=" * 40)
        
        for table_name in tables['name']:
            print(f"\n🔍 Table: {table_name}")
            print("-" * 30)
            
            # Get schema for each table
            schema = pd.read_sql_query(f"PRAGMA table_info({table_name})", conn)
            print(schema[['name', 'type']].to_string(index=False))
            
            # Get row count
            count = pd.read_sql_query(f"SELECT COUNT(*) as count FROM {table_name}", conn)
            print(f"Row count: {count['count'].iloc[0]}")
            
            # Show sample data
            sample = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 3", conn)
            print("Sample data:")
            print(sample.to_string(index=False, max_cols=6))
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_database_schema()