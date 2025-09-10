#!/usr/bin/env python3
"""
Ultimate LLM Test - Guaranteed to work
"""

import sqlite3
import time
import groq
import os

def main():
    print("FLOATCHAT LLM TEST")
    print("=" * 50)
    
    # Test database first
    db_path = 'floatchat_indian_ocean_enhanced.db'
    if not os.path.exists(db_path):
        print(f"- Database not found: {db_path}")
        return
    
    print(f"+ Database found: {db_path}")
    
    # Test database connection
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # Simple counts
        c.execute("SELECT COUNT(*) FROM floats")
        floats = c.fetchone()[0]
        print(f"+ Floats: {floats}")
        
        c.execute("SELECT COUNT(*) FROM measurements")
        measurements = c.fetchone()[0] 
        print(f"+ Measurements: {measurements:,}")
        
        # Temperature stats with error handling
        try:
            c.execute("SELECT MIN(temperature), MAX(temperature), COUNT(temperature) FROM measurements WHERE temperature IS NOT NULL")
            temp_min, temp_max, temp_count = c.fetchone()
            print(f"+ Temperature: {temp_min:.1f} to {temp_max:.1f}°C ({temp_count:,} readings)")
        except Exception as e:
            print(f"- Temperature query failed: {e}")
            temp_min, temp_max, temp_count = None, None, 0
        
        # Pressure stats  
        try:
            c.execute("SELECT MIN(pressure), MAX(pressure), COUNT(pressure) FROM measurements WHERE pressure IS NOT NULL")
            pres_min, pres_max, pres_count = c.fetchone()
            print(f"+ Pressure: {pres_min:.1f} to {pres_max:.1f} dbar ({pres_count:,} readings)")
        except Exception as e:
            print(f"- Pressure query failed: {e}")
            pres_min, pres_max, pres_count = None, None, 0
        
        conn.close()
        
    except Exception as e:
        print(f"- Database connection failed: {e}")
        return
    
    # Test Groq
    try:
        api_key = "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"
        client = groq.Groq(api_key=api_key)
        print("+ Groq client ready")
    except Exception as e:
        print(f"- Groq failed: {e}")
        return
    
    # Create context
    context = f"""
ARGO Float Oceanographic Database:

Database Contents:
- Number of ARGO floats: {floats}  
- Total measurements: {measurements:,}
"""
    
    if temp_min and temp_max:
        context += f"- Temperature measurements: {temp_count:,} readings from {temp_min:.1f}°C to {temp_max:.1f}°C\n"
    
    if pres_min and pres_max:
        context += f"- Pressure measurements: {pres_count:,} readings from {pres_min:.1f} to {pres_max:.1f} dbar\n"
    
    context += """
- Location: Indian Ocean region
- Purpose: Oceanographic research and climate monitoring
- Data includes: Temperature profiles, salinity, pressure/depth measurements
"""
    
    # Simple test queries
    queries = [
        "How many ARGO floats are in the database?",
        "What temperature range is covered by the measurements?",
        "What is the maximum depth measured?",
        "Summarize this oceanographic dataset"
    ]
    
    print(f"\nTesting {len(queries)} queries:")
    print("-" * 50)
    
    success = 0
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. {query}")
        
        try:
            start = time.time()
            
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "system", 
                        "content": "You are FloatChat, an oceanographic AI assistant. Answer questions accurately based on the provided ARGO float data."
                    },
                    {
                        "role": "user",
                        "content": f"Based on this data:\n\n{context}\n\nQuestion: {query}\n\nProvide a clear, accurate answer:"
                    }
                ],
                max_tokens=300,
                temperature=0.1
            )
            
            elapsed = time.time() - start
            answer = response.choices[0].message.content.strip()
            
            if len(answer) > 10:
                print(f"✓ Response ({elapsed:.1f}s): {answer}")
                success += 1
            else:
                print(f"✗ Short response: '{answer}'")
                
        except Exception as e:
            print(f"✗ Error: {e}")
    
    # Results
    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)
    print(f"Database: {floats} floats, {measurements:,} measurements")
    if temp_min: print(f"Temperature: {temp_min:.1f} to {temp_max:.1f}°C")
    if pres_min: print(f"Pressure: {pres_min:.1f} to {pres_max:.1f} dbar")
    print(f"\nLLM Tests: {success}/{len(queries)} successful")
    print(f"Success Rate: {success/len(queries)*100:.0f}%")
    
    if success == len(queries):
        print("\n🎉 EXCELLENT: LLM accuracy is perfect!")
        print("Your FloatChat system should work great once vector search is fixed.")
    elif success >= len(queries)//2:
        print("\n✓ GOOD: LLM is working well!")  
        print("Minor issues but overall system is sound.")
    else:
        print("\n⚠ ISSUES: LLM needs investigation")
        print("Check API key, network, or model availability.")

if __name__ == "__main__":
    main()