#!/usr/bin/env python3
"""
Debug the float listing query
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_list_query():
    """Debug the float listing query."""
    
    # Initialize system
    system = FloatChatSystem()
    
    # Test the problematic query
    test_queries = [
        "can you list all the 17 floats",
        "list all floats",
        "show all float IDs",
        "give me all the float IDs"
    ]
    
    for query in test_queries:
        print(f"\nTesting: '{query}'")
        print("-" * 40)
        
        # Parse the query
        sql, params = system.parse_natural_language_query(query)
        print(f"Generated SQL: {sql}")
        print(f"Parameters: {params}")
        
        # Execute the query  
        results = system.execute_query(sql, params)
        print(f"Number of results: {len(results) if results else 0}")
        
        if results and len(results) <= 5:
            print(f"Sample results: {results}")
        elif results:
            print(f"First 2 results: {results[:2]}")

if __name__ == "__main__":
    debug_list_query()