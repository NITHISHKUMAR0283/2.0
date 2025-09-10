#!/usr/bin/env python3
"""
Interactive Test Interface for Ultimate FloatChat System
"""

import asyncio
from ultimate_floatchat_system import UltimateFloatChatSystem

async def interactive_test():
    """Interactive testing interface."""
    print("=" * 60)
    print("ULTIMATE FLOATCHAT SYSTEM - INTERACTIVE TEST")
    print("=" * 60)
    print("Loading system... Please wait...")
    
    # Initialize system
    try:
        system = UltimateFloatChatSystem()
        print("[SUCCESS] System loaded successfully!")
        print("\nDatabase Stats:")
        stats = system.get_database_stats()
        for key, value in stats.items():
            print(f"  • {key}: {value}")
        
        print("\n" + "=" * 60)
        print("TEST YOUR QUERIES")
        print("=" * 60)
        print("Try any of these query types:")
        print("  • Count queries: 'How many floats are in the database?'")
        print("  • Per-float data: 'How many profiles does each float have?'")
        print("  • Temperature queries: 'What are the min/max temperatures?'")
        print("  • Data quality: 'What is the quality of the data?'")
        print("  • Summary: 'Give me a summary of the dataset'")
        print("  • Conversational: 'Tell me about this oceanographic data'")
        print("\nType 'quit' to exit")
        print("-" * 60)
        
        while True:
            query = input("\nYour query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not query:
                continue
            
            print("[PROCESSING] Query...")
            result = await system.process_query(query, verbose=True)
            
            print(f"\n[RESPONSE]")
            print(f"{result['response']}")
            print(f"\n[METADATA]")
            print(f"  • Strategy: {result.get('matched_strategy', 'Unknown')}")
            print(f"  • Confidence: {result.get('confidence', 0):.1%}")
            print(f"  • Data Records: {result.get('data_records', 0)}")
            print(f"  • Success: {'[PASS]' if result['success'] else '[FAIL]'}")
            print("-" * 60)
    
    except Exception as e:
        print(f"[ERROR] System initialization failed: {e}")
        print("Please check your setup and try again.")

if __name__ == "__main__":
    asyncio.run(interactive_test())