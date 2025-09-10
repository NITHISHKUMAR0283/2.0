#!/usr/bin/env python3
"""
Test India Query Fix - Simple test without unicode
"""

import sys
import os
import asyncio
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_india_query():
    """Test that 'float near India' query uses specific SQL and real data"""
    print("TESTING INDIA QUERY FIX")
    print("=" * 50)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        # Test the specific query
        test_query = "give me a float near to india"
        print(f"Query: '{test_query}'")
        
        # Parse query and check SQL
        sql_query, params = system.parse_natural_language_query(test_query)
        print("SQL Query generated:")
        print(sql_query)
        
        # Execute and get results
        data = system.execute_query(sql_query, params)
        print(f"Database returned {len(data)} records")
        
        if data and len(data) > 0:
            print("First 3 results:")
            for i, record in enumerate(data[:3]):
                print(f"  {i+1}. Float {record['float_id']}: {record['deployment_latitude']:.2f}N, {record['deployment_longitude']:.2f}E")
            
            # Test AI response
            print("\nTesting AI Response...")
            ai_response = await system.process_ai_query(test_query, data)
            print("AI Response:")
            print(ai_response[:500])
            
            # Check if AI mentions real float ID
            real_float_id = str(data[0]['float_id'])
            if real_float_id in ai_response:
                print(f"\nSUCCESS: AI mentioned real Float {real_float_id}")
                return True
            else:
                print(f"\nISSUE: AI did not mention Float {real_float_id}")
                return False
        else:
            print("No data returned!")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    success = await test_india_query()
    
    print("\n" + "=" * 50)
    if success:
        print("SUCCESS: India query fix is working!")
        print("The AI now uses actual database results.")
    else:
        print("ISSUE: Further debugging needed.")

if __name__ == "__main__":
    asyncio.run(main())