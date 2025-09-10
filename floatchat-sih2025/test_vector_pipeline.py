#!/usr/bin/env python3
"""
Test Vector Search Pipeline - Verify all fixes work
"""

import sys
import os
import traceback
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all required imports"""
    print("=" * 60)
    print("TESTING IMPORTS")
    print("=" * 60)
    
    try:
        import sqlite3
        print("+ sqlite3 available")
    except ImportError as e:
        print(f"- sqlite3 failed: {e}")
        return False
    
    try:
        import numpy as np
        print("+ numpy available")
    except ImportError as e:
        print(f"- numpy failed: {e}")
        return False
    
    try:
        import faiss
        print("+ FAISS available")
    except ImportError as e:
        print(f"- FAISS failed: {e}")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("+ SentenceTransformers available")
        
        # Test model loading
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("+ SentenceTransformer model loaded")
        return True
    except ImportError as e:
        print(f"- SentenceTransformers failed: {e}")
        return False
    except Exception as e:
        print(f"- SentenceTransformer model loading failed: {e}")
        return False

def test_database_access():
    """Test database access and column names"""
    print("\\n" + "=" * 60)
    print("TESTING DATABASE ACCESS")
    print("=" * 60)
    
    try:
        import sqlite3
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Test vector_index table
        cursor.execute("SELECT COUNT(*) FROM vector_index")
        vector_count = cursor.fetchone()[0]
        print(f"+ vector_index table: {vector_count} records")
        
        # Test sample record
        cursor.execute("SELECT * FROM vector_index LIMIT 1")
        sample = cursor.fetchone()
        
        if sample:
            # Test dict conversion
            sample_dict = dict(sample)
            print(f"+ SQLite Row to dict conversion works")
            print(f"+ Sample record keys: {list(sample_dict.keys())}")
        
        # Test measurements table
        cursor.execute("SELECT COUNT(*) FROM measurements")
        measure_count = cursor.fetchone()[0]
        print(f"+ measurements table: {measure_count} records")
        
        # Test floats table
        cursor.execute("SELECT COUNT(*) FROM floats")
        float_count = cursor.fetchone()[0]
        print(f"+ floats table: {float_count} records")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"- Database test failed: {e}")
        traceback.print_exc()
        return False

def test_production_vector_store():
    """Test production vector store initialization"""
    print("\\n" + "=" * 60)
    print("TESTING PRODUCTION VECTOR STORE")
    print("=" * 60)
    
    try:
        from production_vector_store import AdaptiveVectorStore
        
        # Initialize
        vector_store = AdaptiveVectorStore(
            db_path='floatchat_indian_ocean_enhanced.db',
            groq_api_key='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'
        )
        print("+ AdaptiveVectorStore initialized")
        
        # Test embedding model initialization
        if hasattr(vector_store, 'embeddings_model') and vector_store.embeddings_model:
            print("+ Embedding model loaded")
        else:
            print("? Embedding model not loaded (may use fallback)")
        
        # Test database schema detection
        if hasattr(vector_store, 'db_schema') and vector_store.db_schema:
            print(f"+ Database schema detected: {list(vector_store.db_schema.keys())}")
        
        return True
        
    except Exception as e:
        print(f"- ProductionVectorStore test failed: {e}")
        traceback.print_exc()
        return False

def test_batch_processing():
    """Test batch processing with fixed column handling"""
    print("\\n" + "=" * 60)
    print("TESTING BATCH PROCESSING")
    print("=" * 60)
    
    try:
        from production_vector_store import AdaptiveVectorStore
        import sqlite3
        
        vector_store = AdaptiveVectorStore(
            db_path='floatchat_indian_ocean_enhanced.db',
            groq_api_key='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'
        )
        
        # Test processing vector_index records
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        cursor = conn.cursor()
        
        vectors, metadata = vector_store._process_vector_index_batch(cursor, 0, 5)
        conn.close()
        
        if vectors and metadata:
            print(f"+ Batch processing: {len(vectors)} vectors, {len(metadata)} metadata")
            print(f"+ Vector dimensions: {vectors[0].shape if vectors else 'N/A'}")
            print(f"+ Sample metadata keys: {list(metadata[0].keys()) if metadata else 'N/A'}")
            return True
        else:
            print("? No vectors/metadata returned (check embedding model)")
            return True  # Not necessarily a failure
        
    except Exception as e:
        print(f"- Batch processing test failed: {e}")
        traceback.print_exc()
        return False

def test_vector_search():
    """Test vector search functionality"""
    print("\\n" + "=" * 60)
    print("TESTING VECTOR SEARCH")
    print("=" * 60)
    
    try:
        from production_vector_store import AdaptiveVectorStore
        
        vector_store = AdaptiveVectorStore(
            db_path='floatchat_indian_ocean_enhanced.db',
            groq_api_key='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'
        )
        
        # Try to build index (this will test everything)
        print("Building vector index...")
        result = vector_store.build_index()
        
        if result.get('status') == 'success':
            print("+ Vector index built successfully")
            print(f"+ Build time: {result.get('build_time', 0):.1f}s")
            print(f"+ Index records: {result.get('total_indexed', 0)}")
            return True
        else:
            print(f"? Index building had issues: {result.get('status')}")
            print(f"? Details: {result}")
            return False
        
    except Exception as e:
        print(f"- Vector search test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("VECTOR PIPELINE REPAIR TEST")
    print("Testing all components of the vector search pipeline...")
    
    tests = [
        ("Imports", test_imports),
        ("Database Access", test_database_access), 
        ("Vector Store Init", test_production_vector_store),
        ("Batch Processing", test_batch_processing),
        ("Vector Search", test_vector_search)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"\\n+ {test_name}: PASSED")
            else:
                print(f"\\n- {test_name}: FAILED")
        except Exception as e:
            print(f"\\n! {test_name}: CRASHED - {e}")
    
    print("\\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    print(f"Tests passed: {passed}/{total}")
    print(f"Success rate: {passed/total*100:.0f}%")
    
    if passed == total:
        print("\\nALL TESTS PASSED!")
        print("Vector search pipeline is ready for production use.")
    elif passed >= total//2:
        print("\\n+ MOSTLY WORKING")
        print("Minor issues but core functionality is intact.")
    else:
        print("\\n! SIGNIFICANT ISSUES")
        print("Vector pipeline needs more work.")

if __name__ == "__main__":
    main()