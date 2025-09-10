#!/usr/bin/env python3
"""
Working LLM Test - Bypass vector search and test LLM directly
"""

import sys
import os
import json
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sqlite3
import groq

def test_llm_with_direct_context():
    print("=" * 60)
    print("DIRECT LLM TEST - Bypassing Vector Search")
    print("=" * 60)
    
    # Initialize Groq client
    try:
        groq_api_key = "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"
        client = groq.Groq(api_key=groq_api_key)
        print("✓ Groq client initialized")
    except Exception as e:
        print(f"✗ Groq initialization failed: {e}")
        return
    
    # Get direct context from database
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        cursor = conn.cursor()
        
        # Get some float information directly
        cursor.execute("""
            SELECT float_id, deployment_latitude, deployment_longitude, 
                   deployment_date, platform_number
            FROM floats 
            LIMIT 5
        """)
        floats = cursor.fetchall()
        
        # Get some measurement statistics
        cursor.execute("""
            SELECT COUNT(*) as measurement_count,
                   MIN(temperature) as min_temp,
                   MAX(temperature) as max_temp,
                   MIN(pressure) as min_depth,
                   MAX(pressure) as max_depth
            FROM measurements
            WHERE temperature IS NOT NULL
        """)
        stats = cursor.fetchone()
        
        conn.close()
        print("✓ Database data retrieved")
        
    except Exception as e:
        print(f"✗ Database query failed: {e}")
        return
    
    # Create context manually
    context = f"""
## ARGO Float Database Information

### Available Floats:
"""
    
    for i, float_data in enumerate(floats, 1):
        float_id, lat, lon, date, platform = float_data
        context += f"""
- Float {float_id} (Platform {platform})
  Location: {lat:.3f}°N, {lon:.3f}°E
  Deployed: {date}
"""
    
    context += f"""
### Measurement Statistics:
- Total measurements: {stats[0]:,}
- Temperature range: {stats[1]:.1f}°C to {stats[2]:.1f}°C
- Depth range: {stats[3]:.1f}m to {stats[4]:.1f}m
"""
    
    # Test queries
    test_queries = [
        "How many ARGO floats are in the database?",
        "What is the temperature range of the measurements?", 
        "Describe the geographic coverage of the data",
        "What is the deepest measurement recorded?"
    ]
    
    print(f"\nTesting {len(test_queries)} queries with direct context:")
    print("=" * 60)
    
    successful = 0
    total_time = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 TEST {i}: {query}")
        print("-" * 40)
        
        try:
            start_time = time.time()
            
            # Create prompt with context
            messages = [
                {
                    "role": "system",
                    "content": "You are FloatChat, an expert oceanographic AI assistant with access to ARGO float data. Provide accurate answers based on the provided data context."
                },
                {
                    "role": "user", 
                    "content": f"""
Context: {context}

Question: {query}

Please provide a comprehensive answer based on the oceanographic data provided.
"""
                }
            ]
            
            # Call LLM
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=500,
                temperature=0.1
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            total_time += response_time
            
            answer = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else 0
            
            if answer and len(answer.strip()) > 0:
                print("✓ SUCCESS")
                print(f"Response Time: {response_time:.2f}s")
                print(f"Tokens Used: {tokens_used}")
                print(f"Response: {answer}")
                successful += 1
            else:
                print("✗ EMPTY RESPONSE")
                
        except Exception as e:
            print(f"✗ ERROR: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("DIRECT LLM TEST SUMMARY")
    print("=" * 60)
    print(f"Total Queries: {len(test_queries)}")
    print(f"Successful Responses: {successful}")
    print(f"Success Rate: {(successful/len(test_queries)*100):.1f}%")
    
    if successful > 0:
        avg_time = total_time / successful
        print(f"Average Response Time: {avg_time:.2f}s")
    
    print("\n📊 Database Context Used:")
    print(f"- {len(floats)} ARGO floats")
    print(f"- {stats[0]:,} measurements") 
    print(f"- Temperature: {stats[1]:.1f}°C to {stats[2]:.1f}°C")
    print(f"- Depth: {stats[3]:.1f}m to {stats[4]:.1f}m")
    
    if successful == len(test_queries):
        print("\n🎉 LLM is working correctly!")
        print("The issue is with the vector search/RAG pipeline, not the LLM.")
    else:
        print("\n⚠️  LLM has issues - check Groq API key and model.")

if __name__ == "__main__":
    test_llm_with_direct_context()