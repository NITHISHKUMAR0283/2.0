#!/usr/bin/env python3
"""
Test the temperature fabrication fix
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

async def test_temperature_fix():
    """Test the fixed temperature response."""
    
    # Initialize system
    system = FloatChatSystem()
    
    # Test the temperature query
    query = "i need temperature of all the 50 record of the first float"
    print(f"Testing query: '{query}'")
    
    # Parse and execute database query
    sql, params = system.parse_natural_language_query(query)
    db_results = system.execute_query(sql, params)
    
    print(f"\nDatabase results: {len(db_results)} records")
    print(f"First 3 actual temperatures: {[r['temperature'] for r in db_results[:3]]}")
    
    # Process with AI
    ai_response = await system.process_ai_query(query, db_results)
    
    print(f"\n{'='*60}")
    print("AI RESPONSE:")
    print('='*60)
    print(ai_response)
    print('='*60)
    
    # Check for fabrication
    actual_temps = [round(r['temperature'], 2) for r in db_results[:10]]
    print(f"\nActual first 10 temperatures: {actual_temps}")
    
    # Check if response contains actual temperatures
    fabrication_detected = False
    for temp in actual_temps[:5]:
        if str(temp) not in ai_response:
            fabrication_detected = True
            break
    
    if fabrication_detected:
        print("❌ FABRICATION DETECTED: AI response doesn't match database values")
    else:
        print("✅ SUCCESS: AI response uses actual database values")

if __name__ == "__main__":
    asyncio.run(test_temperature_fix())