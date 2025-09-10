#!/usr/bin/env python3
"""
Debug temperature query responses
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

def debug_temperature_queries():
    """Debug temperature-related queries."""
    
    # Initialize system
    system = FloatChatSystem()
    
    test_queries = [
        "can you tell me the average temperature of all the float measurement",
        "give me temperature reading for the first float", 
        "i need temperature of all the 50 record of the first float"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Testing: '{query}'")
        print('='*60)
        
        # Parse the query
        sql, params = system.parse_natural_language_query(query)
        print(f"Generated SQL:\n{sql}")
        print(f"Parameters: {params}")
        
        # Execute the query  
        results = system.execute_query(sql, params)
        print(f"\nNumber of results: {len(results) if results else 0}")
        
        if results and len(results) <= 5:
            print(f"All results:\n{results}")
        elif results:
            print(f"First 3 results:")
            for i, result in enumerate(results[:3]):
                print(f"  {i+1}: {result}")
            print(f"Last 2 results:")
            for i, result in enumerate(results[-2:], len(results)-1):
                print(f"  {i}: {result}")
        
        # Check if temperatures are actually different
        if results and 'temperature' in str(results[0]):
            temps = []
            for result in results[:10]:  # Check first 10
                if isinstance(result, dict) and 'temperature' in result:
                    temps.append(result['temperature'])
            
            if temps:
                print(f"\nFirst 10 temperature values: {temps}")
                print(f"Temperature range: {min(temps):.2f} to {max(temps):.2f}")
                print(f"Are all temperatures identical? {len(set(temps)) == 1}")

if __name__ == "__main__":
    debug_temperature_queries()