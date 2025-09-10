#!/usr/bin/env python3
"""
Test Chennai Query Fix - Simple test
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_chennai_query():
    """Test that Chennai query returns proper float IDs"""
    print("TESTING CHENNAI QUERY FIX")
    print("=" * 50)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        # Test Chennai query
        test_query = "float near chennai"
        print(f"Query: '{test_query}'")
        
        # Parse and execute query
        sql_query, params = system.parse_natural_language_query(test_query)
        print("Generated SQL:")
        print(sql_query)
        
        # Execute query
        data = system.execute_query(sql_query, params)
        print(f"Database returned {len(data)} records")
        
        if data and len(data) > 0:
            print("First 3 results:")
            for i, record in enumerate(data[:3]):
                print(f"  {i+1}. Float {record.get('float_id', 'N/A')}")
                print(f"     Location: {record.get('deployment_latitude', 'N/A')}N, {record.get('deployment_longitude', 'N/A')}E")
                print(f"     Profiles: {record.get('profile_count', 'N/A')}")
                if 'avg_temp' in record:
                    print(f"     Avg Temp: {record.get('avg_temp', 'N/A'):.2f}°C")
            
            # Check if float_id is present and not None
            has_float_ids = all(record.get('float_id') is not None for record in data[:5])
            print(f"\nFloat IDs present: {has_float_ids}")
            
            return data, has_float_ids
        else:
            print("No data returned!")
            return [], False
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return [], False

def main():
    data, success = test_chennai_query()
    
    print("\n" + "=" * 50)
    if success and data:
        print("SUCCESS: Chennai query is working!")
        print(f"- Returns {len(data)} floats with proper IDs")
        print("- Float deployment locations available")
        print("- Should work properly in the web interface")
    else:
        print("ISSUE: Chennai query needs more work")
        if not data:
            print("- No data returned from database")
        else:
            print("- Float IDs missing from results")

if __name__ == "__main__":
    main()