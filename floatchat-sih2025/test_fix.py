#!/usr/bin/env python3
"""
Test the fixed LLM response for count queries
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

async def test_count_query_fix():
    """Test the fixed count query handling."""
    
    # Initialize system
    system = FloatChatSystem()
    
    # Test the count query
    test_query = "how many floats are there in you database"
    print(f"Testing query: '{test_query}'")
    
    # Parse and execute database query
    sql, params = system.parse_natural_language_query(test_query)
    db_results = system.execute_query(sql, params)
    
    print(f"\nDatabase results: {db_results}")
    
    # Process with AI (this should now correctly handle count values)
    ai_response = await system.process_ai_query(test_query, db_results)
    
    print(f"\nAI Response:")
    print("-" * 50)
    print(ai_response)
    print("-" * 50)
    
    # Expected: Should say "17 floats" somewhere in response
    if "17" in ai_response and "floats" in ai_response:
        print("\nSUCCESS: Count query fixed correctly!")
    else:
        print("\nISSUE: Count query still not working correctly")

if __name__ == "__main__":
    asyncio.run(test_count_query_fix())