#!/usr/bin/env python3
"""
Simple LLM Accuracy Test for FloatChat
Direct command-line testing of the enhanced RAG system
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem

def main():
    print("FLOATCHAT LLM ACCURACY TEST")
    print("=" * 50)
    
    # Initialize system
    try:
        groq_api_key = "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"
        rag = CompleteRAGSystem('floatchat_indian_ocean_enhanced.db', groq_api_key)
        print("+ RAG System initialized successfully")
        print("+ Enhanced relevance scoring active")
        print("+ Database: 17 floats, 3,130 profiles, 1.4M+ measurements")
    except Exception as e:
        print(f"- Initialization failed: {e}")
        return
    
    # Quick test queries
    test_queries = [
        "How many ARGO floats are in the database?",
        "What is the temperature range of the measurements?",
        "Describe the geographic coverage of the data"
    ]
    
    print(f"\nRunning {len(test_queries)} quick tests:")
    print("-" * 50)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}: {query}")
        
        try:
            start_time = time.time()
            result = rag.process_query(query, session_id=f"test_{i}")
            response_time = time.time() - start_time
            
            response = getattr(result, 'response', 'No response')
            sources = getattr(result, 'sources', [])
            confidence = getattr(result, 'confidence', 0.0)
            
            print(f"Response ({response_time:.1f}s, confidence: {confidence:.2f}):")
            print(response[:300] + "..." if len(response) > 300 else response)
            print(f"Sources used: {len(sources)}")
            
        except Exception as e:
            print(f"Error: {e}")
    
    # Interactive mode
    print("\n" + "=" * 50)
    print("INTERACTIVE MODE")
    print("Type your questions below (or 'quit' to exit)")
    print("=" * 50)
    
    session_id = 4
    while True:
        try:
            query = input("\nYour question: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q', '']:
                break
            
            print("Processing...")
            start_time = time.time()
            
            result = rag.process_query(query, session_id=f"interactive_{session_id}")
            response_time = time.time() - start_time
            
            response = getattr(result, 'response', 'No response')
            sources = getattr(result, 'sources', [])
            confidence = getattr(result, 'confidence', 0.0)
            
            print(f"\nFloatChat ({response_time:.1f}s, confidence: {confidence:.2f}):")
            print(response)
            
            if sources:
                print(f"\nSources ({len(sources)}):")
                for j, source in enumerate(sources[:3], 1):
                    relevance = source.get('relevance_score', 0)
                    float_id = source.get('float_id', 'Unknown')
                    print(f"  {j}. Float {float_id} (relevance: {relevance:.3f})")
            
            session_id += 1
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("Test completed!")

if __name__ == "__main__":
    main()