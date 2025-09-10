#!/usr/bin/env python3
"""
My LLM Test - Simple test script for FloatChat accuracy
Run this in VS Code to test the enhanced RAG system
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem

def main():
    print("=" * 60)
    print("FLOATCHAT LLM ACCURACY TEST")
    print("=" * 60)
    print("Enhanced RAG System with Relevance Scoring")
    print("Database: 17 floats, 3,130 profiles, 1.4M+ measurements")
    print("=" * 60)
    
    # Initialize RAG system
    try:
        groq_api_key = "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"
        rag = CompleteRAGSystem('floatchat_indian_ocean_enhanced.db', groq_api_key)
        print("✓ RAG System initialized successfully")
    except Exception as e:
        print(f"✗ Error initializing RAG system: {e}")
        return
    
    # Test queries to evaluate LLM accuracy
    test_queries = [
        "How many ARGO floats are in the database?",
        "What is the temperature range in the Arabian Sea region?",
        "Describe the geographic coverage of the ARGO float data",
        "What is the deepest measurement recorded?",
        "Compare salinity levels between different ocean regions",
        "Show me temperature patterns over time",
        "Which float has collected the most data?",
        "What are the coordinates of the northernmost float?"
    ]
    
    print(f"\nTesting {len(test_queries)} queries...")
    print("=" * 60)
    
    successful_queries = 0
    total_response_time = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 TEST {i}: {query}")
        print("-" * 40)
        
        try:
            start_time = time.time()
            
            # Process query with enhanced RAG system
            result = rag.process_query(query, session_id=f"test_{i}")
            
            end_time = time.time()
            response_time = end_time - start_time
            total_response_time += response_time
            
            # Extract results
            response = getattr(result, 'response', 'No response generated')
            sources = getattr(result, 'sources', [])
            confidence = getattr(result, 'confidence', 0.0)
            
            if response and response != 'No response generated':
                print(f"✓ SUCCESS")
                print(f"Response Time: {response_time:.2f}s")
                print(f"Confidence: {confidence:.2f}")
                print(f"Sources Used: {len(sources)}")
                print(f"Response: {response[:200]}{'...' if len(response) > 200 else ''}")
                
                # Show top sources
                if sources:
                    print("Top Sources:")
                    for j, source in enumerate(sources[:3], 1):
                        relevance = source.get('relevance_score', 0)
                        float_id = source.get('float_id', 'Unknown')
                        location = source.get('location', 'Unknown')
                        print(f"  {j}. Float {float_id} at {location} (relevance: {relevance:.3f})")
                
                successful_queries += 1
            else:
                print(f"✗ NO RESPONSE")
                print(f"Sources Found: {len(sources)}")
        
        except Exception as e:
            print(f"✗ ERROR: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Total Queries: {len(test_queries)}")
    print(f"Successful Responses: {successful_queries}")
    print(f"Success Rate: {(successful_queries/len(test_queries)*100):.1f}%")
    
    if successful_queries > 0:
        avg_response_time = total_response_time / successful_queries
        print(f"Average Response Time: {avg_response_time:.2f}s")
    
    print("=" * 60)
    print("Test complete! You can modify queries above to test specific cases.")

if __name__ == "__main__":
    main()