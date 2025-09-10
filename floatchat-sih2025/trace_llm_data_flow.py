#!/usr/bin/env python3
"""
Trace exactly what data flows from FAISS/SQLite to the LLM
Shows what the LLM actually sees vs what's stored in the database
"""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_rag_system import CompleteRAGSystem
from production_vector_store import AdaptiveVectorStore

def trace_data_flow():
    """Trace the complete data flow from database to LLM"""
    
    print("TRACING DATA FLOW: Database -> FAISS -> LLM")
    print("=" * 60)
    
    # Initialize components
    groq_api_key = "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"
    db_path = 'floatchat_indian_ocean_enhanced.db'
    
    print("1.   WHAT'S IN THE SQLite DATABASE:")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Sample database content
    cursor.execute("""
        SELECT content_text, relevance_score, source_type 
        FROM vector_index 
        WHERE source_type = 'FLOAT' 
        LIMIT 1
    """)
    db_sample = cursor.fetchone()
    
    print("   Sample database record:")
    print(f"   Content: {db_sample[0][:100]}...")
    print(f"   Relevance: {db_sample[1]}")
    print(f"   Type: {db_sample[2]}")
    
    conn.close()
    
    print("\n2.   WHAT FAISS RETRIEVES:")
    
    # Initialize vector store (this uses FAISS)
    vector_store = AdaptiveVectorStore(db_path, groq_api_key)
    
    # Perform vector search
    query = "temperature data ARGO float"
    search_results = vector_store.semantic_search(query, k=2)
    
    print(f"   Query: '{query}'")
    print(f"   FAISS returned {len(search_results)} results:")
    
    for i, result in enumerate(search_results, 1):
        print(f"   Result {i}:")
        print(f"     - Similarity: {result.get('similarity', 'N/A'):.3f}")
        print(f"     - Static Relevance: {result.get('relevance_score', 'N/A')}")
        print(f"     - Source Type: {result.get('source_type', 'N/A')}")
        print(f"     - Content: {result.get('content_text', 'N/A')[:80]}...")
    
    print("\n3.   WHAT THE LLM ACTUALLY RECEIVES:")
    
    # Initialize complete RAG system
    rag = CompleteRAGSystem(db_path, groq_api_key)
    
    # Mock the context building process (without actually calling Groq)
    class MockRAG:
        def __init__(self, rag_system):
            self.rag = rag_system
        
        def build_llm_context(self, query, retrieved_docs):
            """Build the exact context that would be sent to the LLM"""
            context_sections = []
            
            # Add retrieved documents (same as in complete_rag_system.py)
            if retrieved_docs:
                context_sections.append("## Retrieved Oceanographic Data:")
                for i, doc in enumerate(retrieved_docs[:3], 1):  # Show top 3
                    context_sections.append(f"""
Document {i} (Relevance: {doc.get('similarity', 0):.3f}):
- Float ID: {doc.get('platform_number', 'Unknown')}
- Location: {doc.get('latitude', 0):.3f}°N, {doc.get('longitude', 0):.3f}°E  
- Date: {doc.get('date', 'Unknown')}
- Temperature: {doc.get('temp', 'N/A')}°C
- Salinity: {doc.get('psal', 'N/A')} PSU
- Content: {doc.get('content_text', 'N/A')[:100]}...
                    """.strip())
            
            context = "\n".join(context_sections)
            
            user_prompt = f"""
Context: {context}

Question: {query}

Please provide a comprehensive answer based on the oceanographic data provided.
"""
            return user_prompt
    
    mock_rag = MockRAG(rag)
    llm_prompt = mock_rag.build_llm_context(query, search_results)
    
    print("   LLM receives this prompt:")
    print(f"   Prompt length: {len(llm_prompt)} characters")
    print("   Prompt content:")
    print(llm_prompt)
    
    print("\n4.   SUMMARY - WHAT DOES THE LLM ACTUALLY USE?")
    print("   X LLM does NOT directly access SQLite database")
    print("   X LLM does NOT directly access FAISS index")
    print("   + LLM receives PROCESSED TEXT extracted from database via FAISS search")
    print("   + LLM gets metadata: float IDs, locations, temperatures, etc.")
    print("   + LLM gets relevance scores for context ranking")
    print("   + LLM gets original content text from vector_index table")
    
    print("\n  CONCLUSION:")
    print("   1. SQLite stores the original data + embeddings + relevance scores")
    print("   2. FAISS enables fast similarity search on embeddings") 
    print("   3. Search results are converted to TEXT prompt for LLM")
    print("   4. LLM processes ONLY the text prompt - never sees raw database/FAISS")
    print("   5. LLM generates response based on provided oceanographic text data")

if __name__ == "__main__":
    trace_data_flow()