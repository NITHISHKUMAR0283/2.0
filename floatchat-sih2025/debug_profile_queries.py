#!/usr/bin/env python3
"""
Debug profile query issues
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_profile_queries():
    """Debug profile-related queries."""
    
    # Initialize system
    system = FloatChatSystem()
    
    test_queries = [
        "can you tell me how many profiles available for the 1st float you given",
        "how many profiles for float 2902748",
        "profiles count for first float"
    ]
    
    print("First, let's check the actual profile count for the first float:")
    print("=" * 60)
    
    # Check actual profile count for first float
    actual_query = """
    SELECT f.float_id, COUNT(p.profile_id) as profile_count
    FROM floats f 
    LEFT JOIN profiles p ON f.float_id = p.float_id
    WHERE f.float_id = '2902748'
    GROUP BY f.float_id
    """
    
    actual_result = system.execute_query(actual_query)
    print(f"Actual profile count for float 2902748: {actual_result}")
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Testing: '{query}'")
        print('='*60)
        
        # Parse the query
        try:
            sql, params = system.parse_natural_language_query(query)
            print(f"Generated SQL:\n{sql}")
            print(f"Parameters: {params}")
            
            # Execute the query  
            results = system.execute_query(sql, params)
            print(f"Number of results: {len(results) if results else 0}")
            
            if results:
                print(f"Results: {results}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    debug_profile_queries()