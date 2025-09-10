#!/usr/bin/env python3
"""
Test Temperature Query Improvements
"""

import asyncio
from ultimate_floatchat_system import UltimateFloatChatSystem

async def test_temperature_queries():
    """Test the improved temperature querying capabilities."""
    
    print("TESTING TEMPERATURE QUERY IMPROVEMENTS")
    print("=" * 60)
    
    system = UltimateFloatChatSystem()
    
    temperature_tests = [
        "give me float which has temperature above 32 degree",
        "can you give me float id which have temperature measurement greater than 32 degree in its entire measurement data",
        "give me float id which have temperature between 28 and 30",
        "floats with temperature above 30",
        "temperature greater than 31",
        "floats with high temperature"
    ]
    
    for i, query in enumerate(temperature_tests, 1):
        print(f"\n[TEST {i}] {query}")
        print("-" * 50)
        
        try:
            result = await system.process_query(query, verbose=True)
            
            print(f"Strategy: {result.get('matched_strategy', 'Unknown')}")
            print(f"Confidence: {result.get('confidence', 0):.1%}")
            print(f"Data Records: {result.get('data_records', 0)}")
            print(f"Success: {'✅' if result['success'] else '❌'}")
            print(f"\nResponse:")
            print(result['response'])
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n{'='*60}")
    print("Temperature query improvements testing completed!")

if __name__ == "__main__":
    asyncio.run(test_temperature_queries())