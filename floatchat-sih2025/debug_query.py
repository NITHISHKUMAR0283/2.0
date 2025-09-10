#!/usr/bin/env python3
"""
Debug the query parsing issue
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_query_parsing():
    """Debug the specific query parsing issue."""
    
    # Initialize system
    system = FloatChatSystem()
    
    # Test the problematic query
    test_query = "how many floats are there in you database"
    print(f"Testing query: '{test_query}'")
    
    # Parse the query
    sql, params = system.parse_natural_language_query(test_query)
    print(f"\nGenerated SQL: {sql}")
    print(f"Parameters: {params}")
    
    # Execute the query
    results = system.execute_query(sql, params)
    print(f"\nResults: {results}")
    
    # Also test the correct pattern matching
    query_lower = test_query.lower()
    float_words = ['floats', 'instruments', 'devices']
    
    print(f"\nQuery lowercase: '{query_lower}'")
    print(f"Float word matches:")
    for word in float_words:
        match = word in query_lower
        print(f"  '{word}' in query: {match}")
    
    # Test the any() function
    any_match = any(float_word in query_lower for float_word in float_words)
    print(f"\nAny match result: {any_match}")
    
    # Test the correct SQL manually
    print("\nTesting correct SQL manually:")
    correct_sql = "SELECT COUNT(DISTINCT float_id) as total_floats FROM floats"
    manual_results = system.execute_query(correct_sql)
    print(f"Manual results: {manual_results}")

if __name__ == "__main__":
    debug_query_parsing()