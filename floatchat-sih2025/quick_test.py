#!/usr/bin/env python3
"""
Quick Test for Ultimate FloatChat System
"""

import asyncio
from ultimate_floatchat_system import UltimateFloatChatSystem

async def quick_test():
    """Quick test with sample queries."""
    
    test_queries = [
        "How many ARGO floats are in the database?",
        "How many profiles does each float have?", 
        "What are the minimum and maximum temperatures for each float?",
        "Give me a summary of the oceanographic dataset",
        "What is the quality of the data?",
        "Tell me about this dataset",
        "List all floats",
        "Temperature data for first float"
    ]
    
    print("ULTIMATE FLOATCHAT SYSTEM - QUICK TEST")
    print("=" * 50)
    
    try:
        system = UltimateFloatChatSystem()
        print("[SUCCESS] System loaded!")
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n[TEST {i}] {query}")
            result = await system.process_query(query)
            
            success_indicator = "[PASS]" if result['success'] else "[FAIL]"
            print(f"{success_indicator} {result['response'][:100]}...")
            
        print(f"\n[COMPLETE] All {len(test_queries)} tests completed!")
        
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    asyncio.run(quick_test())