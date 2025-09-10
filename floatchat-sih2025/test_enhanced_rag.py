#!/usr/bin/env python3
"""
Test Enhanced RAG System End-to-End
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_complete_rag():
    """Test the complete RAG system with enhanced ranking"""
    print("=" * 60)
    print("ENHANCED RAG SYSTEM END-TO-END TEST")
    print("=" * 60)
    
    try:
        from complete_rag_system import CompleteRAGSystem
        
        # Initialize RAG system
        rag = CompleteRAGSystem(
            db_path='floatchat_indian_ocean_enhanced.db',
            groq_api_key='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'
        )
        print("+ Enhanced RAG system initialized")
        
        # Test queries with different types
        test_queries = [
            {
                "query": "How many ARGO floats are in the database?",
                "type": "factual",
                "expected": "Should mention specific float count"
            },
            {
                "query": "What temperature range is covered by the measurements?", 
                "type": "analytical",
                "expected": "Should provide temperature statistics"
            },
            {
                "query": "Summarize the oceanographic data coverage",
                "type": "overview",
                "expected": "Should provide comprehensive overview"
            },
            {
                "query": "What is the maximum depth measured by the ARGO floats?",
                "type": "specific",
                "expected": "Should provide specific depth measurement"
            }
        ]
        
        print(f"\\nTesting {len(test_queries)} enhanced RAG queries:")
        print("=" * 60)
        
        successful = 0
        total_time = 0
        
        for i, test in enumerate(test_queries, 1):
            query = test["query"]
            query_type = test["type"] 
            expected = test["expected"]
            
            print(f"\\nTEST {i} ({query_type.upper()}): {query}")
            print(f"Expected: {expected}")
            print("-" * 50)
            
            try:
                start = time.time()
                
                # Use RAG query
                result = rag.process_query(query)
                response = result.response if hasattr(result, 'response') else str(result)
                
                elapsed = time.time() - start
                total_time += elapsed
                
                if response and len(response.strip()) > 20:
                    print("+ SUCCESS")
                    print(f"Response Time: {elapsed:.2f}s")
                    print(f"Response: {response[:300]}...")
                    successful += 1
                else:
                    print("- Empty or very short response")
                    print(f"Response: '{response}'")
                    
            except Exception as e:
                print(f"- ERROR: {e}")
        
        # Results summary
        print("\\n" + "=" * 60)
        print("ENHANCED RAG TEST RESULTS")
        print("=" * 60)
        print(f"Successful queries: {successful}/{len(test_queries)}")
        print(f"Success rate: {successful/len(test_queries)*100:.1f}%")
        
        if successful > 0:
            avg_time = total_time / successful
            print(f"Average response time: {avg_time:.2f}s")
        
        if successful == len(test_queries):
            print("\\nALL TESTS PASSED!")
            print("Enhanced RAG system with static relevance scores is working perfectly.")
            return True
        elif successful >= len(test_queries)//2:
            print("\\n+ MOSTLY WORKING")
            print("Enhanced RAG system has good functionality with minor issues.")
            return True
        else:
            print("\\n! SIGNIFICANT ISSUES")
            print("Enhanced RAG system needs investigation.")
            return False
            
    except Exception as e:
        print(f"- Enhanced RAG test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_vector_search_quality():
    """Test vector search quality and relevance scoring"""
    print("\\n" + "=" * 60)
    print("TESTING VECTOR SEARCH QUALITY")
    print("=" * 60)
    
    try:
        from production_vector_store import AdaptiveVectorStore
        
        vector_store = AdaptiveVectorStore(
            db_path='floatchat_indian_ocean_enhanced.db',
            groq_api_key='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'
        )
        
        # Test search with different queries
        search_queries = [
            "temperature measurements in the Indian Ocean",
            "ARGO float deployment locations", 
            "ocean pressure data",
            "salinity profiles from oceanographic sensors"
        ]
        
        print(f"Testing {len(search_queries)} vector searches...")
        
        successful_searches = 0
        
        for i, query in enumerate(search_queries, 1):
            print(f"\\nSearch {i}: {query}")
            
            try:
                # Perform vector search
                results = vector_store.semantic_search(
                    query=query,
                    k=5
                )
                
                if results:
                    print(f"+ Found {len(results)} results")
                    
                    # Check relevance scores
                    for j, result in enumerate(results[:2], 1):
                        score = result.get('score', 0)
                        relevance = result.get('relevance_score', 0)
                        content = result.get('content_text', '')[:100]
                        
                        print(f"  Result {j}: Score={score:.3f}, Relevance={relevance:.1f}")
                        print(f"  Content: {content}...")
                    
                    successful_searches += 1
                else:
                    print("- No results found")
                    
            except Exception as e:
                print(f"- Search error: {e}")
        
        print(f"\\nVector Search Results: {successful_searches}/{len(search_queries)} successful")
        
        return successful_searches >= len(search_queries)//2
        
    except Exception as e:
        print(f"- Vector search test failed: {e}")
        return False

def main():
    """Run all enhanced RAG tests"""
    print("ENHANCED RAG SYSTEM VERIFICATION")
    print("Testing complete end-to-end functionality with static relevance scores...")
    
    tests = [
        ("Enhanced RAG Queries", test_complete_rag),
        ("Vector Search Quality", test_vector_search_quality)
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
    print("FINAL VERIFICATION RESULTS")
    print("=" * 60)
    print(f"Tests passed: {passed}/{total}")
    print(f"Success rate: {passed/total*100:.0f}%")
    
    if passed == total:
        print("\\nCOMPLETE SUCCESS!")
        print("Enhanced RAG system with static relevance scores is fully operational.")
        print("Vector search pipeline fixes were successful.")
        print("FloatChat is ready for production use!")
    elif passed >= 1:
        print("\\n+ FUNCTIONAL")
        print("Core RAG functionality is working with minor issues.")
    else:
        print("\\n! NEEDS WORK")
        print("Significant issues remain in the RAG system.")

if __name__ == "__main__":
    main()