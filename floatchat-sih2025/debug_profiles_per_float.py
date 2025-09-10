#!/usr/bin/env python3
"""
Debug profiles per float query
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_profiles_per_float():
    """Debug the profiles per float query."""
    
    # Initialize system
    system = FloatChatSystem()
    
    query = "can you tell me how many profiles for each floats in the database"
    print(f"Testing query: '{query}'")
    
    # Parse the query
    sql, params = system.parse_natural_language_query(query)
    print(f"Generated SQL:\n{sql}")
    print(f"Parameters: {params}")
    
    # Execute the query  
    results = system.execute_query(sql, params)
    print(f"Results: {results}")
    
    # Show what the correct query should be
    print(f"\n{'='*60}")
    print("CORRECT QUERY SHOULD BE:")
    print('='*60)
    
    correct_sql = """
    SELECT f.float_id, COUNT(p.profile_id) as profile_count
    FROM floats f 
    LEFT JOIN profiles p ON f.float_id = p.float_id
    GROUP BY f.float_id
    ORDER BY f.float_id
    """
    
    correct_results = system.execute_query(correct_sql)
    print(f"Correct SQL:\n{correct_sql}")
    print(f"Correct results (first 5): {correct_results[:5] if correct_results else None}")
    print(f"Total floats with profile counts: {len(correct_results) if correct_results else 0}")

if __name__ == "__main__":
    debug_profiles_per_float()