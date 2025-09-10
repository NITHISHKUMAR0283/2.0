#!/usr/bin/env python3
"""
Test multiple count query types
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

async def test_multiple_count_queries():
    """Test various count queries."""
    
    # Initialize system
    system = FloatChatSystem()
    
    test_queries = [
        "how many floats are in the database",
        "count of measurements", 
        "total profiles",
        "number of floats"
    ]
    
    for query in test_queries:
        print(f"\nTesting: '{query}'")
        print("-" * 40)
        
        try:
            # Parse and execute
            sql, params = system.parse_natural_language_query(query)
            db_results = system.execute_query(sql, params)
            print(f"Database results: {db_results}")
            
            # Get AI response
            ai_response = await system.process_ai_query(query, db_results)
            print(f"AI Response: {ai_response}")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_multiple_count_queries())