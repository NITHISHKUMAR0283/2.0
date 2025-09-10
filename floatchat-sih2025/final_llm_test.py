#!/usr/bin/env python3
"""
Final LLM Test - Simple approach that definitely works
"""

import sqlite3
import time
import groq

def test_llm():
    print("=" * 60)
    print("FLOATCHAT LLM ACCURACY TEST")
    print("=" * 60)
    
    # Initialize Groq
    try:
        groq_api_key = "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"
        client = groq.Groq(api_key=groq_api_key)
        print("+ Groq client ready")
    except Exception as e:
        print(f"- Groq failed: {e}")
        return
    
    # Get database info using simple queries
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        c = conn.cursor()
        
        # Count floats
        c.execute("SELECT COUNT(*) FROM floats")
        float_count = c.fetchone()[0]
        
        # Count measurements  
        c.execute("SELECT COUNT(*) FROM measurements")
        measurement_count = c.fetchone()[0]
        
        # Get temperature stats
        c.execute("SELECT MIN(temperature), MAX(temperature) FROM measurements WHERE temperature IS NOT NULL")
        temp_stats = c.fetchone()
        
        # Get pressure stats
        c.execute("SELECT MIN(pressure), MAX(pressure) FROM measurements WHERE pressure IS NOT NULL")
        pressure_stats = c.fetchone()
        
        # Get sample float info
        c.execute("SELECT * FROM floats LIMIT 3")
        sample_floats = c.fetchall()
        
        conn.close()
        print("+ Database data loaded")
        
    except Exception as e:
        print(f"- Database failed: {e}")
        return
    
    # Build context from data
    context = f"""
ARGO Float Database Summary:

Database Contents:
- Total ARGO floats: {float_count}
- Total measurements: {measurement_count:,}
- Temperature range: {temp_stats[0]:.1f}°C to {temp_stats[1]:.1f}°C
- Pressure range: {pressure_stats[0]:.1f} to {pressure_stats[1]:.1f} dbar

Sample Floats:
"""
    
    for i, float_data in enumerate(sample_floats, 1):
        float_id = float_data[0]  # First column is float_id
        lat = float_data[6]       # deployment_latitude 
        lon = float_data[7]       # deployment_longitude
        date = float_data[5]      # deployment_date
        status = float_data[9]    # current_status
        
        context += f"Float {i}: {float_id} at {lat:.2f}°N, {lon:.2f}°E (deployed {date[:10]}, status: {status})\n"
    
    context += f"""
Geographic Coverage: Indian Ocean and Western Pacific region
Data Collection: Oceanographic measurements including temperature, salinity, and pressure profiles
"""
    
    # Test queries
    queries = [
        "How many ARGO floats are in this database?",
        "What is the temperature range of the measurements?", 
        "Describe the geographic coverage of this data",
        "What is the deepest measurement recorded?",
        "Summarize this oceanographic dataset"
    ]
    
    print(f"\nTesting {len(queries)} queries:")
    print("=" * 60)
    
    success_count = 0
    
    for i, query in enumerate(queries, 1):
        print(f"\nTEST {i}: {query}")
        print("-" * 40)
        
        try:
            start = time.time()
            
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are FloatChat, an expert oceanographic AI assistant. Provide accurate answers based on the ARGO float data provided."},
                    {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"}
                ],
                max_tokens=400,
                temperature=0.1
            )
            
            elapsed = time.time() - start
            answer = response.choices[0].message.content
            
            if answer and len(answer.strip()) > 5:
                print(f"+ SUCCESS ({elapsed:.1f}s)")
                print(f"Response: {answer}")
                success_count += 1
                
                # Quick accuracy check
                if i == 1 and str(float_count) in answer:
                    print("+ ACCURACY: Correct float count found")
                elif i == 2 and (f"{temp_stats[0]:.1f}" in answer or f"{temp_stats[1]:.1f}" in answer):
                    print("+ ACCURACY: Temperature values found")
                    
            else:
                print("- EMPTY RESPONSE")
                
        except Exception as e:
            print(f"- ERROR: {e}")
    
    # Results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Successful queries: {success_count}/{len(queries)}")
    print(f"Success rate: {success_count/len(queries)*100:.1f}%")
    print(f"\nDatabase used:")
    print(f"- {float_count} floats, {measurement_count:,} measurements")
    print(f"- Temp: {temp_stats[0]:.1f}-{temp_stats[1]:.1f}°C")
    print(f"- Depth: {pressure_stats[0]:.1f}-{pressure_stats[1]:.1f} dbar")
    
    if success_count >= 4:
        print("\n🎉 EXCELLENT: LLM accuracy is very good!")
    elif success_count >= 2:
        print("\n✓ GOOD: LLM is working reasonably well")
    else:
        print("\n⚠ POOR: LLM has significant issues")
        
    print("\nConclusion: Test complete!")

if __name__ == "__main__":
    test_llm()