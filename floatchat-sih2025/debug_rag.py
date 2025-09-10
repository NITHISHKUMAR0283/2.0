#!/usr/bin/env python3
"""
Debug RAG Pipeline - Find where the issue is
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem
from production_vector_store import AdaptiveVectorStore

def debug_rag():
    print("DEBUGGING RAG PIPELINE")
    print("=" * 50)
    
    groq_api_key = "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"
    db_path = 'floatchat_indian_ocean_enhanced.db'
    query = "How many ARGO floats are in the database?"
    
    print("1. Testing Vector Store directly:")
    try:
        vector_store = AdaptiveVectorStore(db_path, groq_api_key)
        results = vector_store.semantic_search(query, k=5)
        print(f"   Vector search returned: {len(results)} results")
        
        if results:
            print("   Sample result:")
            result = results[0]
            print(f"   - Similarity: {result.get('similarity', 'N/A')}")
            print(f"   - Relevance: {result.get('relevance_score', 'N/A')}")
            print(f"   - Content: {result.get('content_text', 'N/A')[:100]}...")
        else:
            print("   NO RESULTS from vector search!")
            
    except Exception as e:
        print(f"   Vector store error: {e}")
    
    print("\n2. Testing RAG System:")
    try:
        rag = CompleteRAGSystem(db_path, groq_api_key)
        
        # Test the retrieval part only
        print("   Testing query processing...")
        query_context = rag._create_query_context(query, "debug_session")
        print(f"   Query context created: {query_context.query_type}")
        
        print("   Testing document retrieval...")
        retrieved_docs = rag._comprehensive_retrieval(query_context)
        print(f"   Retrieved {len(retrieved_docs)} documents")
        
        if retrieved_docs:
            print("   Sample retrieved doc:")
            doc = retrieved_docs[0]
            print(f"   - Similarity: {doc.get('similarity', 'N/A')}")
            print(f"   - Final Score: {doc.get('final_score', 'N/A')}")
            print(f"   - Static Relevance: {doc.get('static_relevance_score', 'N/A')}")
        
        print("   Testing full query processing...")
        result = rag.process_query(query, session_id="debug")
        
        response = getattr(result, 'response', None)
        sources = getattr(result, 'sources', [])
        
        print(f"   Final response: {response is not None}")
        print(f"   Response length: {len(response) if response else 0}")
        print(f"   Sources count: {len(sources)}")
        
        if response:
            print(f"   Response preview: {response[:100]}...")
        
    except Exception as e:
        print(f"   RAG system error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_rag()