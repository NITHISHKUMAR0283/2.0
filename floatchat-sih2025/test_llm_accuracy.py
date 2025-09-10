#!/usr/bin/env python3
"""
Direct LLM Accuracy Test - Command Line Interface
Test the FloatChat RAG system with real queries to check LLM response quality
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem

def test_llm_accuracy():
    """Interactive LLM accuracy testing"""
    
    print("=" * 60)
    print("FLOATCHAT LLM ACCURACY TEST")
    print("=" * 60)
    print("Testing enhanced RAG system with real ARGO oceanographic data")
    print("Database: 17 floats, 3,130 profiles, 1.4M+ measurements")
    print("AI Model: Groq Llama-3.1-70b with enhanced relevance scoring")
    print("=" * 60)
    
    # Initialize RAG system
    try:
        groq_api_key = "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"
        rag = CompleteRAGSystem('floatchat_indian_ocean_enhanced.db', groq_api_key)
        print("✓ RAG System initialized successfully")
        print("✓ Vector store loaded with enhanced relevance scoring")
        print("✓ Groq API connected")
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return
    
    # Test queries for accuracy evaluation
    test_queries = [
        {
            "query": "How many ARGO floats are in the database?",
            "type": "factual",
            "expected": "Should mention 17 floats",
        },
        {
            "query": "What is the geographic coverage of the ARGO float data?",
            "type": "overview", 
            "expected": "Should mention Indian Ocean region, coordinates, lat/lon ranges",
        },
        {
            "query": "Show me temperature patterns in the Arabian Sea region",
            "type": "analytical",
            "expected": "Should provide temperature analysis with specific measurements",
        },
        {
            "query": "Compare salinity measurements between different ocean regions",
            "type": "comparative",
            "expected": "Should compare salinity values from different locations",
        },
        {
            "query": "What is the deepest measurement recorded by the ARGO floats?",
            "type": "specific",
            "expected": "Should provide specific depth value from pressure measurements",
        }
    ]
    
    print(f"\n🔍 RUNNING {len(test_queries)} ACCURACY TESTS:")
    print("=" * 60)
    
    results = []
    
    for i, test in enumerate(test_queries, 1):
        print(f"\nTEST {i}: {test['type'].upper()} QUERY")
        print(f"Query: {test['query']}")
        print(f"Expected: {test['expected']}")
        print("-" * 40)
        
        try:
            start_time = time.time()
            
            # Process query with RAG system
            result = rag.process_query(test['query'], session_id=f"accuracy_test_{i}")
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Extract response details
            response = getattr(result, 'response', 'No response generated')
            sources = getattr(result, 'sources', [])
            confidence = getattr(result, 'confidence', 0.0)
            
            print(f"Response ({response_time:.2f}s, confidence: {confidence:.2f}):")
            print(response)
            
            if sources:
                print(f"\nSources Used ({len(sources)}):")
                for j, source in enumerate(sources[:3], 1):
                    relevance = source.get('relevance_score', 0)
                    float_id = source.get('float_id', 'Unknown')
                    location = source.get('location', 'Unknown')
                    print(f"  {j}. Float {float_id} at {location} (relevance: {relevance:.3f})")
            
            # Store results for summary
            results.append({
                'query': test['query'],
                'type': test['type'],
                'response': response,
                'sources_count': len(sources),
                'confidence': confidence,
                'response_time': response_time,
                'success': True
            })
            
        except Exception as e:
            print(f"✗ FAILED: {e}")
            results.append({
                'query': test['query'],
                'type': test['type'],
                'response': f"Error: {e}",
                'sources_count': 0,
                'confidence': 0.0,
                'response_time': 0,
                'success': False
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("ACCURACY TEST SUMMARY")
    print("=" * 60)
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"Total Tests: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        avg_confidence = sum(r['confidence'] for r in successful) / len(successful)
        avg_response_time = sum(r['response_time'] for r in successful) / len(successful)
        avg_sources = sum(r['sources_count'] for r in successful) / len(successful)
        
        print(f"Average Confidence: {avg_confidence:.2f}")
        print(f"Average Response Time: {avg_response_time:.2f}s")
        print(f"Average Sources Used: {avg_sources:.1f}")
    
    # Interactive mode
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE - Test your own queries!")
    print("Type 'quit' to exit")
    print("=" * 60)
    
    session_counter = len(test_queries) + 1
    
    while True:
        try:
            user_query = input("\nYour query: ").strip()
            
            if user_query.lower() in ['quit', 'exit', 'q']:
                break
                
            if not user_query:
                continue
            
            print("Processing...")
            start_time = time.time()
            
            result = rag.process_query(user_query, session_id=f"interactive_{session_counter}")
            
            end_time = time.time()
            response_time = end_time - start_time
            
            response = getattr(result, 'response', 'No response generated')
            sources = getattr(result, 'sources', [])
            confidence = getattr(result, 'confidence', 0.0)
            
            print(f"\nFloatChat Response ({response_time:.2f}s, confidence: {confidence:.2f}):")
            print(response)
            
            if sources:
                print(f"\nSources ({len(sources)}):")
                for j, source in enumerate(sources[:3], 1):
                    relevance = source.get('relevance_score', 0)
                    float_id = source.get('float_id', 'Unknown') 
                    location = source.get('location', 'Unknown')
                    print(f"  {j}. Float {float_id} at {location} (relevance: {relevance:.3f})")
            
            session_counter += 1
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error processing query: {e}")
    
    print("\nThank you for testing FloatChat LLM accuracy!")

if __name__ == "__main__":
    test_llm_accuracy()