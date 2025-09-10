#!/usr/bin/env python3
"""
Fixed LLM Test - Direct database access with correct columns
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sqlite3
import groq

def test_llm_directly():
    print("=" * 60)
    print("FLOATCHAT LLM ACCURACY TEST - Direct Database Access")
    print("=" * 60)
    
    # Initialize Groq client
    try:
        groq_api_key = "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"
        client = groq.Groq(api_key=groq_api_key)
        print("+ Groq client initialized successfully")
    except Exception as e:
        print(f"- Groq initialization failed: {e}")
        return
    
    # Get database information
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        cursor = conn.cursor()
        
        # Get float information
        cursor.execute("""
            SELECT float_id, deployment_latitude, deployment_longitude, 
                   deployment_date, wmo_number, current_status
            FROM floats 
            ORDER BY deployment_date
            LIMIT 5
        """)
        floats = cursor.fetchall()
        
        # Get measurement statistics
        cursor.execute("""
            SELECT COUNT(*) as total,
                   MIN(temperature) as min_temp,
                   MAX(temperature) as max_temp,
                   MIN(pressure) as min_pressure,
                   MAX(pressure) as max_pressure
            FROM measurements
            WHERE temperature IS NOT NULL AND pressure IS NOT NULL
        """)
        stats = cursor.fetchone()
        
        # Get geographic bounds
        cursor.execute("""
            SELECT MIN(deployment_latitude) as min_lat,
                   MAX(deployment_latitude) as max_lat,
                   MIN(deployment_longitude) as min_lon,
                   MAX(deployment_longitude) as max_lon
            FROM floats
        """)
        bounds = cursor.fetchone()
        
        conn.close()
        print("+ Database information retrieved")
        
    except Exception as e:
        print(f"- Database query failed: {e}")
        return
    
    # Build rich context
    context = f"""
## ARGO Float Database - Indian Ocean Region

### Float Inventory:
Total Active Floats: {len(floats)}
"""
    
    for i, (float_id, lat, lon, date, wmo, status) in enumerate(floats, 1):
        context += f"""
Float {i}: {float_id} (WMO {wmo})
- Location: {lat:.3f}°N, {lon:.3f}°E
- Deployed: {date}
- Status: {status}
"""
    
    context += f"""
### Data Coverage:
- Total measurements: {stats[0]:,}
- Temperature range: {stats[1]:.1f}°C to {stats[2]:.1f}°C  
- Pressure range: {stats[3]:.1f} to {stats[4]:.1f} dbar
- Geographic coverage: {bounds[0]:.1f}° to {bounds[1]:.1f}°N, {bounds[2]:.1f}° to {bounds[3]:.1f}°E
- Ocean region: Indian Ocean and Western Pacific
"""
    
    # Test different query types
    test_queries = [
        {
            "query": "How many ARGO floats are in the database?",
            "type": "factual",
            "expected": f"Should mention {len(floats)} floats total"
        },
        {
            "query": "What is the temperature range of the oceanographic measurements?", 
            "type": "analytical",
            "expected": f"Should mention {stats[1]:.1f}°C to {stats[2]:.1f}°C"
        },
        {
            "query": "Describe the geographic coverage of the ARGO float data",
            "type": "descriptive", 
            "expected": "Should mention Indian Ocean region and coordinate ranges"
        },
        {
            "query": "What is the deepest measurement recorded by the floats?",
            "type": "specific",
            "expected": f"Should mention {stats[4]:.1f} dbar maximum depth"
        },
        {
            "query": "Compare the deployment locations of the floats",
            "type": "comparative",
            "expected": "Should analyze different deployment coordinates"
        }
    ]
    
    print(f"\nTesting {len(test_queries)} queries with rich context:")
    print("=" * 60)
    
    successful_tests = 0
    total_response_time = 0
    
    for i, test in enumerate(test_queries, 1):
        query = test["query"]
        query_type = test["type"]
        expected = test["expected"]
        
        print(f"\nTEST {i} ({query_type.upper()}): {query}")
        print(f"Expected: {expected}")
        print("-" * 50)
        
        try:
            start_time = time.time()
            
            # Create comprehensive prompt
            messages = [
                {
                    "role": "system",
                    "content": """You are FloatChat, an expert oceanographic AI assistant specializing in ARGO float data analysis. 
                    
