#!/usr/bin/env python3
"""
Comprehensive test suite for FloatChat system.
Tests all major components and integration points.
"""

import asyncio
import os
import sys
import time
import json
import sqlite3
import traceback
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

# Add source directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import components to test
from simplified_rag_pipeline import SimpleRAGPipeline
from simple_embeddings import SimpleEmbeddingGenerator, SimpleEmbeddingData
from simple_vector_store import SimpleFAISSStore
from visualization_tools import OceanographicVisualizer
from performance_optimization import PerformanceOptimizer

class FloatChatTestSuite:
    """Comprehensive test suite for FloatChat system."""
    
    def __init__(self):
        self.test_results = {}
        self.start_time = time.time()
        self.groq_api_key = os.getenv('GROQ_API_KEY', '')
        
        print("🧪 FloatChat Comprehensive Test Suite")
        print("=" * 50)
    
    def log_test(self, test_name: str, success: bool, details: str = "", duration: float = 0.0):
        """Log test result."""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name} ({duration:.2f}s)")
        if details:
            print(f"    {details}")
        
        self.test_results[test_name] = {
            'success': success,
            'details': details,
            'duration': duration,
            'timestamp': datetime.now().isoformat()
        }
    
    def test_database_connection(self) -> bool:
        """Test database connectivity and basic queries."""
        start = time.time()
        
        try:
            # Find database
            potential_paths = [
                "floatchat_indian_ocean_enhanced.db",
                os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
            ]
            
            db_path = None
            for path in potential_paths:
                if os.path.exists(path):
                    db_path = path
                    break
            
            if not db_path:
                self.log_test("Database Connection", False, "Database file not found", time.time() - start)
                return False
            
            # Test connection
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Test basic queries
            cursor.execute("SELECT COUNT(*) FROM measurements")
            measurement_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM profiles")
            profile_count = cursor.fetchone()[0]
            
            conn.close()
            
            details = f"Measurements: {measurement_count:,}, Profiles: {profile_count:,}"
            self.log_test("Database Connection", True, details, time.time() - start)
            return True
            
        except Exception as e:
            self.log_test("Database Connection", False, str(e), time.time() - start)
            return False
    
    def test_embedding_generator(self) -> bool:
        """Test embedding generation."""
        start = time.time()
        
        try:
            generator = SimpleEmbeddingGenerator("all-MiniLM-L6-v2")
            
            # Create test data
            test_data = SimpleEmbeddingData(
                text="Temperature measurement from ARGO float",
                parameters={'temperature': 25.0, 'salinity': 35.0, 'depth': 100.0},
                spatial={'latitude': 15.0, 'longitude': 65.0, 'depth': 100.0},
                temporal={'date': datetime.now()},
                metadata={'region': 'Arabian Sea'}
            )
            
            # Test single embedding
            embedding, metadata = generator.generate_embedding(test_data)
            
            if embedding is not None and len(embedding) > 0:
                details = f"Embedding dimension: {len(embedding)}, Model: {metadata.get('model', 'unknown')}"
                self.log_test("Embedding Generation", True, details, time.time() - start)
                return True
            else:
                self.log_test("Embedding Generation", False, "Empty embedding generated", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("Embedding Generation", False, str(e), time.time() - start)
            return False
    
    def test_vector_store(self) -> bool:
        """Test FAISS vector store operations."""
        start = time.time()
        
        try:
            # Initialize vector store
            store = SimpleFAISSStore(dimension=396)  # 384 + 12
            success = store.initialize_index("flat")
            
            if not success:
                self.log_test("Vector Store", False, "Failed to initialize index", time.time() - start)
                return False
            
            # Create test vectors
            import numpy as np
            test_vectors = np.random.randn(5, 396).astype(np.float32)
            test_ids = [f"test_doc_{i}" for i in range(5)]
            test_metadata = [{'category': f'cat_{i%2}', 'value': i} for i in range(5)]
            
            # Test add vectors
            add_success = store.add_vectors(test_vectors, test_ids, test_metadata)
            
            if not add_success:
                self.log_test("Vector Store", False, "Failed to add vectors", time.time() - start)
                return False
            
            # Test search
            query_vector = test_vectors[0] + 0.1 * np.random.randn(396)
            results = store.search(query_vector, k=3)
            
            if len(results) > 0:
                details = f"Added {len(test_vectors)} vectors, retrieved {len(results)} results"
                self.log_test("Vector Store", True, details, time.time() - start)
                return True
            else:
                self.log_test("Vector Store", False, "Search returned no results", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("Vector Store", False, str(e), time.time() - start)
            return False
    
    def test_groq_integration(self) -> bool:
        """Test Groq API integration."""
        start = time.time()
        
        if not self.groq_api_key:
            self.log_test("Groq Integration", False, "No API key provided", time.time() - start)
            return False
        
        try:
            from floatchat.ai.llm.groq_client import GroqClient
            
            client = GroqClient({'api_key': self.groq_api_key})
            
            # Test simple query
            test_response = asyncio.run(client.generate_response("What is oceanography?"))
            
            if test_response and test_response.content:
                details = f"Response length: {len(test_response.content)} chars, Model: {test_response.model}"
                self.log_test("Groq Integration", True, details, time.time() - start)
                return True
            else:
                self.log_test("Groq Integration", False, "No response received", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("Groq Integration", False, str(e), time.time() - start)
            return False
    
    async def test_rag_pipeline(self) -> bool:
        """Test complete RAG pipeline."""
        start = time.time()
        
        if not self.groq_api_key:
            self.log_test("RAG Pipeline", False, "No API key for testing", time.time() - start)
            return False
        
        try:
            pipeline = SimpleRAGPipeline(self.groq_api_key)
            
            # Test query processing
            test_query = "What is the average temperature in the database?"
            response = await pipeline.process_query(test_query)
            
            if response and response.answer:
                details = f"Query processed in {response.response_time:.2f}s, Confidence: {response.confidence:.2f}"
                self.log_test("RAG Pipeline", True, details, time.time() - start)
                return True
            else:
                self.log_test("RAG Pipeline", False, "No response from pipeline", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("RAG Pipeline", False, str(e), time.time() - start)
            return False
    
    def test_visualization_tools(self) -> bool:
        """Test visualization and data export tools."""
        start = time.time()
        
        try:
            visualizer = OceanographicVisualizer()
            
            # Test data summary
            summary = visualizer.get_data_summary()
            
            if 'error' in summary:
                self.log_test("Visualization Tools", False, f"Data summary error: {summary['error']}", time.time() - start)
                return False
            
            # Test query execution
            df = visualizer.query_to_dataframe("SELECT COUNT(*) as total FROM measurements LIMIT 1")
            
            if df.empty:
                self.log_test("Visualization Tools", False, "Query returned empty result", time.time() - start)
                return False
            
            # Test CSV export
            csv_data = visualizer.export_data_to_csv("SELECT * FROM measurements LIMIT 10", "test.csv")
            
            if csv_data and not csv_data.startswith("No data") and not csv_data.startswith("Export failed"):
                details = f"Data summary keys: {len(summary)}, CSV export: {len(csv_data)} chars"
                self.log_test("Visualization Tools", True, details, time.time() - start)
                return True
            else:
                self.log_test("Visualization Tools", False, "CSV export failed", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("Visualization Tools", False, str(e), time.time() - start)
            return False
    
    def test_performance_optimization(self) -> bool:
        """Test performance optimization features."""
        start = time.time()
        
        try:
            # Find database
            db_path = None
            potential_paths = [
                "floatchat_indian_ocean_enhanced.db",
                os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
            ]
            
            for path in potential_paths:
                if os.path.exists(path):
                    db_path = path
                    break
            
            if not db_path:
                self.log_test("Performance Optimization", False, "Database not found", time.time() - start)
                return False
            
            optimizer = PerformanceOptimizer(db_path)
            
            # Test query execution
            test_query = "SELECT COUNT(*) as total FROM measurements"
            
            # First execution
            result1 = optimizer.execute_query(test_query)
            
            # Second execution (should be cached)
            result2 = optimizer.execute_query(test_query)
            
            # Get performance stats
            stats = optimizer.get_performance_stats()
            
            optimizer.close()
            
            if result1 and result2 and stats['query_cache']['hit_rate'] > 0:
                details = f"Cache hit rate: {stats['query_cache']['hit_rate']:.2%}, Queries: {stats['total_queries']}"
                self.log_test("Performance Optimization", True, details, time.time() - start)
                return True
            else:
                self.log_test("Performance Optimization", False, "Caching not working properly", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("Performance Optimization", False, str(e), time.time() - start)
            return False
    
    def test_nl2sql_components(self) -> bool:
        """Test NL2SQL query parsing and generation."""
        start = time.time()
        
        try:
            from floatchat.ai.nl2sql.query_parser import QueryParser
            from floatchat.ai.nl2sql.sql_generator import SQLGenerator
            
            parser = QueryParser()
            generator = SQLGenerator()
            
            # Test query parsing
            test_query = "Show me temperature measurements deeper than 1000 meters"
            parsed = parser.parse(test_query)
            
            # Test SQL generation
            sql_query, params = generator.generate_sql(parsed)
            
            if parsed.intent and sql_query:
                details = f"Intent: {parsed.intent}, Parameters: {parsed.parameters}, SQL generated: {bool(sql_query)}"
                self.log_test("NL2SQL Components", True, details, time.time() - start)
                return True
            else:
                self.log_test("NL2SQL Components", False, "Failed to parse or generate SQL", time.time() - start)
                return False
                
        except Exception as e:
            self.log_test("NL2SQL Components", False, str(e), time.time() - start)
            return False
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests and return comprehensive results."""
        print("\n🚀 Starting comprehensive test suite...")
        print("-" * 50)
        
        # Core component tests
        tests = [
            ("Database Connection", self.test_database_connection),
            ("Embedding Generation", self.test_embedding_generator),
            ("Vector Store", self.test_vector_store),
            ("NL2SQL Components", self.test_nl2sql_components),
            ("Visualization Tools", self.test_visualization_tools),
            ("Performance Optimization", self.test_performance_optimization),
        ]
        
        # Run synchronous tests
        for test_name, test_func in tests:
            try:
                test_func()
            except Exception as e:
                self.log_test(test_name, False, f"Test execution error: {str(e)}")
        
        # Run asynchronous tests
        async_tests = [
            ("Groq Integration", self.test_groq_integration),
            ("RAG Pipeline", self.test_rag_pipeline),
        ]
        
        for test_name, test_func in async_tests:
            try:
                if asyncio.iscoroutinefunction(test_func):
                    await test_func()
                else:
                    test_func()
            except Exception as e:
                self.log_test(test_name, False, f"Async test execution error: {str(e)}")
        
        # Calculate results
        total_time = time.time() - self.start_time
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['success'])
        failed_tests = total_tests - passed_tests
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        
        results = {
            'total_tests': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'success_rate': success_rate,
            'total_time': total_time,
            'test_details': self.test_results,
            'timestamp': datetime.now().isoformat(),
            'api_key_available': bool(self.groq_api_key)
        }
        
        # Print summary
        print("\n" + "=" * 50)
        print("🏁 TEST SUITE COMPLETE")
        print("=" * 50)
        print(f"📊 Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📈 Success Rate: {success_rate:.1f}%")
        print(f"⏱️  Total Time: {total_time:.2f}s")
        
        if success_rate >= 80:
            print("🎉 EXCELLENT! System is ready for production")
        elif success_rate >= 60:
            print("⚠️  GOOD! Some issues to address")
        else:
            print("🔧 NEEDS WORK! Major issues found")
        
        # Recommendations
        print("\n🔍 RECOMMENDATIONS:")
        
        if not self.groq_api_key:
            print("- Set GROQ_API_KEY environment variable for full AI testing")
        
        failed_critical = []
        for test_name, result in self.test_results.items():
            if not result['success'] and test_name in ['Database Connection', 'RAG Pipeline']:
                failed_critical.append(test_name)
        
        if failed_critical:
            print(f"- Fix critical components: {', '.join(failed_critical)}")
        
        if success_rate < 100:
            print("- Review failed test details above")
        
        print("- Run individual component tests for debugging")
        print("- Check database file exists and is accessible")
        
        return results

def run_quick_validation() -> bool:
    """Run quick validation of core components."""
    print("⚡ Quick System Validation")
    print("-" * 30)
    
    checks = []
    
    # Check database
    db_paths = ["floatchat_indian_ocean_enhanced.db", os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")]
    db_found = any(os.path.exists(path) for path in db_paths)
    checks.append(("Database File", db_found))
    
    # Check API key
    api_key = os.getenv('GROQ_API_KEY', '')
    checks.append(("Groq API Key", bool(api_key)))
    
    # Check required modules
    try:
        import streamlit
        checks.append(("Streamlit", True))
    except ImportError:
        checks.append(("Streamlit", False))
    
    try:
        import plotly
        checks.append(("Plotly", True))
    except ImportError:
        checks.append(("Plotly", False))
    
    try:
        import faiss
        checks.append(("FAISS", True))
    except ImportError:
        checks.append(("FAISS", False))
    
    # Print results
    for check_name, status in checks:
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {check_name}")
    
    all_passed = all(status for _, status in checks)
    
    print(f"\n{'🎉 Ready to run!' if all_passed else '⚠️  Some dependencies missing'}")
    
    return all_passed

async def main():
    """Main test execution."""
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        run_quick_validation()
    else:
        test_suite = FloatChatTestSuite()
        results = await test_suite.run_all_tests()
        
        # Save results to file
        with open('test_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n📄 Full results saved to test_results.json")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        run_quick_validation()
    else:
        asyncio.run(main())