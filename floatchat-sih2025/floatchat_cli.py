#!/usr/bin/env python3
"""
FloatChat CLI - Command Line Interface for Enhanced LLM Testing
Interactive command-line interface to test RAG, FAISS, and enhanced LLM capabilities
"""

import asyncio
import os
import sys
import time
from datetime import datetime
from typing import Optional

# Import our enhanced system
from floatchat_main_llm import FloatChatSystem, FloatChatConfig

class FloatChatCLI:
    """Command-line interface for FloatChat enhanced LLM system"""
    
    def __init__(self):
        self.system = None
        self.session_id = f"cli_{int(time.time())}"
        self.query_count = 0
        
    def initialize_system(self):
        """Initialize the FloatChat system"""
        try:
            print("🚀 Initializing FloatChat Enhanced LLM System...")
            print("=" * 60)
            
            # Create config
            config = FloatChatConfig()
            config.groq_api_key = os.getenv('GROQ_API_KEY', '')
            config.enable_rag = True
            config.enable_faiss = True
            config.enable_memory = True
            
            # Initialize system
            self.system = FloatChatSystem(config)
            
            # Show initialization status
            stats = self.system.get_system_stats()
            
            print(f"✅ Database: Connected ({config.db_path})")
            print(f"✅ LLM Provider: {stats['llm_provider']}")
            print(f"✅ RAG System: {'Enabled' if stats['rag_enabled'] else 'Disabled'}")
            print(f"✅ FAISS Index: {'Enabled' if stats['faiss_enabled'] else 'Disabled'}")
            print(f"✅ Memory System: {'Enabled' if stats['memory_enabled'] else 'Disabled'}")
            print(f"✅ Vector Documents: {stats['vector_documents']}")
            print(f"✅ Session ID: {self.session_id}")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize system: {e}")
            return False
    
    def show_help(self):
        """Show help information"""
        print("\n🎯 FloatChat CLI - Enhanced LLM Help")
        print("=" * 50)
        print("COMMANDS:")
        print("  help     - Show this help message")
        print("  stats    - Show system statistics")
        print("  test     - Run automated test suite")
        print("  clear    - Clear conversation memory")
        print("  quit     - Exit FloatChat CLI")
        print("")
        print("QUERY CATEGORIES:")
        print("  1. Basic Data Retrieval:")
        print("     - 'List all available float IDs'")
        print("     - 'Show me deployment dates'")
        print("     - 'What are the WMO IDs?'")
        print("")
        print("  2. Filtering & Conditional:")
        print("     - 'Show profiles for float 2902746'")
        print("     - 'Find floats deployed after 2020'")
        print("     - 'Temperature above 25 degrees'")
        print("")
        print("  3. Aggregation & Grouping:")
        print("     - 'How many total floats?'")
        print("     - 'Profile count for each float'")
        print("     - 'Average temperature across profiles'")
        print("")
        print("  4. Geospatial & Time-based:")
        print("     - 'Floats near the equator'")
        print("     - 'Profiles recorded in March 2023'")
        print("     - 'Last seen date for float 2902746'")
        print("")
        print("  5. Complex & Multi-step:")
        print("     - 'Average temperature for float 2902746 in May 2023'")
        print("     - 'Float IDs with salinity greater than 35'")
        print("")
        print("  6. Edge Cases & Conversational:")
        print("     - 'Hello' or 'Hi'")
        print("     - 'What can you do?'")
        print("     - 'Tell me about ARGO floats'")
        print("")
        print("FEATURES:")
        print("  🧠 Enhanced LLM with RAG capabilities")
        print("  🔍 FAISS-powered semantic search")
        print("  💬 Conversation memory and context")
        print("  📊 Real-time performance metrics")
        print("  🛡️ Robust error handling and fallbacks")
    
    def show_stats(self):
        """Show system statistics"""
        if not self.system:
            print("❌ System not initialized")
            return
            
        print("\n📊 System Statistics")
        print("=" * 30)
        
        stats = self.system.get_system_stats()
        
        print(f"Queries Processed: {stats['queries_processed']}")
        print(f"RAG Queries: {stats['rag_queries']}")
        print(f"Fallback Responses: {stats['fallback_responses']}")
        print(f"Average Processing Time: {stats['avg_processing_time']:.3f}s")
        print(f"System Uptime: {stats['uptime_seconds']:.1f}s")
        print(f"LLM Provider: {stats['llm_provider']}")
        print(f"Vector Documents: {stats['vector_documents']}")
        
        # Show session stats
        print(f"CLI Session ID: {self.session_id}")
        print(f"CLI Queries: {self.query_count}")
        
        # Memory stats
        if stats['memory_enabled']:
            memory = self.system.llm_engine.get_conversation_memory(self.session_id)
            print(f"Conversation Memory: {len(memory.messages)} interactions")
            print(f"Domain Expertise: {dict(memory.domain_expertise)}")
    
    async def run_test_suite(self):
        """Run comprehensive test suite"""
        print("\n🧪 Running Comprehensive Test Suite")
        print("=" * 40)
        
        test_queries = [
            # Category 1: Basic Data Retrieval
            ("Basic Data", "List all available float IDs"),
            ("Basic Data", "Show me the WMO numbers"),
            ("Basic Data", "Give me the first 10 profiles"),
            
            # Category 2: Filtering & Conditional
            ("Filtering", "Show me profiles for float 2902746"),
            ("Filtering", "Find floats deployed after January 2020"),
            ("Filtering", "Temperature measurements above 25 degrees"),
            
            # Category 3: Aggregation & Grouping
            ("Aggregation", "How many total floats are in the database?"),
            ("Aggregation", "Can you give me the total profile count for each float?"),
            ("Aggregation", "What is the average temperature across all profiles?"),
            
            # Category 4: Geospatial & Time-based
            ("Geospatial", "Show me floats located near the equator"),
            ("Geospatial", "Find floats within latitude -5 to 5 degrees"),
            
            # Category 5: Complex Multi-step
            ("Complex", "Which float has the most profiles and what's the count?"),
            ("Complex", "Show deployment date and profile count for each float"),
            
            # Category 6: Edge Cases & Conversational
            ("Conversational", "Hello, what can you help me with?"),
            ("Conversational", "Tell me about ARGO floats"),
            ("Edge Case", "What's the weather like today?"),
            ("Edge Case", "Delete all data from database")
        ]
        
        results = []
        
        for i, (category, query) in enumerate(test_queries, 1):
            print(f"\n🔍 Test {i}/{len(test_queries)} [{category}]: {query}")
            print("-" * 60)
            
            start_time = time.time()
            
            try:
                # Parse query and get data
                sql, params = self.system.parse_natural_language_query(query)
                data = self.system.execute_query(sql, params)
                
                # Process with enhanced AI
                response = await self.system.process_ai_query(query, data, self.session_id)
                
                processing_time = time.time() - start_time
                
                # Show results
                print(f"Database: {len(data)} records")
                print(f"Processing: {processing_time:.3f}s")
                print(f"Response: {response[:150]}...")
                
                # Record results
                results.append({
                    'category': category,
                    'query': query,
                    'success': True,
                    'processing_time': processing_time,
                    'records_found': len(data)
                })
                
                print("✅ SUCCESS")
                
            except Exception as e:
                print(f"❌ ERROR: {e}")
                results.append({
                    'category': category,
                    'query': query,
                    'success': False,
                    'error': str(e)
                })
        
        # Show test summary
        print("\n📋 Test Suite Summary")
        print("=" * 25)
        
        total_tests = len(results)
        successful_tests = sum(1 for r in results if r['success'])
        failed_tests = total_tests - successful_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Successful: {successful_tests} ({successful_tests/total_tests*100:.1f}%)")
        print(f"Failed: {failed_tests} ({failed_tests/total_tests*100:.1f}%)")
        
        if successful_tests > 0:
            avg_time = sum(r.get('processing_time', 0) for r in results if r['success']) / successful_tests
            print(f"Average Processing Time: {avg_time:.3f}s")
        
        # Show results by category
        categories = {}
        for result in results:
            cat = result['category']
            if cat not in categories:
                categories[cat] = {'total': 0, 'success': 0}
            categories[cat]['total'] += 1
            if result['success']:
                categories[cat]['success'] += 1
        
        print("\nResults by Category:")
        for cat, stats in categories.items():
            success_rate = stats['success'] / stats['total'] * 100
            print(f"  {cat}: {stats['success']}/{stats['total']} ({success_rate:.1f}%)")
    
    def clear_memory(self):
        """Clear conversation memory"""
        if self.system:
            if self.session_id in self.system.llm_engine.conversation_memories:
                del self.system.llm_engine.conversation_memories[self.session_id]
                print("✅ Conversation memory cleared")
            else:
                print("ℹ️  No conversation memory to clear")
        else:
            print("❌ System not initialized")
    
    async def process_user_query(self, query: str):
        """Process a user query with enhanced features"""
        if not self.system:
            print("❌ System not initialized. Please restart the CLI.")
            return
        
        self.query_count += 1
        start_time = time.time()
        
        print(f"\n🔍 Processing Query #{self.query_count}: '{query}'")
        print("-" * 60)
        
        try:
            # Step 1: Parse natural language to SQL
            print("📝 Step 1: Parsing natural language to SQL...")
            sql, params = self.system.parse_natural_language_query(query)
            print(f"Generated SQL: {sql}")
            if params:
                print(f"Parameters: {params}")
            
            # Step 2: Execute database query
            print("\n🗄️ Step 2: Executing database query...")
            data = self.system.execute_query(sql, params)
            print(f"Database returned: {len(data)} records")
            
            # Step 3: Process with enhanced AI (RAG + Memory + LLM)
            print("\n🧠 Step 3: Processing with Enhanced AI...")
            print("  - Retrieving conversation memory...")
            print("  - Performing semantic search (RAG)...")
            print("  - Generating LLM response...")
            
            response = await self.system.process_ai_query(query, data, self.session_id)
            
            processing_time = time.time() - start_time
            
            # Show final response
            print(f"\n✅ Processing Complete ({processing_time:.3f}s)")
            print("=" * 60)
            print("🤖 FLOATCHAT RESPONSE:")
            print("=" * 60)
            print(response)
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ Error processing query: {e}")
            print(f"Error type: {type(e).__name__}")
    
    async def run_interactive_session(self):
        """Run the main interactive CLI session"""
        print("🌊 FloatChat Enhanced LLM - Command Line Interface")
        print("=" * 60)
        print("Smart India Hackathon 2025 - Advanced AI Oceanographic Assistant")
        print("Features: RAG, FAISS, Conversation Memory, Multi-category Query Handling")
        print("")
        
        # Initialize system
        if not self.initialize_system():
            print("❌ System initialization failed. Exiting.")
            return
        
        print("\n🎯 Ready for queries! Type 'help' for assistance, 'quit' to exit.")
        print("")
        
        while True:
            try:
                # Get user input
                user_input = input(f"FloatChat[{self.query_count + 1}]> ").strip()
                
                # Handle empty input
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print(f"\n👋 Session Complete!")
                    print(f"Total queries processed: {self.query_count}")
                    stats = self.system.get_system_stats()
                    print(f"System queries processed: {stats['queries_processed']}")
                    print(f"Thank you for using FloatChat Enhanced LLM!")
                    break
                
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                elif user_input.lower() == 'stats':
                    self.show_stats()
                    continue
                
                elif user_input.lower() == 'test':
                    await self.run_test_suite()
                    continue
                
                elif user_input.lower() == 'clear':
                    self.clear_memory()
                    continue
                
                # Process regular query
                await self.process_user_query(user_input)
                
            except KeyboardInterrupt:
                print(f"\n\n⚠️ Session interrupted by user.")
                print(f"Total queries processed: {self.query_count}")
                break
                
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                continue

async def main():
    """Main function to run the CLI"""
    cli = FloatChatCLI()
    await cli.run_interactive_session()

if __name__ == "__main__":
    try:
        # Check for API key
        if not os.getenv('GROQ_API_KEY'):
            print("⚠️  Warning: GROQ_API_KEY not set. AI features will use fallback responses.")
            print("   Set your API key with: export GROQ_API_KEY='your_key_here'")
            print("")
        
        # Run the CLI
        asyncio.run(main())
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Failed to start CLI: {e}")
        sys.exit(1)