#!/usr/bin/env python3
"""
Simple Vector Store Test - Check if embeddings work
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Direct import test
try:
    from sentence_transformers import SentenceTransformer
    print("✓ SentenceTransformers imported successfully")
    
    # Test model loading
    model = SentenceTransformer('all-MiniLM-L6-v2')
    print("✓ Embedding model loaded successfully")
    
    # Test embedding
    query = "ARGO float temperature"
    embedding = model.encode([query])
    print(f"✓ Generated embedding: {embedding.shape}")
    
except Exception as e:
    print(f"✗ SentenceTransformers error: {e}")

# Test database connection
try:
    import sqlite3
    conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM vector_index")
    vector_count = cursor.fetchone()[0]
    print(f"✓ Database has {vector_count} vector embeddings")
    
    cursor.execute("SELECT content_text FROM vector_index LIMIT 1")
    sample = cursor.fetchone()
    if sample:
        print(f"✓ Sample content: {sample[0][:100]}...")
    
    conn.close()
    
except Exception as e:
    print(f"✗ Database error: {e}")

# Test vector store initialization
try:
    from production_vector_store import AdaptiveVectorStore
    
    # Clear any cached state
    groq_api_key = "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"
    store = AdaptiveVectorStore('floatchat_indian_ocean_enhanced.db', groq_api_key)
    
    # Force build index
    result = store.build_index(force_rebuild=True)
    print(f"✓ Index build result: {result['status']}")
    print(f"✓ Indexed vectors: {result.get('indexed_vectors', 0)}")
    
    # Test search
    search_results = store.semantic_search("ARGO float", k=3)
    print(f"✓ Search returned {len(search_results)} results")
    
    if search_results:
        print("✓ First result:")
        result = search_results[0]
        print(f"  - Similarity: {result.get('similarity', 'N/A')}")
        print(f"  - Relevance: {result.get('relevance_score', 'N/A')}")
        print(f"  - Content: {result.get('content_text', 'N/A')[:100]}...")
    
except Exception as e:
    print(f"✗ Vector store error: {e}")
    import traceback
    traceback.print_exc()

print("\nTest completed!")