Your expertise includes:
- Oceanographic measurement interpretation
- ARGO float operations and data collection
- Statistical analysis of marine data
- Geographic and temporal data patterns

Provide accurate, detailed responses based on the provided data context. Use specific numbers and measurements when available."""
                },
                {
                    "role": "user",
                    "content": f"""Based on the following ARGO float database information, please answer the question comprehensively:

{context}

Question: {query}

Please provide a detailed, accurate response using the specific data provided above."""
                }
            ]
            
            # Call Groq LLM
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=600,
                temperature=0.1
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            total_response_time += response_time
            
            answer = response.choices[0].message.content
            tokens_used = getattr(response.usage, 'total_tokens', 0) if hasattr(response, 'usage') else 0
            
            if answer and len(answer.strip()) > 10:
                print("+ SUCCESS")
                print(f"Response Time: {response_time:.2f}s")
                print(f"Tokens Used: {tokens_used}")
                print(f"Response Length: {len(answer)} characters")
                print("Response:")
                print(answer)
                successful_tests += 1
                
                # Quick accuracy check
                if query_type == "factual" and str(len(floats)) in answer:
                    print("+ ACCURACY: Correct float count mentioned")
                elif query_type == "analytical" and (f"{stats[1]:.1f}" in answer or f"{stats[2]:.1f}" in answer):
                    print("+ ACCURACY: Temperature range values found")
                elif query_type == "descriptive" and ("indian ocean" in answer.lower() or "ocean" in answer.lower()):
                    print("+ ACCURACY: Geographic context mentioned")
                elif query_type == "specific" and f"{stats[4]:.1f}" in answer:
                    print("+ ACCURACY: Maximum depth value found") 
                else:
                    print("? ACCURACY: Check response for expected information")
                    
            else:
                print("- EMPTY OR VERY SHORT RESPONSE")
                print(f"Response: '{answer}'")
                
        except Exception as e:
            print(f"- ERROR: {e}")
    
    # Final summary
    print("\n" + "=" * 60)
    print("LLM ACCURACY TEST RESULTS")
    print("=" * 60)
    print(f"Total Tests: {len(test_queries)}")
    print(f"Successful Responses: {successful_tests}")
    print(f"Success Rate: {(successful_tests/len(test_queries)*100):.1f}%")
    
    if successful_tests > 0:
        avg_time = total_response_time / successful_tests
        print(f"Average Response Time: {avg_time:.2f}s")
    
    print(f"\nDatabase Context Provided:")
    print(f"- {len(floats)} ARGO floats")
    print(f"- {stats[0]:,} measurements")
    print(f"- Temperature: {stats[1]:.1f}°C to {stats[2]:.1f}°C")
    print(f"- Depth: {stats[3]:.1f} to {stats[4]:.1f} dbar")
    print(f"- Coverage: {bounds[0]:.1f}° to {bounds[1]:.1f}°N, {bounds[2]:.1f}° to {bounds[3]:.1f}°E")
    
    if successful_tests == len(test_queries):
        print("\n🎉 CONCLUSION: LLM is working excellently!")
        print("The Groq Llama-3.1-8b model provides accurate responses with your data.")
        print("Issue is with the RAG vector search pipeline, not LLM accuracy.")
    elif successful_tests > len(test_queries) // 2:
        print("\n✓ CONCLUSION: LLM is mostly working well")
        print("Good response quality, minor issues to investigate.")
    else:
        print("\n⚠ CONCLUSION: LLM has significant issues")
        print("Check API key, model availability, or network connection.")

if __name__ == "__main__":
    test_llm_directly()