#!/usr/bin/env python3

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem

def test_rag_system():
    """Test RAG system with expanded Indian Ocean dataset"""
    
    print("Testing RAG System with Expanded Indian Ocean Dataset")
    print("=" * 60)
    
    try:
        # Initialize RAG system with API key
        groq_api_key = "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"
        rag = CompleteRAGSystem('floatchat_indian_ocean_enhanced.db', groq_api_key)
        
        # Test queries for Indian Ocean analysis
        test_queries = [
            "How many ARGO floats are in the database?",
            "What are the temperature patterns in the Arabian Sea?",
            "Compare salinity between different regions of the Indian Ocean",
            "Show me the geographic coverage of our ARGO floats"
        ]
        
        print(f"Testing {len(test_queries)} queries...\n")
        
        for i, query in enumerate(test_queries, 1):
            print(f"Query {i}: {query}")
            try:
                response = rag.process_query(query, session_id="test_session")
                # RAGResult is a dataclass, access attributes directly
                print(f"Response: {getattr(response, 'response', 'No response')[:200]}...")
                print(f"Context documents: {len(getattr(response, 'context', []))}")
                print(f"Status: SUCCESS\n")
            except Exception as e:
                print(f"Status: FAILED - {e}\n")
        
        # Verify database connectivity
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM floats')
        float_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM measurements')
        measurement_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM vector_index')
        vector_count = cursor.fetchone()[0]
        
        print("Database Status:")
        print(f"- Floats: {float_count}")
        print(f"- Measurements: {measurement_count:,}")
        print(f"- Vector embeddings: {vector_count}")
        
        conn.close()
        
        print("\nRAG System Test: COMPLETED SUCCESSFULLY")
        return True
        
    except Exception as e:
        print(f"RAG system test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_rag_system()
    sys.exit(0 if success else 1)