#!/usr/bin/env python3
"""
Debug the ambiguous column name error
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_ambiguous_query():
    """Debug the ambiguous column name error."""
    
    # Initialize system
    system = FloatChatSystem()
    
    query = "can you list how many profile means one reading profile"
    print(f"Testing problematic query: '{query}'")
    
    # Parse the query
    try:
        sql, params = system.parse_natural_language_query(query)
        print(f"Generated SQL:\n{sql}")
        print(f"Parameters: {params}")
        
        # Try to execute the query
        results = system.execute_query(sql, params)
        print(f"Results: {results}")
        
    except Exception as e:
        print(f"Error during parsing/execution: {e}")
        
    # Test similar queries to understand the pattern
    similar_queries = [
        "how many profile",
        "profile means reading",
        "list profile readings"
    ]
    
    for test_query in similar_queries:
        print(f"\n--- Testing similar: '{test_query}' ---")
        try:
            sql, params = system.parse_natural_language_query(test_query)
            print(f"SQL: {sql[:100]}...")  # First 100 chars
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    debug_ambiguous_query()