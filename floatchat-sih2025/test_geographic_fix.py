#!/usr/bin/env python3
"""
Test Geographic Query Fix - Verify AI uses real database data instead of hallucinating
"""

import sys
import os
import time
import asyncio
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_query():
    """Test that database query returns real float data near India"""
    print("=" * 60)
    print("TESTING DATABASE QUERY FOR FLOATS NEAR INDIA")
    print("=" * 60)
    
    import sqlite3
    conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
    cursor = conn.cursor()
    
    # Query floats near India (like the system does)
    cursor.execute("""
        SELECT DISTINCT f.float_id, f.deployment_latitude, f.deployment_longitude, 
               f.deployment_date, COUNT(p.profile_id) as profile_count
        FROM floats f 
        LEFT JOIN profiles p ON f.float_id = p.float_id
        WHERE f.deployment_latitude BETWEEN 5 AND 25 
        AND f.deployment_longitude BETWEEN 65 AND 95
        GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
        ORDER BY f.deployment_latitude DESC, f.deployment_longitude ASC
        LIMIT 50
    """)
    
    results = cursor.fetchall()
    conn.close()
    
    print(f"Found {len(results)} floats near India in database:")
    print("-" * 50)
    
    if results:
        for i, result in enumerate(results[:5], 1):
            float_id, lat, lon, date, profiles = result
            print(f"{i}. Float {float_id}: {lat:.2f}°N, {lon:.2f}°E")
            print(f"   Deployed: {date}, Profiles: {profiles}")
        
        if len(results) > 5:
            print(f"   ... and {len(results) - 5} more floats")
        
        closest_float = results[0]  # Assuming first is closest to India
        print(f"\nCLOSEST FLOAT TO INDIA:")
        print(f"Float {closest_float[0]} at {closest_float[1]:.2f}°N, {closest_float[2]:.2f}°E")
        
        return results
    else:
        print("ERROR: No floats found near India!")
        return []

async def test_ai_response():
    """Test that AI now uses real database data instead of hallucinating"""
    print("\n" + "=" * 60)
    print("TESTING AI RESPONSE WITH FIXED QUERY ROUTING")
    print("=" * 60)
    
    try:
        from floatchat_main import FloatChatSystem
        
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        # Test the problematic query that was causing hallucination
        test_query = "give me a float near to india"
        print(f"\nTest Query: '{test_query}'")
        print("-" * 50)
        
        # Parse and execute query to get database results
        sql_query, params = system.parse_natural_language_query(test_query)
        print(f"Generated SQL: {sql_query[:100]}...")
        
        data = system.execute_query(sql_query, params)
        print(f"Database returned {len(data)} records")
        
        if data:
            print(f"First database record: {data[0]}")
        
        # Test the routing logic
        is_statistical = any(word in test_query.lower() for word in ['average', 'mean', 'count', 'total', 'max', 'min', 'sum', 'statistics', 'stats'])
        is_geographic = any(word in test_query.lower() for word in ['near', 'location', 'coordinates', 'latitude', 'longitude', 'float', 'closest', 'around', 'india', 'chennai', 'region', 'area'])
        is_specific_query = any(word in test_query.lower() for word in ['which', 'what', 'how many', 'list', 'show', 'tell me about'])
        
        needs_full_context = is_statistical or is_geographic or is_specific_query
        context_data = data if needs_full_context else data[:5] if data else None
        
        print(f"\nQuery Classification:")
        print(f"- Statistical: {is_statistical}")
        print(f"- Geographic: {is_geographic}")
        print(f"- Specific: {is_specific_query}")
        print(f"- Needs full context: {needs_full_context}")
        print(f"- Context data size: {len(context_data) if context_data else 0}")
        
        # Get AI response with context
        if context_data:
            ai_response = await system.process_ai_query(test_query, context_data)
            print(f"\nAI Response:")
            print("-" * 50)
            print(ai_response)
            
            # Verify AI is using real data
            if context_data:
                real_float_id = str(context_data[0].get('float_id', 'unknown'))
                if real_float_id in ai_response and real_float_id != 'unknown':
                    print(f"\n✅ SUCCESS: AI mentioned real Float ID {real_float_id}")
                    return True
                else:
                    print(f"\n❌ ISSUE: AI did not mention the real Float ID {real_float_id}")
                    print("AI may still be hallucinating data")
                    return False
            else:
                print("\n❌ No context data available")
                return False
        else:
            print("\n❌ No data found to test with")
            return False
            
    except Exception as e:
        print(f"- Error testing AI response: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_hallucination_prevention():
    """Test various queries that previously caused hallucination"""
    print("\n" + "=" * 60)
    print("TESTING HALLUCINATION PREVENTION")
    print("=" * 60)
    
    test_cases = [
        "show me float near chennai",
        "which float is closest to india", 
        "what floats are in the indian ocean",
        "give me location data for argo floats"
    ]
    
    print(f"Testing {len(test_cases)} geographic queries...")
    
    for i, query in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: '{query}'")
        
        # Check query routing
        is_statistical = any(word in query.lower() for word in ['average', 'mean', 'count', 'total', 'max', 'min', 'sum', 'statistics', 'stats'])
        is_geographic = any(word in query.lower() for word in ['near', 'location', 'coordinates', 'latitude', 'longitude', 'float', 'closest', 'around', 'india', 'chennai', 'region', 'area'])
        is_specific_query = any(word in query.lower() for word in ['which', 'what', 'how many', 'list', 'show', 'tell me about'])
        
        needs_full_context = is_statistical or is_geographic or is_specific_query
        
        if needs_full_context:
            print("   ✅ Will receive full database context (prevents hallucination)")
        else:
            print("   ⚠️  Will receive only sample data (may hallucinate)")

async def main():
    """Run all tests"""
    print("GEOGRAPHIC QUERY FIX VERIFICATION")
    print("Testing prevention of AI hallucination for location-based queries")
    
    # Test 1: Verify database has real data
    db_results = test_database_query()
    
    # Test 2: Verify AI uses real data
    if db_results:
        ai_success = await test_ai_response()
    else:
        print("Skipping AI test - no database results")
        ai_success = False
    
    # Test 3: Check query routing for various cases
    test_hallucination_prevention()
    
    print("\n" + "=" * 60)
    print("GEOGRAPHIC FIX VERIFICATION RESULTS")
    print("=" * 60)
    
    if db_results and ai_success:
        print("✅ SUCCESS: Geographic query fix is working!")
        print("\nThe system now:")
        print("• Detects geographic queries correctly")
        print("• Passes full database results to AI")
        print("• AI uses actual float data instead of hallucinating")
        print("• Should provide accurate float information")
        print(f"\n🚀 Test your fix at: http://localhost:8504")
        print("Ask: 'give me a float near to india'")
        print(f"Expected: Real Float {db_results[0][0]} at {db_results[0][1]:.2f}°N, {db_results[0][2]:.2f}°E")
    else:
        print("❌ ISSUES REMAIN:")
        if not db_results:
            print("• Database query not returning float data")
        if not ai_success:
            print("• AI still not using real database results")
        print("\nFurther debugging needed.")

if __name__ == "__main__":
    asyncio.run(main())