#!/usr/bin/env python3
"""
Test Sri Lanka Query Fix 
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        # Test Sri Lanka query
        test_query = "show float near srilanka"
        print(f"Query: '{test_query}'")
        
        # Parse and execute query
        sql_query, params = system.parse_natural_language_query(test_query)
        print("Generated SQL:")
        print(sql_query)
        
        # Execute query
        data = system.execute_query(sql_query, params)
        print(f"Database returned {len(data)} records")
        
        if data and len(data) > 0:
            print("Results:")
            for i, record in enumerate(data):
                print(f"  {i+1}. Float {record.get('float_id', 'N/A')}")
                print(f"     Location: {record.get('deployment_latitude', 'N/A')}N, {record.get('deployment_longitude', 'N/A')}E")
        else:
            print("No floats found near Sri Lanka (this might be expected)")
        
        return True
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\nSri Lanka query test completed successfully!")
    else:
        print("\nSri Lanka query test failed!")