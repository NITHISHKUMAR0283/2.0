#!/usr/bin/env python3
"""
Debug what data the LLM actually receives
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

async def debug_llm_input():
    """Debug the data sent to the LLM."""
    
    # Initialize system
    system = FloatChatSystem()
    
    # Test the temperature query
    query = "i need temperature of all the 50 record of the first float"
    print(f"Testing query: '{query}'")
    
    # Parse and execute database query
    sql, params = system.parse_natural_language_query(query)
    db_results = system.execute_query(sql, params)
    
    print(f"\nDatabase returned {len(db_results)} records")
    print(f"First 3 actual database records:")
    for i, record in enumerate(db_results[:3]):
        print(f"  Record {i+1}: {record}")
    
    # Check what context gets built for the LLM
    print(f"\n" + "="*60)
    print("CHECKING LLM INPUT CONTEXT...")
    print("="*60)
    
    # Simulate the context building logic
    if db_results and len(db_results) > 0:
        # Check if this is a COUNT query
        is_count_query = (len(db_results) == 1 and 
                          any(key.startswith('total_') for key in db_results[0].keys()))
        
        print(f"Is count query: {is_count_query}")
        
        if not is_count_query:
            record_count = len(db_results)
            print(f"Record count: {record_count}")
            
            # Check what gets shown to LLM
            if db_results[0]:
                sample_keys = list(db_results[0].keys())
                print(f"Available fields: {sample_keys}")
                
                print(f"\nFirst 5 records that would be shown to LLM:")
                for i, record in enumerate(db_results[:5]):
                    # Simulate the validation logic
                    record_summary = {}
                    for key, value in record.items():
                        if key in ['float_id', 'profile_count', 'avg_temp', 'avg_salinity', 'distance_approx', 'temperature', 'depth', 'profile_date']:
                            if isinstance(value, (int, float)):
                                if key == 'temperature' and (-5 <= value <= 35):
                                    record_summary[key] = round(value, 2)
                                else:
                                    record_summary[key] = value
                            else:
                                record_summary[key] = value
                    print(f"  Float {i+1}: {record_summary}")

if __name__ == "__main__":
    asyncio.run(debug_llm_input())